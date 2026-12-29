#!/usr/bin/env python3
"""
qwen_distinction.py — Adaptation of Adam McFall's Joint-ITQ "distinction" chat app
to run around local Qwen models served by Ollama (http://localhost:11434).

Usable both as a library (QwenDistinctionWrapper, DistinctionProcess, CONFIG)
and as an interactive CLI chat:
    python3 qwen_distinction.py --model qwen2.5:3b

Chat commands: /recall WORD shows every teaching of WORD;
/teach WORD = definition settles conflicting user teachings (on by default;
--no-teach-command turns it off). A web dictionary definition always wins over
any user teaching of the same word, including a /teach resolution (confirmed
by Adam, 2026-12-29). A term with unresolved conflicting user teachings and no
dictionary definition is shown to Qwen with every distinct candidate meaning,
marked as disputed.
"""

import argparse
import collections
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

try:
    from teaching_memory import TeachingMemory, match_key, terms_in
except ImportError:  # keep the module importable without teaching_memory.py
    TeachingMemory = None

# === ALL TUNABLES (preserved verbatim from Adam's original_kivy_app.py) ===
CONFIG = {
    "seq": 8, "hidden": 256, "rank": 24, "itq_iters": 20, "temp": 0.7,
    "seed": 42, "memory": "memory.md", "state": "state.json",
    "dict_cache": "dict_cache.json", "dist_dim": 8, "coord_decay": 0.85,
    "max_new": 12, "decay_rate": 0.9, "mark_decay": 0.98, "fb_scale": 0.06,
    "temp_boost": 0.12, "temp_cap": 1.4, "hist_len": 5, "stag_thresh": 0.45,
    "rep_decay_start": 5, "train_steps": 200, "train_lr": 0.08,
    "online_lr": 0.03, "online_steps": 2, "replay_scale": 0.5,
    "clip_norm": 1.0, "weight_decay": 1e-3,
}

OLLAMA_URL = "http://localhost:11434"

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "else", "when", "while",
    "for", "from", "with", "without", "into", "onto", "upon", "about", "above",
    "below", "under", "over", "between", "through", "during", "before", "after",
    "what", "which", "who", "whom", "whose", "where", "why", "how", "does", "do",
    "did", "done", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "can", "could", "will", "would", "shall", "should", "may",
    "might", "must", "this", "that", "these", "those", "there", "here", "they",
    "them", "their", "theirs", "your", "yours", "ours", "mine", "some", "many",
    "much", "more", "most", "other", "such", "only", "very", "just", "also",
    "than", "too", "not", "no", "yes", "all", "any", "each", "every", "both",
    "few", "same", "own", "so", "as", "at", "by", "in", "of", "on", "to", "up",
    "out", "off", "please", "tell", "give", "explain", "describe", "define",
    "mean", "means", "meaning", "work", "works", "used", "using", "use", "make",
    "makes", "made", "short", "brief", "briefly", "one", "two", "three", "four",
    "five", "sentence", "sentences", "summary", "summarize", "list", "write",
    "help", "need", "want", "know", "think", "compare", "difference", "between",
    "example", "examples", "called", "known", "term", "word", "concept", "system",
    "process", "model", "method", "algorithm", "theory", "effect", "principle",
    "protocol", "engine", "device", "law", "rule", "rules", "fact", "facts",
    "distributed", "systems", "modern", "computing", "biology", "physics",
    "chemistry", "economics", "finance", "engineering", "medicine", "science",
}


def load_dict_cache(path: str) -> Dict[str, str]:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_dict_cache(cache: Dict[str, str], path: str) -> None:
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, sort_keys=True)
    except Exception:
        pass


def fetch_definition(word: str, timeout: float = 5.0) -> str:
    """Query api.dictionaryapi.dev with a standard User-Agent header."""
    clean = re.sub(r"[^a-zA-Z-]", "", word).lower()
    if not clean:
        return ""
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{clean}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        if isinstance(data, list) and data:
            meanings = data[0].get("meanings", [])
            if meanings and meanings[0].get("definitions"):
                return meanings[0]["definitions"][0].get("definition", "")
    except Exception:
        pass
    return ""


class DistinctionProcess:
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        state_path: Optional[str] = None,
        load_existing: bool = True,
    ):
        self.cfg = dict(CONFIG)
        if config:
            self.cfg.update(config)
        self.state_path = state_path if state_path is not None else self.cfg["state"]
        d = self.cfg["dist_dim"]
        self.marks = np.zeros(d, dtype=np.float32)
        self.coord = np.zeros(d, dtype=np.float32)
        self.last_model_vec = np.zeros(d, dtype=np.float32)
        self.model_history: collections.deque = collections.deque(maxlen=self.cfg["hist_len"])
        self.decay = self.cfg["coord_decay"]
        self.rep_count = 0
        self.turn = 0
        rng = np.random.RandomState(self.cfg["seed"] + 1)
        self.char_emb = rng.randn(128, d).astype(np.float32) * 0.3
        if load_existing:
            self.load_state()

    def reset(self) -> None:
        d = self.cfg["dist_dim"]
        self.marks = np.zeros(d, dtype=np.float32)
        self.coord = np.zeros(d, dtype=np.float32)
        self.last_model_vec = np.zeros(d, dtype=np.float32)
        self.model_history.clear()
        self.rep_count = 0
        self.turn = 0

    def decay_on_new_term(self) -> None:
        """Exact state decay from Adam's send() when a pending unknown word is defined."""
        self.marks *= 0.5
        self.coord *= 0.5
        self.model_history.clear()
        self.rep_count = 0

    def load_state(self) -> None:
        if not self.state_path or not os.path.exists(self.state_path):
            return
        try:
            with open(self.state_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.marks = np.array(data.get("marks", self.marks), dtype=np.float32)
            self.coord = np.array(data.get("coord", self.coord), dtype=np.float32)
            self.last_model_vec = np.array(data.get("last_model_vec", self.last_model_vec), dtype=np.float32)
            self.rep_count = int(data.get("rep_count", 0))
            self.turn = int(data.get("turn", 0))
            hist = data.get("model_history", [])
            self.model_history = collections.deque(
                [np.array(v, dtype=np.float32) for v in hist],
                maxlen=self.cfg["hist_len"],
            )
        except Exception:
            pass

    def save_state(self) -> None:
        if not self.state_path:
            return
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self.state_path)), exist_ok=True)
            with open(self.state_path, "w", encoding="utf-8") as f:
                json.dump({
                    "marks": self.marks.tolist(),
                    "coord": self.coord.tolist(),
                    "last_model_vec": self.last_model_vec.tolist(),
                    "model_history": [v.tolist() for v in self.model_history],
                    "rep_count": self.rep_count,
                    "turn": self.turn,
                }, f, indent=2)
        except Exception:
            pass

    def _project(self, sequence: str) -> np.ndarray:
        vec = np.zeros(self.cfg["dist_dim"], dtype=np.float32)
        for c in sequence.lower():
            vec += self.char_emb[ord(c) % 128]
        L = max(len(sequence), 1)
        vec = vec / np.sqrt(L)
        nrm = np.linalg.norm(vec) + 1e-8
        return np.tanh(vec / nrm)

    def min_history_dist(self, vec: np.ndarray) -> Optional[float]:
        if not self.model_history:
            return None
        return float(min(np.linalg.norm(vec - pv) for pv in self.model_history))

    def cue(self, sequence: str, is_model: bool = False) -> Tuple[np.ndarray, np.ndarray, int]:
        if not sequence:
            return self.marks.copy(), self.coord.copy(), self.rep_count
        vec = self._project(sequence)
        self.marks *= self.cfg["mark_decay"]
        diff = vec - self.marks
        novel = np.abs(diff) > 0.15
        if np.any(novel):
            self.marks = np.where(novel, vec, self.marks)
        if is_model:
            thresh = self.cfg["stag_thresh"]
            stagnant = any(np.linalg.norm(vec - pv) < thresh for pv in self.model_history)
            self.rep_count = self.rep_count + 1 if stagnant else 0
            self.last_model_vec = vec.copy()
            self.model_history.append(vec.copy())
        self.coord = self.decay * self.coord + (1.0 - self.decay) * vec
        return self.marks.copy(), self.coord.copy(), self.rep_count

    def compute_temp_and_fb(self) -> Tuple[float, float]:
        """Exact stagnation temperature boost and feedback decay from Adam's generate()."""
        rep = self.rep_count
        temp = min(self.cfg["temp"] * (1.0 + self.cfg["temp_boost"] * rep), self.cfg["temp_cap"])
        fb = self.cfg["fb_scale"]
        if rep > self.cfg["rep_decay_start"]:
            fb = max(0.0, fb * (0.7 ** (rep - self.cfg["rep_decay_start"])))
        return float(temp), float(fb)

    def status(self) -> str:
        return (
            f"marks={np.round(self.marks, 2).tolist()}  "
            f"coord={np.round(self.coord, 2).tolist()}  rep={self.rep_count}"
        )


def append_intermediate(memory_path: str, user_text: str, marks: np.ndarray, coord: np.ndarray, turn: int) -> bool:
    if not memory_path:
        return False
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = (
        f"\n## {ts} [T:{turn}] user-cue\n\n"
        f"**you:** {user_text}\n\n"
        f"**marks (post-user):** `{np.round(marks, 2).tolist()}`\n\n"
        f"**coord (post-user):** `{np.round(coord, 2).tolist()}`\n"
    )
    try:
        os.makedirs(os.path.dirname(os.path.abspath(memory_path)), exist_ok=True)
        with open(memory_path, "a", encoding="utf-8") as f:
            f.write(entry)
        return True
    except Exception:
        return False


def append_memory(
    memory_path: str,
    user_text: str,
    model_text: str,
    marks: np.ndarray,
    coord: np.ndarray,
    turn: int,
    rep: int,
    temp: float,
    fb_eff: float,
) -> bool:
    if not memory_path:
        return False
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = (
        f"\n## {ts} [T:{turn}] final\n\n"
        f"**you:** {user_text}\n\n"
        f"**model:** {model_text}\n\n"
        f"**distinctions:** `{np.round(marks, 2).tolist()}`\n\n"
        f"**coord:** `{np.round(coord, 2).tolist()}`\n\n"
        f"**rep:** {rep}\n\n"
        f"**temp:** {round(temp, 2)}\n\n"
        f"**fb_eff:** {round(fb_eff, 3)}\n"
    )
    try:
        os.makedirs(os.path.dirname(os.path.abspath(memory_path)), exist_ok=True)
        with open(memory_path, "a", encoding="utf-8") as f:
            f.write(entry)
        return True
    except Exception:
        return False


def ollama_chat(
    model: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    seed: int = 42,
    num_predict: int = 160,
    repeat_penalty: Optional[float] = None,
    ollama_url: str = OLLAMA_URL,
    timeout: float = 180.0,
) -> Dict[str, Any]:
    options: Dict[str, Any] = {
        "temperature": float(temperature),
        "seed": int(seed),
        "num_predict": int(num_predict),
    }
    if repeat_penalty is not None:
        options["repeat_penalty"] = float(repeat_penalty)
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "keep_alive": "15m",
        "options": options,
    }
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_candidate_terms(text: str) -> List[str]:
    """
    Extract candidate unfamiliar terms from user input:
    1) Quoted terms
    2) Multi-word TitleCase / alphanumeric entity phrases (e.g., "Zorblax Protocol", "Kestrel-9")
    3) Individual alphabetic/hyphenated tokens (>3 chars, not stopwords)
    """
    candidates: List[str] = []
    seen = set()

    def add(term: str) -> None:
        t = term.strip(".,?!:;()[]{}'\"")
        if not t or len(t) <= 3:
            return
        tl = t.lower()
        if tl in STOPWORDS or tl in seen:
            return
        if re.fullmatch(r"[0-9\-.]+", t):
            return
        seen.add(tl)
        candidates.append(t)

    for m in re.finditer(r"['\"]([A-Za-z][A-Za-z0-9\- ]{2,40})['\"]", text):
        add(m.group(1))
    for m in re.finditer(r"\b([A-Z][a-zA-Z0-9\-]*(?:\s+[A-Z][a-zA-Z0-9\-]*)+)\b", text):
        add(m.group(1))
    for m in re.finditer(r"(?<!^)\b([A-Z][a-zA-Z0-9]*-[A-Za-z0-9]+|[A-Z]{2,}[0-9]+)\b", text):
        add(m.group(1))
    for tok in re.findall(r"[A-Za-z][A-Za-z\-']*[A-Za-z0-9]", text):
        add(tok)

    return candidates


def definition_subject(text: str) -> str:
    """The multi-word subject of a definition question, or an empty string."""
    t = " ".join(text.strip().split())
    t = re.sub(
        r"^(?:please[, ]+)?(?:(?:in|with)\s+(?:one|a|two|a few|a single|a short|1)\s+"
        r"(?:short\s+)?(?:sentence|sentences|line|paragraph)[,:]?\s*)?",
        "", t, flags=re.IGNORECASE)
    t = re.sub(r"^(?:please\s+|(?:can|could|would)\s+you\s+(?:please\s+)?)",
               "", t, flags=re.IGNORECASE)
    patterns = (
        r"what\s+(?:does|do|did)\s+(.+?)\s+mean\b",
        r"what(?:['’]s|\s+is|\s+are|\s+was|\s+were)\s+"
        r"(?:the\s+(?:meaning|definition)\s+of\s+)?(.+)",
        r"(?:define|explain|describe|tell\s+me\s+about)\s+(.+)",
    )
    subject = ""
    for pattern in patterns:
        m = re.match(pattern, t, flags=re.IGNORECASE)
        if m:
            subject = m.group(1)
            break
    if not subject:
        return ""
    # Stop at clause boundaries and at words that add context to the question.
    subject = re.split(r"[?!.;,:()\[\]{}]", subject, maxsplit=1)[0]
    tokens = [tok.strip("'\"‘’“”") for tok in subject.split()]
    while tokens and tokens[0].lower() in ("a", "an", "the"):
        tokens.pop(0)
    if len(tokens) > 1 and tokens[0].lower() in ("term", "word", "phrase", "expression"):
        tokens.pop(0)
    boundaries = {
        "and", "or", "but", "to", "for", "with", "without", "into", "from", "by",
        "in", "on", "at", "about", "as", "is", "are", "was", "were", "does", "do",
        "did", "mean", "means", "meaning", "used", "use", "using", "works", "work",
        "that", "which", "who", "when", "where", "why", "how", "can", "could",
        "will", "would", "should", "please", "exactly", "really", "today", "now",
        "here", "there", "briefly", "called",
    }
    kept = []
    for tok in tokens:
        if tok.lower() in boundaries:
            break
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9\-]*", tok):
            break
        kept.append(tok)
    if not 2 <= len(kept) <= 5:
        return ""
    if kept[-1].lower() in ("of", "a", "an", "the") or kept[0].lower() in ("of",):
        return ""
    return " ".join(kept)


class QwenDistinctionWrapper:
    """
    Wraps a local Ollama Qwen model with Adam McFall's DistinctionProcess mechanisms.
    """

    def __init__(
        self,
        model: str = "qwen2.5:3b",
        config: Optional[Dict[str, Any]] = None,
        state_path: Optional[str] = None,
        memory_path: Optional[str] = None,
        dict_cache_path: Optional[str] = None,
        seed: Optional[int] = None,
        enable_unknown_gate: bool = True,
        enable_feedback_steering: bool = True,
        enable_replay_buffer: bool = True,
        base_system_prompt: Optional[str] = None,
        num_predict: int = 160,
        load_existing_state: bool = False,
        ollama_url: str = OLLAMA_URL,
        teachings_path: Optional[str] = None,
        allow_teach_command: bool = True,
    ):
        self.cfg = dict(CONFIG)
        if config:
            self.cfg.update(config)
        if seed is not None:
            self.cfg["seed"] = seed

        self.model = model
        self.ollama_url = ollama_url
        self.num_predict = num_predict
        self.enable_unknown_gate = enable_unknown_gate
        self.enable_feedback_steering = enable_feedback_steering
        self.enable_replay_buffer = enable_replay_buffer
        self.base_system_prompt = base_system_prompt or "You are a concise, helpful assistant."

        self.memory_path = memory_path if memory_path is not None else self.cfg["memory"]
        self.dict_cache_path = dict_cache_path if dict_cache_path is not None else self.cfg["dict_cache"]
        self.dict_cache = load_dict_cache(self.dict_cache_path) if self.dict_cache_path else {}
        self.user_glossary: Dict[str, str] = {}
        self.replay_facts: List[str] = []
        self.pending_unk: Optional[str] = None
        self.history: List[Dict[str, str]] = []

        self.process = DistinctionProcess(
            config=self.cfg,
            state_path=state_path,
            load_existing=load_existing_state,
        )
        rng = np.random.RandomState(self.cfg["seed"] + 2)
        self.W_fb = rng.randn(self.cfg["dist_dim"], self.cfg["hidden"]).astype(np.float32) * 0.15

        # Teaching memory (Adam's teaching_memory.py). Off unless a path is given,
        # so existing callers and experiments behave exactly as before.
        self.teachings_path = teachings_path
        self.allow_teach_command = allow_teach_command
        self.taught = None
        self.taught_terms: Dict[str, str] = {}
        self.skipped_teachings: List[str] = []
        self.teaching_error: Optional[str] = None
        self.startup_notices: List[str] = []
        self._dictionary_checked: set = set()
        self._teaching_replay: Dict[str, List[str]] = {}
        self._turn_notices: List[str] = []
        if teachings_path:
            self._load_teachings()

    # ---------- teaching memory ----------
    def _load_teachings(self) -> None:
        """Open the archive and restore unambiguous teachings into the glossary."""
        if TeachingMemory is None:
            self.teaching_error = "teaching_memory.py is not importable"
            self.startup_notices.append(f"Teachings not loaded: {self.teaching_error}")
            return
        try:
            self.taught = TeachingMemory(self.teachings_path, allow_phrases=True)
            self.taught.enable_phrase_aliases(self._web_definition, exclusions=STOPWORDS)
        except (OSError, ValueError) as exc:
            # Fail loudly but keep the CLI usable; saving stays disabled so the
            # damaged file is never overwritten.
            self.taught = None
            self.teaching_error = str(exc)
            self.startup_notices.append(
                f"Teachings not loaded: {exc} Teaching is disabled until the file is fixed or moved.")
            return
        self._restore_teachings()
        if self.taught_terms:
            self.startup_notices.append(
                "loaded taught terms: " + ", ".join(sorted(self.taught_terms)))
        if self.skipped_teachings:
            settle = "; settle with /teach WORD = definition" if self.allow_teach_command else ""
            self.startup_notices.append(
                f"Review with /recall WORD{settle}: " + ", ".join(self.skipped_teachings))

    def _web_definition(self, term: str) -> str:
        """The dictionary definition of this exact term, ignoring user teachings."""
        wl = " ".join(term.lower().split())
        cached = self.dict_cache.get(wl)
        if isinstance(cached, str) and cached:
            return cached
        if wl not in self._dictionary_checked:
            self._dictionary_checked.add(wl)
            if " " not in wl and re.fullmatch(r"[a-z\-]+", wl):
                defin = fetch_definition(wl)
                if defin:
                    self.dict_cache[wl] = defin
                    if self.dict_cache_path:
                        save_dict_cache(self.dict_cache, self.dict_cache_path)
                    return defin
        return ""

    def _remove_teaching_replay(self, key: str, keep: Optional[str] = None) -> None:
        remaining = []
        for fact in self._teaching_replay.get(key, []):
            if keep is not None and fact == keep:
                remaining.append(fact)
            elif fact in self.replay_facts:
                self.replay_facts.remove(fact)
        if remaining:
            self._teaching_replay[key] = remaining
        else:
            self._teaching_replay.pop(key, None)

    def _restore_teachings(self) -> None:
        """Same rules as TeachingMemory.restore(): dictionary first, then teachings."""
        self.taught_terms = {}
        self.skipped_teachings = []
        if self.taught is None:
            return
        self.taught._reindex_phrases()
        # Move any active short-word teaching and its replay to the full phrase.
        for alias, key in self.taught.aliases.items():
            meanings = {row["definition"] for row in self.taught.history(key)}
            if alias in self.user_glossary and self.user_glossary[alias] in meanings:
                self.user_glossary.pop(alias, None)
            if alias in self._teaching_replay:
                self._teaching_replay.setdefault(key, []).extend(self._teaching_replay.pop(alias))
        for key in self.taught.words():
            definition = self.taught.effective(key)
            dictionary = self._web_definition(key)
            self.taught.set_dictionary(key, dictionary)
            if dictionary:
                # Only the dictionary meaning is applied; archived teachings stay.
                self.user_glossary.pop(key, None)
                self._remove_teaching_replay(key)
            elif definition is None:
                self.skipped_teachings.append(key)
                self.user_glossary.pop(key, None)
                self._remove_teaching_replay(key)
            else:
                self.taught_terms[key] = definition
                self.user_glossary[key] = definition
                if key in self._teaching_replay:
                    valid = {f"{row['word']} = {definition}" for row in self.taught.history(key)}
                    stale = [f for f in self._teaching_replay[key] if f not in valid]
                    for fact in stale:
                        self._teaching_replay[key].remove(fact)
                        if fact in self.replay_facts:
                            self.replay_facts.remove(fact)

    def _refresh_dictionary_preferences(self) -> None:
        """Apply dictionary definitions that entered the cache since the last restore."""
        if self.taught is None:
            return
        previous_aliases = dict(self.taught.aliases)
        self.taught._reindex_phrases()
        if previous_aliases != self.taught.aliases:
            self._restore_teachings()
            return
        for key in self.taught.words():
            cached = self.dict_cache.get(key)
            if isinstance(cached, str) and cached:
                if key in self.taught_terms or key in self.skipped_teachings:
                    self._restore_teachings()
                    return

    def _conflicted_candidate(self, term: str, text: str) -> bool:
        """Conflicted terms continue without asking for another definition."""
        if not self.skipped_teachings:
            return False
        tl = " ".join(term.lower().split())
        if self.taught is not None and tl:
            tl = self.taught.aliases.get(tl, tl)
        low = " " + " ".join(match_key(t) for t in text.split()) + " "
        for key in self.skipped_teachings:
            if tl == key:
                return True
            if " " in key and f" {key} " in low and tl in key.split():
                return True
            if " " in tl:
                parts = " " + " ".join(match_key(t) for t in tl.split()) + " "
                # Let the individual words of a longer phrase be checked instead.
                if f" {key} " in parts:
                    return True
        return False

    def _taught_phrase_part(self, term: str) -> bool:
        """True if term is one word of a taught multi-word term."""
        tl = term.lower()
        return any(" " in k and tl in k.split() for k in self.taught_terms)

    def taught_context(self, text: str) -> List[str]:
        """Taught terms (or a word of one) that appear in text."""
        low = " " + " ".join(match_key(t) for t in text.split()) + " "
        hits = []
        for key in self.taught_terms:
            k = " ".join(match_key(t) for t in key.split())
            parts = k.split()
            if f" {k} " in low or (len(parts) > 1 and any(f" {p} " in low for p in parts)):
                hits.append(key)
        return hits

    def disputed_context(self, text: str) -> Dict[str, List[str]]:
        """Unresolved disputes relevant to this turn, with their candidate meanings.

        Includes disputed terms in the current message and in recent user
        messages, so a follow-up that refers back to a term still shows the
        dispute. Never includes a term that the dictionary defines.
        """
        if self.taught is None or not self.skipped_teachings:
            return {}
        def matching(message):
            found_keys = list(terms_in(message, self.skipped_teachings)) if message else []
            if message:
                for alias in terms_in(message, self.taught.aliases):
                    key = self.taught.aliases[alias]
                    if key in self.skipped_teachings and key not in found_keys:
                        found_keys.append(key)
            return found_keys

        keys = matching(text)
        window_size = max(0, self.cfg["seq"] * 2 - 1)
        if window_size:
            for m in reversed(self.history[-window_size:]):
                if m.get("role") != "user":
                    continue
                for key in matching(m.get("content", "")):
                    if key not in keys:
                        keys.append(key)
        found: Dict[str, List[str]] = {}
        for key in keys:
            cached = self.dict_cache.get(key)
            if (isinstance(cached, str) and cached) or key in self.taught.dictionary_overrides:
                continue
            candidates = self.taught.disputed_definitions(key)
            if len(candidates) > 1:
                found[key] = candidates
        return found

    def _teaching_command(self, text: str) -> Optional[Dict[str, Any]]:
        command = text.split(maxsplit=1)[0].lower() if text.split() else ""
        is_cmd = command in ("/recall", "/teach")
        if not is_cmd or not self.teachings_path:
            return None
        if self.taught is None:
            reply = f"Teachings not loaded: {self.teaching_error}"
        else:
            self._refresh_dictionary_preferences()
            is_teach = command == "/teach"
            if is_teach and not self.allow_teach_command:
                return self._static_result("/teach is disabled.", teaching_command=True)
            handled, msgs, skipped = self.taught.handle_command(
                text, model=None, skipped=self.skipped_teachings,
                allow_teach_command=self.allow_teach_command)
            if not handled:
                return None
            if is_teach:
                self._restore_teachings()
                recorded = any(who == "system" and m.endswith(" [resolution]") and m.startswith("recorded '")
                               for who, m in msgs)
                if recorded:
                    key = self.taught.canonical(" ".join(text.partition("=")[0].split()[1:]))
                    msgs.extend(("system", n) for n in self.taught.notices([key], kinds=("dictionary",)))
                    if self.pending_unk and self.taught.canonical(self.pending_unk) == key:
                        self.pending_unk = None
            reply = "\n".join(m for who, m in msgs if who != "user")
        return self._static_result(reply, teaching_command=True)

    def _static_result(self, reply: str, **extra: Any) -> Dict[str, Any]:
        out = {
            "turn": self.process.turn,
            "reply": reply,
            "asked_clarification": False,
            "rep_count": self.process.rep_count,
            "temp": self.cfg["temp"],
            "fb_eff": self.cfg["fb_scale"],
            "marks": self.process.marks.tolist(),
            "coord": self.process.coord.tolist(),
        }
        out.update(extra)
        return out

    def lookup_or_fetch(self, word: str) -> str:
        wl = word.lower().strip()
        if self.taught is not None and wl in self.taught.words():
            dictionary = self._web_definition(wl)
            if dictionary:
                return dictionary
        if wl in self.user_glossary:
            return self.user_glossary[wl]
        if wl in self.dict_cache:
            return self.dict_cache[wl]
        if " " not in wl and re.fullmatch(r"[a-z\-]+", wl):
            defin = fetch_definition(wl)
            if defin:
                self.dict_cache[wl] = defin
                if self.dict_cache_path:
                    save_dict_cache(self.dict_cache, self.dict_cache_path)
                return defin
        return ""

    def probe_model_familiarity(self, term: str) -> bool:
        prompt = (
            f"Is '{term}' a real, established word, technical term, acronym, or named entity "
            f"that you genuinely know from standard knowledge (and NOT a made-up, nonce, "
            f"fictional-unfamiliar, or private term)? "
            f"Answer with a single word only: KNOWN or UNKNOWN."
        )
        res = ollama_chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            seed=self.cfg["seed"],
            num_predict=10,
            ollama_url=self.ollama_url,
        )
        ans = res.get("message", {}).get("content", "").strip().upper()
        if "UNKNOWN" in ans:
            return False
        if ans.startswith("KNOWN"):
            return True
        return False

    def _gate_teaching_term(self, term: str, text: str) -> str:
        # Use the full subject of a definition question as the teaching key.
        if self.taught is None:
            return term
        subject = definition_subject(text)
        if not subject:
            return term
        subject_key = " ".join(subject.lower().split())
        term_key = " ".join(term.lower().split())
        if " " not in term:
            return subject if term_key in [match_key(t) for t in subject.split()] else term
        # A TitleCase match can include a sentence-initial command, as in
        # "Explain Quelmar Basket". Remove only that introductory wording.
        if f" {subject_key} " in f" {term_key} " and subject_key != term_key:
            if match_key(text.split()[0]) == term_key.split()[0]:
                prefix = term_key[:len(term_key) - len(subject_key)].strip()
                if term_key == prefix + " " + subject_key:
                    return subject
        return term

    def detect_unfamiliar_terms(self, text: str) -> Tuple[List[str], List[Dict[str, Any]]]:
        candidates = extract_candidate_terms(text)
        unfamiliar: List[str] = []
        trace: List[Dict[str, Any]] = []

        multi_words = [c for c in candidates if " " in c]
        single_words = [c for c in candidates if " " not in c]
        ordered = multi_words + single_words
        flagged_subtokens = set()

        for term in ordered:
            tl = term.lower()
            if " " not in term and tl in flagged_subtokens:
                continue
            if self._conflicted_candidate(term, text):
                trace.append({"term": term, "source": "conflicting_teachings", "known": False})
                continue
            defin = self.lookup_or_fetch(term)
            if defin:
                trace.append({"term": term, "source": "dict_or_glossary", "known": True})
                continue
            if self._taught_phrase_part(term):
                trace.append({"term": term, "source": "taught_phrase_part", "known": True})
                continue
            stem_hit = ""
            if " " not in tl:
                for suf in ("s", "es", "ed", "ing", "ly"):
                    if tl.endswith(suf) and len(tl) - len(suf) >= 4:
                        stem = tl[:-len(suf)]
                        stem_hit = self.lookup_or_fetch(stem)
                        if stem_hit:
                            break
            if stem_hit:
                trace.append({"term": term, "source": "dict_stem", "known": True})
                continue

            is_known = self.probe_model_familiarity(term)
            trace.append({"term": term, "source": "model_probe", "known": is_known})
            if not is_known:
                unfamiliar.append(term)
                for part in tl.split():
                    flagged_subtokens.add(part)

        return unfamiliar, trace

    def _build_system_prompt(self, temp: float, fb_eff: float) -> str:
        parts = [self.base_system_prompt]

        if self.user_glossary:
            gloss = "; ".join(f"{k}: {v}" for k, v in list(self.user_glossary.items())[-8:])
            parts.append(f"User-defined terms: {gloss}.")

        # Taught definitions are injected whenever the term appears in the
        # current message, even if the term is older than the last 8 glossary entries.
        current = getattr(self, "_current_text", "")
        hits = [k for k in self.taught_context(current)] if current else []
        if hits:
            lines = "; ".join(f"{k} = {self.taught_terms[k]}" for k in hits)
            parts.append(
                f"Definitions taught by the user (use exactly these meanings): {lines}.")

        if current and self.taught is not None and self.taught.dictionary_overrides:
            dictionary_hits = terms_in(current, self.taught.dictionary_overrides)
            # Apply the dictionary definition to every prompt, including turns
            # that no longer mention the term, so earlier user definitions in
            # the conversation do not take its place.
            dictionary_hits += [k for k in self.taught.dictionary_overrides
                                if k not in dictionary_hits and k in self.taught._noted_dictionary]
            if dictionary_hits:
                lines = "; ".join(
                    f"{k} = {self.taught.dictionary_overrides[k]}" for k in dictionary_hits)
                parts.append(f"Dictionary definitions (use these meanings): {lines}.")

        if self.enable_replay_buffer and self.replay_facts:
            k = max(1, int(round(self.cfg["seq"] * self.cfg["replay_scale"])))
            pinned = " | ".join(self.replay_facts[:k])
            parts.append(f"Pinned earlier context (replay): {pinned}")

        if self.enable_feedback_steering:
            coord = self.process.coord
            marks = self.process.marks
            dom_idx = int(np.argmax(np.abs(coord))) if np.any(coord) else 0
            dom_val = float(coord[dom_idx])
            marks_mean = float(marks.mean())
            rep = self.process.rep_count
            if rep > 0:
                parts.append(
                    f"[Distinction state: rep={rep}, temp={temp:.2f}, fb={fb_eff:.3f}, "
                    f"coord_dom=d{dom_idx}({dom_val:+.2f}), marks_mean={marks_mean:+.2f}] "
                    f"Stagnation detected: your recent replies are too similar. "
                    f"Break the repetition by changing phrasing, structure, and concrete details "
                    f"while staying accurate and on-task."
                )
            elif fb_eff > 1e-6 and self.process.turn > 1:
                parts.append(
                    f"[Distinction state: coord_dom=d{dom_idx}({dom_val:+.2f}), "
                    f"marks_mean={marks_mean:+.2f}, fb={fb_eff:.3f}] "
                    f"Maintain clear distinctions from prior turns."
                )
        disputed = self.disputed_context(current)
        if disputed:
            # These are candidate meanings only. They are never added to the
            # settled glossary or pinned as replay facts.
            parts.append(
                "DISPUTED TERMS: The user's teachings conflict for the following terms. "
                "Their meanings are unsettled. No candidate is the correct or established meaning.")
            for key, candidates in disputed.items():
                listed = "; ".join(
                    f"candidate {i}: {json.dumps(v, ensure_ascii=False)}"
                    for i, v in enumerate(candidates, 1))
                parts.append(f"DISPUTED '{key}': {listed}.")
            parts.append(
                "When answering, if the user refers to a disputed term, begin by saying that "
                "its meaning is disputed and unsettled, then list all of its candidate meanings above. "
                "Do not choose one candidate as correct. Do not give any other definition, "
                "origin, or meaning for that term. These disputed definitions override any "
                "earlier description of these terms in the conversation.")

        return "\n".join(parts)

    def pin_replay_fact(self, fact: str) -> None:
        if fact and fact not in self.replay_facts:
            self.replay_facts.append(fact)

    def send(self, user_text: str) -> Dict[str, Any]:
        self._turn_notices = []
        result = self._send(user_text)
        if self._turn_notices:
            result["system_messages"] = list(self._turn_notices)
        return result

    def _send(self, user_text: str) -> Dict[str, Any]:
        text = user_text.strip()
        cmd = self._teaching_command(text)
        if cmd is not None:
            return cmd  # bypasses the turn counter, detection and the model
        self.process.turn += 1
        turn = self.process.turn
        self._current_text = text

        if self.pending_unk:
            word = self.pending_unk
            if self.teachings_path:
                if self.taught is None:
                    return self._static_result(
                        f"Teaching could not be saved: {self.teaching_error}",
                        teaching_saved=False)
                try:
                    saved_word = self.taught.canonical(word)
                    if saved_word == " ".join(word.lower().split()):
                        saved_word = word
                    self.taught.remember(saved_word, text)
                except (OSError, ValueError) as exc:
                    return self._static_result(
                        f"Teaching could not be saved: {exc}", teaching_saved=False)
                self._restore_teachings()
            if self.teachings_path:
                key = self.taught.canonical(word)
                if self.taught_terms.get(key) == text:
                    fact = f"{saved_word} = {text}"
                    if fact not in self.replay_facts:
                        self.pin_replay_fact(fact)
                        self._teaching_replay.setdefault(key, []).append(fact)
                self._turn_notices.extend(self.taught.notices(
                    [key], skipped=self.skipped_teachings,
                    allow_teach_command=self.allow_teach_command))
            else:
                self.user_glossary[word.lower()] = text
                self.pin_replay_fact(f"{word} = {text}")
            self.process.decay_on_new_term()
            self.pending_unk = None
            self.process.save_state()
            conflict_key = (self.taught.canonical(word) if self.taught is not None
                            else " ".join(word.lower().split()))
            if conflict_key in self.skipped_teachings:
                return self._static_result(
                    f"Recorded '{word}' = {text}, but earlier teachings of '{word}' differ. "
                    f"Review with /recall {word}.",
                    teaching_conflict=True)
            return {
                "turn": turn,
                "reply": f"Got it — recorded '{word}' = {text}.",
                "asked_clarification": False,
                "defined_term": word,
                "rep_count": self.process.rep_count,
                "temp": self.cfg["temp"],
                "fb_eff": self.cfg["fb_scale"],
                "marks": self.process.marks.tolist(),
                "coord": self.process.coord.tolist(),
            }

        if self.taught is not None:
            self._refresh_dictionary_preferences()
            # Warn once per term per session, then continue with a normal reply.
            self._turn_notices.extend(self.taught.message_notices(
                text, self.skipped_teachings, allow_teach_command=self.allow_teach_command))

        unk_trace: List[Dict[str, Any]] = []
        if self.enable_unknown_gate:
            unfamiliar, unk_trace = self.detect_unfamiliar_terms(text)
            if unfamiliar and self.taught is not None:
                expanded = []
                for term in unfamiliar:
                    full = self._gate_teaching_term(term, text)
                    full_key = self.taught.canonical(full)
                    if full != term and (self._web_definition(full_key)
                                         or full_key in self.taught_terms
                                         or full_key in self.skipped_teachings):
                        continue
                    if full not in expanded:
                        expanded.append(full)
                unfamiliar = expanded
            if unfamiliar:
                self.pending_unk = unfamiliar[0]
                ask = f"what does '{unfamiliar[0]}' mean?"
                self.process.save_state()
                return {
                    "turn": turn,
                    "reply": ask,
                    "asked_clarification": True,
                    "flagged_terms": unfamiliar,
                    "unk_trace": unk_trace,
                    "rep_count": self.process.rep_count,
                    "temp": self.cfg["temp"],
                    "fb_eff": self.cfg["fb_scale"],
                    "marks": self.process.marks.tolist(),
                    "coord": self.process.coord.tolist(),
                }

        marks_u, coord_u, _ = self.process.cue(text, is_model=False)
        append_intermediate(self.memory_path, text, marks_u, coord_u, turn)
        self.process.save_state()

        used_temp, fb_eff = self.process.compute_temp_and_fb()
        repeat_penalty = None
        if self.enable_feedback_steering and self.process.rep_count > 0:
            repeat_penalty = round(1.0 + min(0.25, 0.05 * self.process.rep_count), 3)

        sys_prompt = self._build_system_prompt(used_temp, fb_eff)
        self.history.append({"role": "user", "content": text})
        window_msgs = self.history[-(self.cfg["seq"] * 2):]
        messages = [{"role": "system", "content": sys_prompt}] + window_msgs

        call_seed = self.cfg["seed"] + turn * 17
        res = ollama_chat(
            model=self.model,
            messages=messages,
            temperature=used_temp,
            seed=call_seed,
            num_predict=self.num_predict,
            repeat_penalty=repeat_penalty,
            ollama_url=self.ollama_url,
        )
        reply = res.get("message", {}).get("content", "").strip()
        if not reply:
            reply = "..."
        self.history.append({"role": "assistant", "content": reply})

        vec = self.process._project(reply)
        min_dist = self.process.min_history_dist(vec)

        marks, coord, rep = self.process.cue(reply, is_model=True)
        append_memory(self.memory_path, text, reply, marks, coord, turn, rep, used_temp, fb_eff)
        self.process.save_state()

        return {
            "turn": turn,
            "reply": reply,
            "asked_clarification": False,
            "unk_trace": unk_trace,
            "min_history_dist": min_dist,
            "rep_count": rep,
            "temp": used_temp,
            "fb_eff": fb_eff,
            "repeat_penalty": repeat_penalty,
            "marks": marks.tolist(),
            "coord": coord.tolist(),
        }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Qwen Distinction CLI Chat",
        epilog=("Chat commands: /recall WORD shows all teachings; "
                "/teach WORD = definition settles conflicting user teachings "
                "(dictionary definitions still win); /reset; /quit."))
    parser.add_argument("--model", default="qwen2.5:3b", help="Ollama model name")
    parser.add_argument("--seed", type=int, default=CONFIG["seed"], help="Base RNG seed")
    parser.add_argument("--state", default="state.json", help="State JSON path")
    parser.add_argument("--memory", default="memory.md", help="Memory markdown path")
    parser.add_argument("--dict-cache", default="dict_cache.json", help="Dictionary cache path")
    parser.add_argument("--no-unknown-gate", action="store_true", help="Disable unknown-term clarification gate")
    parser.add_argument("--no-feedback-steering", action="store_true", help="Disable feedback steering note")
    parser.add_argument("--teachings", default="teachings.json",
                        help="Teaching archive for taught definitions and /recall (default: teachings.json)")
    parser.add_argument("--no-teachings", action="store_true", help="Disable persistent teaching memory")
    teach_flags = parser.add_mutually_exclusive_group()
    teach_flags.add_argument("--allow-teach-command", dest="allow_teach_command",
                             action="store_true", default=True,
                             help="Enable /teach WORD = definition to settle conflicting user teachings (default)")
    teach_flags.add_argument("--no-teach-command", dest="allow_teach_command",
                             action="store_false",
                             help="Disable /teach; saved resolutions are still restored")
    args = parser.parse_args()

    wrapper = QwenDistinctionWrapper(
        model=args.model,
        state_path=args.state,
        memory_path=args.memory,
        dict_cache_path=args.dict_cache,
        seed=args.seed,
        enable_unknown_gate=not args.no_unknown_gate,
        enable_feedback_steering=not args.no_feedback_steering,
        load_existing_state=True,
        teachings_path=None if args.no_teachings else args.teachings,
        allow_teach_command=args.allow_teach_command,
    )
    commands = "/quit to exit, /reset to reset state"
    if wrapper.teachings_path:
        commands += ", /recall WORD"
        if wrapper.allow_teach_command:
            commands += ", /teach WORD = definition"
    print(f"QwenDistinction CLI [{args.model}] (type {commands})")
    for note in wrapper.startup_notices:
        print(f"system: {note}")
    while True:
        try:
            line = input("you: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line == "/quit":
            break
        if line == "/reset":
            wrapper.process.reset()
            wrapper.history.clear()
            wrapper.pending_unk = None
            wrapper.process.save_state()
            print("system: state reset")
            continue
        out = wrapper.send(line)
        for note in out.get("system_messages", []):
            print(f"system: {note}")
        print(f"model: {out['reply']}")
        print(
            f"system: T:{out['turn']} rep={out['rep_count']} temp={out['temp']:.2f} "
            f"fb={out['fb_eff']:.3f} dist={out.get('min_history_dist')}"
        )


if __name__ == "__main__":
    main()
