"""Keep user-taught definitions readable independently of WordITQ.

Run this file alone for an offline test. It uses a temporary directory.
To try it in the posted Pydroid app, put the file beside your script.
The snippets below include indentation for the posted code.

1. Add the import at the top of the app.

from teaching_memory import TeachingMemory

2. In ChatApp.build(), immediately after self.model.train_corpus() add

        path = os.path.join(self.user_data_dir, "teachings.json")
        self.taught = TeachingMemory(path)
        self.skipped = self.taught.restore(self.model)

Immediately before return root, display any conflicts with

        if self.skipped:
            self.add_msg("system", "Review with /recall WORD: " + ", ".join(self.skipped))

3. In send(), just before self.turn += 1, insert this exact lookup.
It bypasses training, generation and the network.

        if text.startswith("/recall "):
            word = text.split(maxsplit=1)[1]
            rows = self.taught.history(word)
            self.add_msg("user", text)
            if not rows:
                self.add_msg("system", "No teaching on file.")
            for row in rows:
                self.add_msg("system", row["utc"] + " [user] " + row["definition"])
            return
        if not self.pending_unk:
            for term in text.lower().split():
                if term in self.skipped:
                    self.add_msg("system", f"Review the stored entries with /recall {term}")
                    return

4. In the pending_unk branch, immediately before the existing
self.model.add_word(word, meaning=text) line, insert

            try:
                self.taught.remember(word, text)
            except (OSError, ValueError) as exc:
                self.inp.text = text
                self.add_msg("system", f"Teaching could not be saved: {exc}")
                return

Try teaching 'nareth' the phrase 'keep the state'. Restart the app and
type /recall nareth. The reply should include the exact phrase.

Optional separate fix in WordITQ.tokenize(): use
        return np.array(ids, dtype=np.int32)
The existing _step already skips sequences shorter than two tokens.

Scope: One local writer. Back up teachings.json separately. The file stores
the text passed by send() after stripping leading and trailing whitespace.
It does not store weights, conversation turns or web dictionary entries.
Restoring calls add_word for each new unambiguous term, which may be slow
with a large glossary since this WordITQ rebuilds its factors on each call.

Debugged copy (see CHANGES.md). Behaviour of the archive format is unchanged.
- Use handle_command(text) for /recall: it accepts a bare "/recall", ignores
  case, and never raises on a missing or multi-word argument.
- Use conflict_terms(text, skipped) instead of text.lower().split() so that
  punctuation ("nareth?") still matches a skipped term.
- On by default (Adam, 2026-12-29): "/teach WORD = definition" settles a
  conflict between user teachings by appending a record marked
  "resolution": true. Set allow_teach_command=False to turn it off.
  Plain remember() records never settle a conflict.
- A web dictionary definition always wins over any user teaching of the same word,
  including a /teach resolution (confirmed by Adam, 2026-12-29 09:49 PST).
  The teaching stays in the archive.
- A conflicted term warns once per session and processing continues with no
  taught meaning applied as fact. The Qwen wrapper shows all distinct meanings
  of the current dispute, marked as disputed (disputed_definitions()).
"""

import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def _key(word, allow_phrase=False):
    # allow_phrase (Qwen wrapper only): its unknown-term gate can ask about a
    # multi-word term such as "Zorblax Protocol". Default stays single-word.
    if not isinstance(word, str) or not word.split() or (len(word.split()) != 1 and not allow_phrase):
        raise ValueError("Expected a single word.")
    return " ".join(word.lower().split())  # Match WordITQ's lookup convention.


# Edge punctuation that WordITQ's whitespace split leaves attached to a token
# ("nareth?"). Used only for matching, never for stored text.
_EDGE_PUNCT = ".,?!:;\"'()[]{}<>\u201c\u201d\u2018\u2019\u2026"


def match_key(token):
    """Lowercased token without surrounding punctuation, for comparisons only."""
    return token.strip().strip(_EDGE_PUNCT).lower()


def conflict_warning(term, allow_teach_command=True):
    if allow_teach_command:
        return (f"'{term}' has conflicting definitions; review with /recall {term} "
                f"or settle with /teach {term} = …")
    return f"'{term}' has conflicting definitions; review with /recall {term}"


def dictionary_note(term):
    return (f"Using the dictionary meaning for '{term}'; your teaching is saved "
            f"but not applied. Review with /recall {term}.")


def terms_in(text, terms):
    """Single-word or multi-word terms that appear in text, in the given order."""
    low = " " + " ".join(match_key(t) for t in text.split()) + " "
    found = []
    for term in terms:
        k = " ".join(match_key(t) for t in term.split())
        if f" {k} " in low and term not in found:
            found.append(term)
    return found


def conflict_terms(text, skipped):
    """Skipped terms that appear in text, ignoring case and edge punctuation."""
    skipped = set(skipped or ())
    found = []
    for tok in text.split():
        k = match_key(tok)
        if k in skipped and k not in found:
            found.append(k)
    return found


class TeachingMemory:
    def __init__(self, path, allow_phrases=False):
        self.allow_phrases = allow_phrases
        self.path = Path(path)
        self._rows = []
        self._by_word = {}
        self.aliases = {}  # Qwen only: short gate key -> full multi-word key
        self._phrase_dictionary = None
        self._phrase_exclusions = set()
        # Session-only state; none of this is written to the archive.
        self.dictionary_overrides = {}
        self._dictionary_checked = set()
        self._noted_dictionary = set()
        self._warned_conflicts = set()
        try:
            raw = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return
        except UnicodeDecodeError as exc:
            # Same intent as the checks below: fail loudly, name the file.
            raise ValueError(
                f"Teaching archive {self.path} is not UTF-8 text ({exc}). "
                "Check the original file.") from exc
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            # Corrupt or partly written file. Still an error (a ValueError, so
            # callers that catch ValueError see it), but with a clear message.
            raise ValueError(
                f"Teaching archive {self.path} is not valid JSON ({exc}). "
                "Check the original file.") from exc
        if (not isinstance(data, dict) or data.get("version") != 1
                or not isinstance(data.get("teachings"), list)):
            raise ValueError("Unsupported teaching archive. Check the original file.")
        for row in data["teachings"]:
            if (not isinstance(row, dict) or row.get("source") != "user"
                    or not all(isinstance(row.get(k), str) and row[k].strip()
                               for k in ("word", "definition", "utc"))):
                raise ValueError("Invalid teaching record. Check the original file.")
            try:
                _key(row["word"], self.allow_phrases)  # A bad "word" used to fail later, in restore().
            except ValueError:
                raise ValueError("Invalid teaching record. Check the original file.")
            if "resolution" in row and not isinstance(row["resolution"], bool):
                raise ValueError("Invalid teaching record. Check the original file.")
            self._index(row)

    def _index(self, row):
        key = _key(row["word"], self.allow_phrases)
        self._rows.append(row)
        if self._phrase_dictionary is not None:
            self._reindex_phrases()
        else:
            self._by_word.setdefault(key, []).append(row)

    def enable_phrase_aliases(self, dictionary, exclusions=()):
        """Group older short gate keys with their full phrases (Qwen wrapper).

        The archive itself is not rewritten. dictionary(term) must return only
        an exact dictionary definition of term. A dictionary-defined single word is
        never merged with a longer phrase.
        """
        if not self.allow_phrases:
            return
        self._phrase_dictionary = dictionary
        self._phrase_exclusions = set(exclusions)
        self._reindex_phrases()

    def canonical(self, word):
        key = _key(word, self.allow_phrases)
        if self._phrase_dictionary is not None:
            key = self._base_key(word)
        return self.aliases.get(key, key)

    def _base_key(self, word):
        key = _key(word, self.allow_phrases)
        if " " in key:
            cleaned = " ".join(t for t in (match_key(t) for t in key.split()) if t)
            if cleaned and " " in cleaned:
                return cleaned
        return key

    def _reindex_phrases(self):
        dictionary = self._phrase_dictionary
        if dictionary is None:
            return
        keys = list(dict.fromkeys(self._base_key(row["word"]) for row in self._rows))
        aliases = {}
        seen = []

        def matches(short, phrase):
            if " " in short or " " not in phrase:
                return False
            if len(short) <= 3 or short in self._phrase_exclusions:
                return False
            if short not in [match_key(t) for t in phrase.split()]:
                return False
            return not dictionary(short)

        for key in keys:
            if " " not in key:
                candidates = [p for p in seen if matches(key, p)]
                if len(candidates) == 1:
                    phrase = candidates[0]
                    if phrase not in aliases.values():
                        aliases[key] = phrase
            else:
                candidates = [w for w in seen if matches(w, key)
                              and (w not in aliases)]
                if len(candidates) == 1:
                    short = candidates[0]
                    # Do not guess if the short word also occurs in another
                    # earlier phrase, or if that phrase already has an alias.
                    related = [p for p in seen if matches(short, p)]
                    if not related:
                        aliases[short] = key
            seen.append(key)

        grouped = {}
        for row in self._rows:
            base = self._base_key(row["word"])
            key = aliases.get(base, base)
            grouped.setdefault(key, []).append(row)
        self.aliases = aliases
        self._by_word = grouped
        for alias in aliases:
            self.dictionary_overrides.pop(alias, None)

    def history(self, word):
        """Return every matching teaching, in entry order, as separate copies."""
        return [row.copy() for row in self._by_word.get(self.canonical(word), ())]

    def remember(self, word, definition, resolution=False):
        """Commit before acknowledging. Leave existing records intact on error.

        resolution=True (/teach command) marks this record as the
        user's decision for this word; see restore().
        """
        _key(word, self.allow_phrases)
        if not isinstance(definition, str) or not definition.strip():
            raise ValueError("Expected a nonempty definition.")
        word = word.strip()  # Index already used the stripped form.
        row = {"word": word, "definition": definition, "source": "user",
               "utc": datetime.now(timezone.utc).isoformat()}
        if resolution:
            row["resolution"] = True
        data = {"version": 1, "teachings": self._rows + [row]}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=str(self.path.parent),
                prefix=".teachings-", delete=False
            ) as f:
                tmp = f.name
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.write("\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
            tmp = None
            self._sync_dir()
        finally:
            if tmp is not None:
                try:
                    os.unlink(tmp)
                except FileNotFoundError:
                    pass
        self._index(row)

    def _sync_dir(self):
        """Best effort: make the rename itself durable. Not supported everywhere."""
        try:
            fd = os.open(str(self.path.parent), os.O_RDONLY)
        except OSError:
            return
        try:
            os.fsync(fd)
        except OSError:
            pass
        finally:
            os.close(fd)

    def words(self):
        """All taught terms (normalized keys), in first-entry order."""
        return list(self._by_word)

    def effective(self, word):
        """Definition in force for word, or None if it needs human review.

        Without a resolution record, every record must agree (original rule).
        With resolution records (/teach), the latest resolution and
        every record after it must agree; earlier records stay in history.
        """
        rows = self._by_word.get(self.canonical(word), [])
        if not rows:
            return None
        start = 0
        for i, row in enumerate(rows):
            if row.get("resolution") is True:
                start = i
        if len({row["definition"] for row in rows[start:]}) != 1:
            return None
        return rows[start]["definition"]

    def disputed_definitions(self, word):
        """Distinct meanings still in conflict, in first-entry order.

        Empty if the word is unknown or has a single effective meaning.
        Uses the same records as effective(): everything since the latest
        /teach resolution. Earlier superseded meanings remain available
        through history(). Dictionary precedence is decided by the caller.
        """
        if self.effective(word) is not None:
            return []
        rows = self._by_word.get(self.canonical(word), [])
        start = 0
        for i, row in enumerate(rows):
            if row.get("resolution") is True:
                start = i
        return list(dict.fromkeys(row["definition"] for row in rows[start:]))

    def resolve(self, word, definition):
        """Append an authoritative record that settles a conflict between user teachings."""
        self.remember(word, definition, resolution=True)

    def differs_from_dictionary(self, word, dictionary):
        """True if the user teachings now in question differ from dictionary.

        Only the latest resolution and records after it are in question.
        """
        if not dictionary:
            return False
        rows = self._by_word.get(self.canonical(word), [])
        start = 0
        for i, row in enumerate(rows):
            if row.get("resolution") is True:
                start = i
        return any(row["definition"] != dictionary for row in rows[start:])

    def set_dictionary(self, word, dictionary):
        """Record, for this session only, whether the dictionary overrides word."""
        if self.differs_from_dictionary(word, dictionary):
            self.dictionary_overrides[word] = dictionary
        else:
            self.dictionary_overrides.pop(word, None)

    def dictionary_model_definition(self, model, word):
        """Web dictionary meaning known to model, looking it up once per session."""
        cache = getattr(model, "dict_cache", None)
        if not isinstance(cache, dict):
            # Stand-in models have no separate dictionary: a meaning that is
            # present and is not one of this word's teachings is pre-existing.
            previous = self.dictionary_overrides.get(word)
            if previous:
                return previous
            current = model.meanings.get(word) if word in model.stoi else None
            if current and current not in {r["definition"] for r in self._by_word.get(word, [])}:
                return current
            return ""
        defin = cache.get(word)
        if isinstance(defin, str) and defin:
            return defin
        if word not in self._dictionary_checked:
            self._dictionary_checked.add(word)
            lookup = getattr(model, "lookup_or_fetch", None)
            if callable(lookup):
                defin = lookup(word)
                if isinstance(defin, str) and defin:
                    return defin
        return ""

    def notices(self, terms, kinds=("dictionary", "conflict"), skipped=(), allow_teach_command=True):
        """One-time (per term, per session) dictionary notes and conflict warnings."""
        out = []
        for term in terms:
            if "dictionary" in kinds and term in self.dictionary_overrides:
                if term not in self._noted_dictionary:
                    self._noted_dictionary.add(term)
                    out.append(dictionary_note(term))
            if "conflict" in kinds and term in skipped:
                if term not in self._warned_conflicts:
                    self._warned_conflicts.add(term)
                    out.append(conflict_warning(term, allow_teach_command))
        return out

    def message_notices(self, text, skipped=(), allow_teach_command=True):
        """Notes and warnings for the taught terms mentioned in a message."""
        out = []
        if not self._by_word:
            return out
        dictionary = terms_in(text, self.dictionary_overrides)
        for alias in terms_in(text, self.aliases):
            key = self.aliases[alias]
            if key in self.dictionary_overrides and key not in dictionary:
                dictionary.append(key)
        out.extend(self.notices(dictionary, kinds=("dictionary",)))
        single = conflict_terms(text, [k for k in skipped if " " not in k])
        multi = terms_in(text, [k for k in skipped if " " in k])
        for alias in terms_in(text, self.aliases):
            key = self.aliases[alias]
            if key in skipped and key not in multi:
                multi.append(key)
        out.extend(self.notices(single + multi, kinds=("conflict",), skipped=skipped,
                                allow_teach_command=allow_teach_command))
        return out

    def restore(self, model):
        """Rebuild entries. Return words whose user teachings still conflict.

        The web dictionary always wins over any user teaching, including a
        /teach resolution (confirmed by Adam). Otherwise the latest
        /teach resolution wins over all earlier teachings. The archive is not
        changed.
        """
        skipped = []
        previous_dictionaries = dict(self.dictionary_overrides)
        for word, rows in self._by_word.items():
            definition = self.effective(word)
            dictionary = self.dictionary_model_definition(model, word)
            self.set_dictionary(word, dictionary)
            if dictionary:
                if word not in model.stoi:
                    if not model.add_word(word, meaning=dictionary):
                        skipped.append(word)
                        continue
                model.meanings[word] = dictionary
                continue
            user_meanings = {row["definition"] for row in rows}
            if definition is None:
                # Conflicted: apply no taught meaning.
                if word in model.stoi and model.meanings.get(word) in user_meanings:
                    model.meanings.pop(word, None)
                skipped.append(word)
                continue
            if word in model.stoi:
                current = model.meanings.get(word)
                if (current is None or current == definition or current in user_meanings
                        or current == previous_dictionaries.get(word)):
                    # In the vocabulary without a meaning, or holding an earlier
                    # user teaching: the definition now in force replaces it.
                    model.meanings[word] = definition
                else:
                    # A pre-existing meaning on a model with no separate
                    # dictionary. Keep it, as the dictionary would.
                    self.set_dictionary(word, current)
                continue
            if not model.add_word(word, meaning=definition):
                skipped.append(word)
        return skipped

    def handle_command(self, text, model=None, skipped=None, allow_teach_command=True):
        """Handle /recall and /teach.

        Returns (handled, messages, skipped). messages is a list of
        (who, text) pairs. skipped is the updated review list when model is
        given and a /teach changed the archive, otherwise the input list.
        Never raises because of what the user typed.
        """
        parts = text.strip().split(maxsplit=1)
        if not parts:
            return False, [], skipped
        cmd = parts[0].lower()
        if cmd not in ("/recall", "/teach"):
            return False, [], skipped
        if cmd == "/teach" and not allow_teach_command:
            return False, [], skipped
        arg = parts[1].strip() if len(parts) > 1 else ""
        key = _key(arg, self.allow_phrases) if cmd == "/recall" and arg.split() and (
            len(arg.split()) == 1 or self.allow_phrases) else ""
        if key:
            key = self.canonical(key)
        if cmd == "/recall":
            msgs = [("user", text)]
            words = arg.split()
            if not words or (len(words) != 1 and not self.allow_phrases):
                msgs.append(("system", "Usage: /recall WORD"))
                return True, msgs, skipped
            try:
                rows = self.history(" ".join(words))
            except ValueError as exc:
                msgs.append(("system", str(exc)))
                return True, msgs, skipped
            if not rows:
                msgs.append(("system", "No teaching on file."))
            for row in rows:
                tag = " [resolution]" if row.get("resolution") is True else ""
                msgs.append(("system", row["utc"] + " [user]" + tag + " " + row["definition"]))
            if rows and key in self.dictionary_overrides:
                msgs.append(("system", f"The dictionary meaning is in use: {self.dictionary_overrides[key]}"))
            elif rows and self.effective(" ".join(words)) is None:
                settle = (f" Settle with /teach {key} = definition." if allow_teach_command else "")
                msgs.append(("system", "These entries conflict; none is applied until reviewed." + settle))
            return True, msgs, skipped
        # /teach WORD = definition
        msgs = [("user", text)]
        word, sep, definition = arg.partition("=")
        word, definition = word.strip(), definition.strip()
        if not sep or not word.split() or (len(word.split()) != 1 and not self.allow_phrases) or not definition:
            msgs.append(("system", "Usage: /teach WORD = definition"))
            return True, msgs, skipped
        try:
            self.resolve(word, definition)
        except (OSError, ValueError) as exc:
            msgs.append(("system", f"Teaching could not be saved: {exc}"))
            return True, msgs, skipped
        msgs.append(("system", f"recorded '{word}' = {definition} [resolution]"))
        if model is not None:
            key = self.canonical(word)
            # Let restore() choose: the dictionary wins, else this resolution.
            skipped = self.restore(model)
            msgs.extend(("system", n) for n in self.notices([key], kinds=("dictionary",)))
        return True, msgs, skipped


def _test():
    # This stand-in checks the interface without importing Kivy or NumPy.
    class Glossary:
        def __init__(self):
            self.stoi = {}
            self.meanings = {}

        def add_word(self, word, meaning):
            self.stoi[word] = len(self.stoi)
            self.meanings[word] = meaning
            return True

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "teachings.json"
        for i, phrase in enumerate(("keep the state", "clear the state")):
            trial = Path(folder) / (str(i) + ".json")
            TeachingMemory(trial).remember("nareth", phrase)
            reloaded = TeachingMemory(trial)
            model = Glossary()
            assert reloaded.restore(model) == []
            assert model.meanings["nareth"] == phrase
            assert reloaded.history("Nareth")[0]["definition"] == phrase
            print("Recovered after reload:", phrase)
        archive = TeachingMemory(path)
        archive.remember("nareth", "keep the state")
        archive.remember("nareth", "clear the state")
        archive.remember("기억", "memory\nmémoire")
        fresh = TeachingMemory(path)
        model = Glossary()
        assert fresh.restore(model) == ["nareth"]
        assert "nareth" not in model.stoi
        assert [r["definition"] for r in fresh.history("nareth")] == [
            "keep the state", "clear the state"]
        assert model.meanings["기억"] == "memory\nmémoire"
        print("Both conflicting records retained. No automatic choice.")
        print("Unicode and multiline lookup passed.")


if __name__ == "__main__":
    _test()
