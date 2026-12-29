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
"""

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def _key(word):
    if not isinstance(word, str) or len(word.split()) != 1:
        raise ValueError("Expected a single word.")
    return word.strip().lower()  # Match WordITQ's lookup convention.


class TeachingMemory:
    def __init__(self, path):
        self.path = Path(path)
        self._rows = []
        self._by_word = {}
        try:
            raw = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return
        data = json.loads(raw)
        if (not isinstance(data, dict) or data.get("version") != 1
                or not isinstance(data.get("teachings"), list)):
            raise ValueError("Unsupported teaching archive. Check the original file.")
        for row in data["teachings"]:
            if (not isinstance(row, dict) or row.get("source") != "user"
                    or not all(isinstance(row.get(k), str) and row[k].strip()
                               for k in ("word", "definition", "utc"))):
                raise ValueError("Invalid teaching record. Check the original file.")
            self._index(row)

    def _index(self, row):
        key = _key(row["word"])
        self._by_word.setdefault(key, []).append(row)
        self._rows.append(row)

    def history(self, word):
        """Return every matching teaching, in entry order, as separate copies."""
        return [row.copy() for row in self._by_word.get(_key(word), ())]

    def remember(self, word, definition):
        """Commit before acknowledging. Leave existing records intact on error."""
        _key(word)
        if not isinstance(definition, str) or not definition.strip():
            raise ValueError("Expected a nonempty definition.")
        row = {"word": word, "definition": definition, "source": "user",
               "utc": datetime.now(timezone.utc).isoformat()}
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
        finally:
            if tmp is not None:
                try:
                    os.unlink(tmp)
                except FileNotFoundError:
                    pass
        self._index(row)

    def restore(self, model):
        """Rebuild unambiguous entries. Return words requiring human review."""
        skipped = []
        for word, rows in self._by_word.items():
            definitions = {row["definition"] for row in rows}
            if len(definitions) != 1:
                skipped.append(word)
                continue
            definition = rows[0]["definition"]
            if word in model.stoi:
                if model.meanings.get(word) != definition:
                    skipped.append(word)
                continue
            if not model.add_word(word, meaning=definition):
                skipped.append(word)
        return skipped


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
