#Pydroid run kivy
# === ALL TUNABLES ===
CONFIG = {
    "seq": 8, "hidden": 256, "rank": 24, "itq_iters": 20, "temp": 0.7,
    "seed": 42, "memory": "memory.md", "state": "state.json",
    "dict_cache": "dict_cache.json", "dist_dim": 8, "coord_decay": 0.85,
    "max_new": 12, "decay_rate": 0.9, "mark_decay": 0.98, "fb_scale": 0.06,
    "temp_boost": 0.12, "temp_cap": 1.4, "hist_len": 5, "stag_thresh": 0.45,
    "rep_decay_start": 5, "train_steps": 200, "train_lr": 0.08,
    "online_lr": 0.03, "online_steps": 2, "replay_scale": 0.5,
    "clip_norm": 1.0, "weight_decay": 1e-3
}

import os
import json
import collections
import urllib.request
from datetime import datetime
import numpy as np
from teaching_memory import TeachingMemory, match_key  # teaching_memory integration
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.clock import Clock

np.random.seed(CONFIG["seed"])
Window.softinput_mode = "below_target"
MEMORY_PATH = CONFIG["memory"]
STATE_PATH = CONFIG["state"]
DICT_CACHE = CONFIG["dict_cache"]
# /teach WORD = definition settles a conflict between stored teachings.
# On by default (Adam, 2026-12-29). Set to False or pass --no-teach-command to turn it off.
ALLOW_TEACH_COMMAND = True

CORPUS = [
    "hello how are you today",
    "the process keeps distinctions clear",
    "relation is the base of meaning",
    "memory holds the prior turns",
    "the model emits a sequence",
    "marks track stable splits",
    "coord integrates successive cues",
    "stagnation raises temperature",
    "feedback bias tethers generation",
    "the phone runs the factors",
    "clear the state to reset",
    "turn counter persists across sessions",
    "coherent text needs prior training",
    "joint itq aligns the factors",
    "binary hypercube holds the signs",
    "what is the current state",
    "how does the process work",
    "keep the distinctions stable",
    "the system continues the loop",
    "please continue the process",
]

# ---------- dictionary ----------
def load_dict_cache():
    if not os.path.exists(DICT_CACHE):
        return {}
    try:
        with open(DICT_CACHE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_dict_cache(cache):
    try:
        with open(DICT_CACHE, "w", encoding="utf-8") as f:
            json.dump(cache, f)
    except Exception:
        pass

def fetch_definition(word):
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        # FIX bug 3: dictionaryapi.dev returns 403 to Python's default
        # User-Agent, and the bare except hid it, so lookups always failed.
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read().decode())
        meanings = data[0].get("meanings", [])
        if meanings and meanings[0].get("definitions"):
            return meanings[0]["definitions"][0].get("definition", "")
    except Exception as exc:
        # FIX bug 3: report the failure instead of swallowing it silently.
        print(f"[dict] lookup failed for '{word}': {type(exc).__name__}: {exc}")
    return ""

def load_or_fetch_dict(words):
    cache = load_dict_cache()
    updated = False
    for w in words:
        if w in ("<pad>", "<unk>") or w in cache:
            continue
        defin = fetch_definition(w)
        if defin:
            cache[w] = defin
            updated = True
    if updated or not os.path.exists(DICT_CACHE):
        save_dict_cache(cache)
    return cache

# ---------- Joint-ITQ ----------
def joint_itq(Z, n_iter):
    r = Z.shape[1]
    Q, _ = np.linalg.qr(np.random.randn(r, r))
    R = Q.copy()
    for _ in range(n_iter):
        B = np.sign(Z @ R)
        B[B == 0] = 1.0
        M = B.T @ Z
        U, _, Vt = np.linalg.svd(M, full_matrices=False)
        R = Vt.T @ U.T
    return R

def init_littlebit2(W, rank, itq_iters):
    d_out, d_in = W.shape
    r = min(rank, d_out, d_in)
    U, S, Vt = np.linalg.svd(W, full_matrices=False)
    U = U[:, :r] * np.sqrt(S[:r])
    V = Vt[:r].T * np.sqrt(S[:r])
    Z = np.vstack([U, V])
    R = joint_itq(Z, itq_iters)
    U, V = U @ R, V @ R

    def rank1(M):
        u, s, vt = np.linalg.svd(np.abs(M), full_matrices=False)
        return u[:, 0] * np.sqrt(s[0]), vt[0] * np.sqrt(s[0])

    h, lu = rank1(U)
    g, lv = rank1(V)
    l = lu * lv
    Ub = np.sign(U)
    Ub[Ub == 0] = 1.0
    Vb = np.sign(V)
    Vb[Vb == 0] = 1.0
    return {"Ub": Ub, "Vb": Vb, "h": h, "l": l, "g": g, "rank": r}

def reconstruct_lb(L):
    """Weight matrix represented by LittleBit factors (see forward_lb)."""
    # Same expression as the original (unused) recon1; * and @ associate left to right.
    return (L["h"][:, None] * L["l"][None, :] * L["Ub"] @ L["Vb"].T) * L["g"]


def _factor_error(W, L):
    if L is None:
        return 0.0
    denom = float(np.linalg.norm(W))
    if denom == 0.0:
        return 0.0
    return float(np.linalg.norm(W - reconstruct_lb(L)) / denom)


def forward_lb(x, L):
    tmp = (x * L["g"]) @ L["Vb"]
    tmp = tmp * L["l"]
    return (tmp @ L["Ub"].T) * L["h"]

def clip_grad(g, clip_norm):
    n = np.linalg.norm(g)
    if n > clip_norm and n > 0:
        g = g * (clip_norm / n)
    return g

# ---------- model ----------
class WordITQ:
    def __init__(self):
        words = sorted(set(" ".join(CORPUS).split()))
        self.words = ["<pad>", "<unk>"] + words
        self.V = len(self.words)
        self.stoi = {w: i for i, w in enumerate(self.words)}
        self.itos = {i: w for i, w in enumerate(self.words)}
        h = CONFIG["hidden"]
        self.E = np.random.randn(self.V, h).astype(np.float32) * 0.05
        self.W1 = np.random.randn(h, h).astype(np.float32) * 0.05
        self.W2 = np.random.randn(self.V, h).astype(np.float32) * 0.05
        self.L1 = self.L2 = None
        rng = np.random.RandomState(CONFIG["seed"] + 2)
        self.W_fb = rng.randn(CONFIG["dist_dim"], h).astype(np.float32) * 0.15
        self.meanings = {}
        self.dict_cache = load_or_fetch_dict(self.words)
        for w, defin in self.dict_cache.items():
            if w in self.stoi:
                self.meanings[w] = defin
        self.drift1 = 0.0
        self.drift2 = 0.0

    def lookup_or_fetch(self, word):
        if word in self.dict_cache:
            return self.dict_cache[word]
        defin = fetch_definition(word)
        if defin:
            self.dict_cache[word] = defin
            save_dict_cache(self.dict_cache)
            return defin
        return ""

    def unknown_words(self, text):
        return [t for t in text.lower().split() if t not in self.stoi]

    def add_word(self, word, meaning=""):
        word = word.lower().strip()
        if not word or word in self.stoi:
            return False
        h = CONFIG["hidden"]
        if not meaning:
            meaning = self.lookup_or_fetch(word)
        if meaning:
            ids = self.tokenize(meaning)
            # semantic init: project definition embedding through W1
            def_emb = self.E[ids].mean(0)
            h_proj = np.tanh(def_emb @ self.W1.T)
            new_e = def_emb.reshape(1, -1)
            new_w2 = h_proj.reshape(1, -1) * 0.1  # small scale
            self.meanings[word] = meaning
        else:
            new_e = np.random.randn(1, h).astype(np.float32) * 0.05
            new_w2 = np.random.randn(1, h).astype(np.float32) * 0.05
        self.E = np.vstack([self.E, new_e])
        self.W2 = np.vstack([self.W2, new_w2])
        idx = self.V
        self.words.append(word)
        self.stoi[word] = idx
        self.itos[idx] = word
        self.V += 1
        self.align()
        return True

    def tokenize(self, text):
        ids = [self.stoi.get(t, 1) for t in text.lower().split()]
        # FIX bug 4 (docstring "Optional separate fix"): keep short inputs as
        # they are instead of replacing them with [<pad>, <unk>]. _step already
        # skips sequences shorter than two tokens.
        return np.array(ids, dtype=np.int32)

    def context_embed(self, ids):
        if len(ids) == 0:
            return np.zeros((1, CONFIG["hidden"]), dtype=np.float32)
        embs = self.E[ids]
        T = embs.shape[0]
        w = np.array([CONFIG["decay_rate"] ** (T - 1 - i) for i in range(T)], dtype=np.float32)
        w /= w.sum() + 1e-8
        return (embs * w[:, None]).sum(0, keepdims=True)

    def _step(self, ids, lr):
        if len(ids) < 2:
            return
        pos = np.random.randint(0, len(ids) - 1)
        ctx = ids[max(0, pos - CONFIG["seq"] + 1):pos + 1]
        target = ids[pos + 1]
        if target >= self.V:
            return
        emb = self.context_embed(ctx)[0]
        h = np.tanh(emb @ self.W1.T)
        logits = h @ self.W2.T
        e = np.exp(logits - logits.max())
        p = e / e.sum()
        dl = p.copy()
        dl[target] -= 1.0

        # true vector backprop + clip + weight decay
        dW2 = np.outer(dl, h)
        dW2 = clip_grad(dW2, CONFIG["clip_norm"])

        # FIX bug 5: compute every gradient from the weights as they were in
        # the forward pass, before any update. Previously W2 was updated before
        # dh used it, and W1 before d_emb used it.
        dh = dl @ self.W2 * (1 - h ** 2)
        dW1 = np.outer(dh, emb)
        dW1 = clip_grad(dW1, CONFIG["clip_norm"])
        d_emb = dh @ self.W1

        self.W2 -= lr * dW2 + CONFIG["weight_decay"] * self.W2
        self.W1 -= lr * dW1 + CONFIG["weight_decay"] * self.W1
        d_emb = clip_grad(d_emb, CONFIG["clip_norm"])
        # accumulate into context tokens (simple uniform for phone safety)
        self.E[ctx] -= lr * 0.15 * d_emb

    def train_corpus(self):
        for s in range(CONFIG["train_steps"]):
            self._step(self.tokenize(CORPUS[s % len(CORPUS)]), CONFIG["train_lr"])
        self.align()

    def online_update(self, text):
        ids = self.tokenize(text)
        replay = self.tokenize(CORPUS[np.random.randint(0, len(CORPUS))])
        for _ in range(CONFIG["online_steps"]):
            self._step(ids, CONFIG["online_lr"])
            self._step(replay, CONFIG["online_lr"] * CONFIG["replay_scale"])
        self.align()

    def align(self):
        self.L1 = init_littlebit2(self.W1, CONFIG["rank"], CONFIG["itq_iters"])
        self.L2 = init_littlebit2(self.W2, CONFIG["rank"], CONFIG["itq_iters"])
        # drift: relative reconstruction error of the factors
        if self.L1 is not None:
            # FIX bugs 1 and 2: recon1 was computed but never used, and drift1/2
            # measured mean |W - sign(W)| (distance from +/-1), not the error of
            # the factors. Now drift = ||W - recon|| / ||W||, where recon is the
            # LittleBit reconstruction diag(h) Ub diag(l) Vb^T diag(g).
            self.drift1 = _factor_error(self.W1, self.L1)
            self.drift2 = _factor_error(self.W2, self.L2)

    def forward_step(self, x):
        if self.L1 is None:
            h = np.tanh(x @ self.W1.T)
            return h @ self.W2.T
        h = np.tanh(forward_lb(x, self.L1))
        return forward_lb(h, self.L2)

    def generate(self, prompt, coord_vec=None, rep_count=0, max_new=None):
        max_new = max_new or CONFIG["max_new"]
        temp = min(CONFIG["temp"] * (1.0 + CONFIG["temp_boost"] * rep_count), CONFIG["temp_cap"])
        fb = CONFIG["fb_scale"]
        if rep_count > CONFIG["rep_decay_start"]:
            fb = max(0.0, fb * (0.7 ** (rep_count - CONFIG["rep_decay_start"])))
        ids = self.tokenize(prompt)
        novel = []
        bias = None
        if coord_vec is not None and len(coord_vec) == CONFIG["dist_dim"] and fb > 1e-6:
            bias = (coord_vec @ self.W_fb) * fb
        for _ in range(max_new):
            emb = self.context_embed(ids[-CONFIG["seq"]:])
            if bias is not None:
                emb = emb + bias.reshape(1, -1)
            logits = self.forward_step(emb)[0]
            if len(logits) > self.V:
                logits = logits[:self.V]
            logits = logits / max(temp, 1e-6)
            e = np.exp(logits - logits.max())
            p = e / e.sum()
            nxt = np.random.choice(self.V, p=p[:self.V])
            word = self.itos.get(nxt, "<unk>")
            if word in ("<pad>", "<unk>"):
                continue
            novel.append(word)
            ids = np.append(ids, nxt)
        suffix = " ".join(novel)
        full = (prompt + " " + suffix).strip()
        return full, suffix, temp, fb

# ---------- distinction ----------
class DistinctionProcess:
    def __init__(self):
        d = CONFIG["dist_dim"]
        self.marks = np.zeros(d, dtype=np.float32)
        self.coord = np.zeros(d, dtype=np.float32)
        self.last_model_vec = np.zeros(d, dtype=np.float32)
        self.model_history = collections.deque(maxlen=CONFIG["hist_len"])
        self.decay = CONFIG["coord_decay"]
        self.rep_count = 0
        self.turn = 0
        rng = np.random.RandomState(CONFIG["seed"] + 1)
        self.char_emb = rng.randn(128, d).astype(np.float32) * 0.3
        self.load_state()

    def load_state(self):
        if not os.path.exists(STATE_PATH):
            return
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.marks = np.array(data.get("marks", self.marks), dtype=np.float32)
            self.coord = np.array(data.get("coord", self.coord), dtype=np.float32)
            self.last_model_vec = np.array(data.get("last_model_vec", self.last_model_vec), dtype=np.float32)
            self.rep_count = int(data.get("rep_count", 0))
            self.turn = int(data.get("turn", 0))
            hist = data.get("model_history", [])
            self.model_history = collections.deque(
                [np.array(v, dtype=np.float32) for v in hist],
                maxlen=CONFIG["hist_len"]
            )
        except Exception:
            pass

    def save_state(self):
        try:
            with open(STATE_PATH, "w", encoding="utf-8") as f:
                json.dump({
                    "marks": self.marks.tolist(),
                    "coord": self.coord.tolist(),
                    "last_model_vec": self.last_model_vec.tolist(),
                    "model_history": [v.tolist() for v in self.model_history],
                    "rep_count": self.rep_count,
                    "turn": self.turn
                }, f)
        except Exception:
            pass

    def _project(self, sequence):
        vec = np.zeros(CONFIG["dist_dim"], dtype=np.float32)
        for c in sequence.lower():
            vec += self.char_emb[ord(c) % 128]
        L = max(len(sequence), 1)
        vec = vec / np.sqrt(L)
        nrm = np.linalg.norm(vec) + 1e-8
        return np.tanh(vec / nrm)

    def cue(self, sequence, is_model=False):
        if not sequence:
            return self.marks.copy(), self.coord.copy(), self.rep_count
        vec = self._project(sequence)
        self.marks *= CONFIG["mark_decay"]
        diff = vec - self.marks
        novel = np.abs(diff) > 0.15
        if np.any(novel):
            self.marks = np.where(novel, vec, self.marks)
        if is_model:
            thresh = CONFIG["stag_thresh"]
            stagnant = any(np.linalg.norm(vec - pv) < thresh for pv in self.model_history)
            self.rep_count = self.rep_count + 1 if stagnant else 0
            self.last_model_vec = vec.copy()
            self.model_history.append(vec.copy())
        self.coord = self.decay * self.coord + (1.0 - self.decay) * vec
        return self.marks.copy(), self.coord.copy(), self.rep_count

    def status(self):
        return (f"marks={np.round(self.marks, 2).tolist()}  "
                f"coord={np.round(self.coord, 2).tolist()}  rep={self.rep_count}")

# ---------- memory ----------
def load_memory():
    if not os.path.exists(MEMORY_PATH):
        return ""
    try:
        with open(MEMORY_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""

def append_intermediate(user_text, marks, coord, turn):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = (
        f"\n## {ts} [T:{turn}] user-cue\n\n"
        f"**you:** {user_text}\n\n"
        f"**marks (post-user):** `{np.round(marks, 2).tolist()}`\n\n"
        f"**coord (post-user):** `{np.round(coord, 2).tolist()}`\n"
    )
    try:
        with open(MEMORY_PATH, "a", encoding="utf-8") as f:
            f.write(entry)
        return True
    except Exception:
        return False

def append_memory(user_text, model_text, marks, coord, turn, rep, temp, fb_eff):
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
        with open(MEMORY_PATH, "a", encoding="utf-8") as f:
            f.write(entry)
        return True
    except Exception:
        return False

# ---------- UI ----------
class Bubble(Label):
    def __init__(self, text, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.size_hint_y = None
        self.text_size = (Window.width - 36, None)
        self.bind(texture_size=lambda i, v: setattr(i, "height", v[1] + 12))

class ChatApp(App):
    def build(self):
        self.title = "Joint-ITQ Chat"
        self.model = WordITQ()
        self.model.train_corpus()
        # teaching_memory integration (docstring step 2)
        path = os.path.join(self.user_data_dir, "teachings.json")
        self.teaching_error = None
        try:
            self.taught = TeachingMemory(path)
            self.skipped = self.taught.restore(self.model)
        except (OSError, ValueError) as exc:
            # Debugged adjustment: a corrupt archive still fails loudly (the
            # message names the file), but build() no longer crashes, and
            # teaching is disabled so the damaged file is never overwritten.
            self.taught = None
            self.skipped = []
            self.teaching_error = str(exc)
        self.process = DistinctionProcess()
        self.turn = self.process.turn
        self.pending_unk = None

        root = BoxLayout(orientation="vertical", padding=6, spacing=4)
        self.monitor = Label(
            text=self._monitor_text(),
            size_hint_y=None, height=56, font_size="13sp",
            halign="left", valign="middle",
            text_size=(Window.width - 24, None)
        )
        root.add_widget(self.monitor)

        self.scroll = ScrollView(size_hint_y=1, do_scroll_x=False, bar_width=8)
        self.box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
        self.box.bind(minimum_height=self.box.setter("height"))
        self.scroll.add_widget(self.box)
        root.add_widget(self.scroll)

        prompt_scroll = ScrollView(size_hint_y=None, height=120, do_scroll_x=False, bar_width=8)
        self.inp = TextInput(
            hint_text="type a message… (multiline)",
            multiline=True, size_hint_y=None, height=120, font_size="16sp"
        )
        self.inp.bind(minimum_height=self.inp.setter("height"))
        prompt_scroll.add_widget(self.inp)
        root.add_widget(prompt_scroll)

        btn_row = BoxLayout(size_hint_y=None, height=44)
        btn_row.add_widget(Button(text="Send", on_press=self.send))
        root.add_widget(btn_row)

        self.inp.bind(focus=self.on_input_focus)
        Window.bind(on_keyboard_height=self.on_keyboard_height)

        mem = load_memory()
        msg = f"loaded memory from {MEMORY_PATH}" if mem.strip() else f"no prior memory — will save to {MEMORY_PATH}"
        self.add_msg("system", msg)
        self.add_msg("system", f"vocab={self.model.V}  dict={len(self.model.dict_cache)}  quality upgrades on")
        # teaching_memory integration (docstring step 2), plus load error
        if self.teaching_error:
            self.add_msg("system", f"Teachings not loaded: {self.teaching_error} "
                                  "Teaching is disabled until the file is fixed or moved.")
        if self.teaching_error is None:
            usage = "Commands: /recall WORD"
            if ALLOW_TEACH_COMMAND:
                usage += "; /teach WORD = definition"
            self.add_msg("system", usage)
        if self.skipped:
            settle = "; settle with /teach WORD = definition" if ALLOW_TEACH_COMMAND else ""
            self.add_msg("system", f"Review with /recall WORD{settle}: " + ", ".join(self.skipped))
        self._update_monitor()
        return root

    def _monitor_text(self, temp=None, fb_eff=None):
        p = self.process
        m = self.model
        t = f"{temp:.2f}" if temp is not None else f"{CONFIG['temp']:.2f}"
        fb = f"{fb_eff:.3f}" if fb_eff is not None else f"{CONFIG['fb_scale']:.3f}"
        return (f"T:{self.turn}  rep:{p.rep_count}  temp:{t}  fb:{fb}  V:{m.V}\n"
                f"d1={m.drift1:.3f}  d2={m.drift2:.3f}  marksμ={p.marks.mean():.2f}")

    def _update_monitor(self, temp=None, fb_eff=None):
        self.monitor.text = self._monitor_text(temp, fb_eff)

    def on_input_focus(self, instance, value):
        if value:
            Clock.schedule_once(lambda dt: self.scroll.scroll_to(
                self.box.children[0] if self.box.children else self.box), 0.15)

    def on_keyboard_height(self, window, height):
        if height > 0 and self.inp.focus:
            Clock.schedule_once(lambda dt: self.scroll.scroll_to(
                self.box.children[0] if self.box.children else self.box), 0.05)

    def add_msg(self, who, text):
        prefix = "you: " if who == "user" else ("model: " if who == "model" else "")
        b = Bubble(text=prefix + text)
        self.box.add_widget(b)
        Clock.schedule_once(lambda dt: self.scroll.scroll_to(b), 0.05)

    def send(self, *args):
        text = self.inp.text.strip()
        self.inp.text = ""
        if not text:
            return
        # teaching_memory integration (docstring step 3), debugged:
        # handle_command accepts a bare "/recall", ignores command case and
        # answers usage errors instead of raising. /teach settles conflicting
        # user teachings (ALLOW_TEACH_COMMAND, on by default).
        command = text.split(maxsplit=1)[0].lower()
        if self.taught is not None:
            before = len(self.taught._rows)
            handled, msgs, self.skipped = self.taught.handle_command(
                text, model=self.model, skipped=self.skipped,
                allow_teach_command=ALLOW_TEACH_COMMAND)
            if handled:
                for who, msg in msgs:
                    self.add_msg(who, msg)
                if (command == "/teach" and len(self.taught._rows) > before
                        and self.pending_unk
                        and self.taught._rows[-1]["word"].lower() == self.pending_unk.lower().strip()):
                    self.pending_unk = None
                    self._update_monitor()
                return
            if command == "/teach":
                self.add_msg("user", text)
                self.add_msg("system", "/teach is disabled.")
                return
        elif command in ("/recall", "/teach"):
            self.add_msg("user", text)
            self.add_msg("system", f"Teachings not loaded: {self.teaching_error}")
            return
        if self.taught is not None:
            # Warn once per term per session, then continue normally.
            for note in self.taught.message_notices(
                    text, self.skipped, allow_teach_command=ALLOW_TEACH_COMMAND):
                self.add_msg("system", note)
        self.turn += 1
        self.process.turn = self.turn
        self.add_msg("user", text)

        if self.pending_unk:
            word = self.pending_unk
            # teaching_memory integration (docstring step 4)
            if self.taught is None:
                self.inp.text = text
                self.add_msg("system", f"Teaching could not be saved: {self.teaching_error}")
                return
            try:
                self.taught.remember(word, text)
            except (OSError, ValueError) as exc:
                self.inp.text = text
                self.add_msg("system", f"Teaching could not be saved: {exc}")
                return
            self.model.add_word(word, meaning=text)
            self.process.marks *= 0.5
            self.process.coord *= 0.5
            self.process.model_history.clear()
            self.process.rep_count = 0
            self.add_msg("system", f"added '{word}' = {text} [state decayed]")
            self.pending_unk = None
            self.process.save_state()
            self._update_monitor()
            return

        unks = self.model.unknown_words(text)
        if self.taught is not None:
            # A conflicted term has no applied meaning. Do not ask again, so
            # the message still trains and generates. Tokenizer uses <unk>.
            taught_words = set(self.taught.words())
            unks = [w for w in unks
                    if not (match_key(w) in self.skipped
                            or (match_key(w) != w and match_key(w) in taught_words
                                and match_key(w) in self.model.stoi))]
        if unks:
            remaining = []
            for w in unks:
                defin = self.model.lookup_or_fetch(w)
                if defin:
                    self.model.add_word(w, meaning=defin)
                    self.add_msg("system", f"looked up '{w}': {defin[:60]}...")
                else:
                    remaining.append(w)
            if remaining:
                self.add_msg("system", f"unknown (no dict): {', '.join(remaining)}")
                self.pending_unk = remaining[0]
                self.add_msg("model", f"what does '{remaining[0]}' mean?")
                self._update_monitor()
                return

        self.model.online_update(text)
        marks_u, coord_u, _ = self.process.cue(text, is_model=False)
        append_intermediate(text, marks_u, coord_u, self.turn)
        self.process.save_state()

        full, suffix, used_temp, fb_eff = self.model.generate(
            text, coord_vec=self.process.coord, rep_count=self.process.rep_count
        )
        if not suffix:
            suffix = "..."
            full = text + " " + suffix

        marks, coord, rep = self.process.cue(suffix, is_model=True)
        self.add_msg("model", full)
        self.add_msg("system", self.process.status() + f"  temp={used_temp:.2f}  fb={fb_eff:.3f}")

        if append_memory(text, full, marks, coord, self.turn, rep, used_temp, fb_eff):
            self.add_msg("system", f"memory written [T:{self.turn}]")
        self.process.save_state()
        self._update_monitor(used_temp, fb_eff)

if __name__ == "__main__":
    import sys
    if "--no-teach-command" in sys.argv:
        sys.argv.remove("--no-teach-command")
        ALLOW_TEACH_COMMAND = False
    ChatApp().run()
