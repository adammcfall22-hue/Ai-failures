#!/usr/bin/env python3
"""Offline tests for teaching_memory.py (debugged copy) and the original.

Run: python3 test_teaching_memory.py
Each test names the issue it checks. Tests that document original behaviour
run against teaching_memory_original.py.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teaching_memory as tm
import teaching_memory_original as orig


class Glossary:
    """Stand-in for WordITQ's vocabulary and meanings."""
    def __init__(self, vocab=(), meanings=None, dictionary=None):
        self.stoi = {w: i for i, w in enumerate(vocab)}
        self.meanings = dict(meanings or {})
        self.dict_cache = dict(dictionary if dictionary is not None else (meanings or {}))
        self.add_calls = []

    def add_word(self, word, meaning=""):
        word = word.lower().strip()
        if not word or word in self.stoi:
            return False
        self.stoi[word] = len(self.stoi)
        if meaning:
            self.meanings[word] = meaning
        self.add_calls.append(word)
        return True


class TeachingMemoryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.path = self.dir / "teachings.json"

    def tearDown(self):
        self._tmp.cleanup()

    # --- original self-test still passes on the debugged copy ---
    def test_builtin_selftest(self):
        tm._test()

    def test_acceptance_roundtrip(self):
        tm.TeachingMemory(self.path).remember("nareth", "keep the state")
        again = tm.TeachingMemory(self.path)
        g = Glossary()
        self.assertEqual(again.restore(g), [])
        self.assertEqual(g.meanings["nareth"], "keep the state")
        self.assertEqual(again.history("nareth")[0]["definition"], "keep the state")

    # --- /recall argument handling ---
    def test_original_history_raises_on_bad_recall_argument(self):
        m = orig.TeachingMemory(self.path)
        for bad in ("", "nareth please"):
            with self.assertRaises(ValueError):
                m.history(bad)
        # The posted snippet only matches "/recall " (with a space).
        self.assertFalse("/recall".startswith("/recall "))

    def test_recall_command_never_raises(self):
        m = tm.TeachingMemory(self.path)
        m.remember("nareth", "keep the state")
        for text in ("/recall", "/recall   ", "/RECALL nareth", "/recall nareth please",
                     "  /recall Nareth ", "/recall ?"):
            handled, msgs, _ = m.handle_command(text)
            self.assertTrue(handled, text)
        _, msgs, _ = m.handle_command("/recall")
        self.assertIn("Usage: /recall WORD", [t for _, t in msgs])
        _, msgs, _ = m.handle_command("/RECALL Nareth")
        self.assertTrue(any("keep the state" in t for _, t in msgs))
        _, msgs, _ = m.handle_command("/recall zorp")
        self.assertIn("No teaching on file.", [t for _, t in msgs])
        handled, _, _ = m.handle_command("recall nareth")
        self.assertFalse(handled)

    def test_recall_shows_conflict(self):
        m = tm.TeachingMemory(self.path)
        m.remember("nareth", "keep the state")
        m.remember("nareth", "clear the state")
        _, msgs, _ = m.handle_command("/recall nareth")
        texts = [t for _, t in msgs]
        self.assertEqual(sum("keep the state" in t or "clear the state" in t for t in texts), 2)
        self.assertTrue(any("conflict" in t for t in texts))

    # --- conflict blocking with punctuation ---
    def test_conflict_terms_punctuation(self):
        self.assertEqual(tm.conflict_terms("What is Nareth?", ["nareth"]), ["nareth"])
        self.assertEqual(tm.conflict_terms('say "nareth", now', ["nareth"]), ["nareth"])
        self.assertEqual(tm.conflict_terms("narethian", ["nareth"]), [])
        # Original snippet comparison misses the punctuated form.
        self.assertNotIn("nareth?", ["nareth"])

    # --- case ---
    def test_case_is_indexed_case_insensitively(self):
        m = tm.TeachingMemory(self.path)
        m.remember("  Nareth ", "keep the state")
        row = m.history("NARETH")[0]
        self.assertEqual(row["word"], "Nareth")  # surrounding spaces removed, case kept
        g = Glossary()
        self.assertEqual(tm.TeachingMemory(self.path).restore(g), [])
        self.assertEqual(g.meanings["nareth"], "keep the state")

    # --- restore vs existing vocabulary / dictionary meanings ---
    def test_restore_corpus_word_without_meaning_is_not_a_conflict(self):
        tm.TeachingMemory(self.path).remember("memory", "a notebook of prior turns")
        g = Glossary(vocab=["memory"])  # in vocab, dictionary gave nothing
        self.assertEqual(orig.TeachingMemory(self.path).restore(Glossary(vocab=["memory"])), ["memory"])
        self.assertEqual(tm.TeachingMemory(self.path).restore(g), [])
        self.assertEqual(g.meanings["memory"], "a notebook of prior turns")

    def test_restore_dictionary_wins_over_different_teaching(self):
        dictionary = "the faculty by which the mind stores information"
        tm.TeachingMemory(self.path).remember("memory", "a notebook of prior turns")
        before = self.path.read_bytes()
        g = Glossary(vocab=["memory"], meanings={"memory": dictionary})
        m = tm.TeachingMemory(self.path)
        self.assertEqual(m.restore(g), [])
        self.assertEqual(g.meanings["memory"], dictionary)
        self.assertEqual(m.dictionary_overrides, {"memory": dictionary})
        self.assertEqual(self.path.read_bytes(), before)
        _, msgs, _ = m.handle_command("/recall memory", model=g)
        self.assertTrue(any("a notebook of prior turns" in text for _, text in msgs))

    def test_restore_existing_same_meaning_ok(self):
        tm.TeachingMemory(self.path).remember("memory", "same")
        g = Glossary(vocab=["memory"], meanings={"memory": "same"})
        self.assertEqual(tm.TeachingMemory(self.path).restore(g), [])

    def test_conflicting_user_records_skipped(self):
        m = tm.TeachingMemory(self.path)
        m.remember("nareth", "keep the state")
        m.remember("nareth", "clear the state")
        g = Glossary()
        self.assertEqual(tm.TeachingMemory(self.path).restore(g), ["nareth"])
        self.assertNotIn("nareth", g.stoi)

    # --- corrupt archives ---
    def test_corrupt_archive_raises_valueerror_with_message(self):
        for bad in (b'{"version": 1, "teachings": [', b"", b"\xff\xfe not utf8"):
            self.path.write_bytes(bad)
            with self.assertRaises(ValueError) as cm:
                tm.TeachingMemory(self.path)
            self.assertIn("Check the original file.", str(cm.exception))
        self.path.write_text(json.dumps({"version": 1, "teachings": [
            {"word": "two words", "definition": "x", "source": "user", "utc": "t"}]}))
        with self.assertRaises(ValueError):
            tm.TeachingMemory(self.path)
        # Original: corrupt JSON raises JSONDecodeError (a ValueError subclass).
        self.path.write_bytes(b"{")
        with self.assertRaises(ValueError):
            orig.TeachingMemory(self.path)

    def test_failed_write_leaves_archive_intact(self):
        m = tm.TeachingMemory(self.path)
        m.remember("nareth", "keep the state")
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            m.remember("two words", "x")
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(len(m.history("nareth")), 1)
        self.assertEqual([p.name for p in self.dir.iterdir()], ["teachings.json"])

    # --- /teach resolution (on by default, Adam 2026-12-29) ---
    def test_teach_enabled_by_default(self):
        m = tm.TeachingMemory(self.path)
        handled, _, _ = m.handle_command("/teach nareth = keep the state")
        self.assertTrue(handled)
        row = tm.TeachingMemory(self.path).history("nareth")[0]
        self.assertEqual(row["source"], "user")
        self.assertIs(row["resolution"], True)
        self.assertEqual(row["definition"], "keep the state")

    def test_teach_can_be_disabled(self):
        m = tm.TeachingMemory(self.path)
        handled, _, _ = m.handle_command("/teach nareth = keep the state", allow_teach_command=False)
        self.assertFalse(handled)
        self.assertFalse(self.path.exists())

    def test_teach_resolves_conflict_and_survives_reload(self):
        m = tm.TeachingMemory(self.path)
        m.remember("nareth", "keep the state")
        m.remember("nareth", "clear the state")
        g = Glossary()
        skipped = m.restore(g)
        self.assertEqual(skipped, ["nareth"])
        handled, msgs, skipped = m.handle_command(
            "/teach nareth = keep the state", model=g, skipped=skipped)
        self.assertTrue(handled)
        self.assertEqual(skipped, [])
        self.assertEqual(g.meanings["nareth"], "keep the state")
        again = tm.TeachingMemory(self.path)
        g2 = Glossary()
        self.assertEqual(again.restore(g2), [])
        self.assertEqual(g2.meanings["nareth"], "keep the state")
        self.assertEqual(len(again.history("nareth")), 3)  # nothing deleted
        # A later plain teaching that disagrees reopens the conflict.
        again.remember("nareth", "something else")
        self.assertEqual(tm.TeachingMemory(self.path).restore(Glossary()), ["nareth"])

    def test_plain_reteaching_does_not_resolve(self):
        m = tm.TeachingMemory(self.path)
        m.remember("nareth", "keep the state")
        m.remember("nareth", "clear the state")
        m.remember("nareth", "clear the state")
        self.assertEqual(tm.TeachingMemory(self.path).restore(Glossary()), ["nareth"])

    def test_teach_usage_errors(self):
        m = tm.TeachingMemory(self.path)
        for bad in ("/teach", "/teach nareth", "/teach nareth =", "/teach two words = x"):
            handled, msgs, _ = m.handle_command(bad)
            self.assertTrue(handled)
            self.assertIn("Usage: /teach WORD = definition", [t for _, t in msgs])
        self.assertFalse(self.path.exists())


    # --- decisions of 2026-12-29 ---
    def dictionary_glossary(self, word="lantern"):
        return Glossary(dictionary={word: "A portable light."})

    def test_restore_alone_applies_latest_resolution(self):
        m = tm.TeachingMemory(self.path)
        g = Glossary()
        m.remember("nareth", "keep the state")
        self.assertEqual(m.restore(g), [])
        m.remember("nareth", "clear the state")
        self.assertEqual(m.restore(g), ["nareth"])
        self.assertNotIn("nareth", g.meanings)
        m.resolve("nareth", "clear the state")
        self.assertEqual(m.restore(g), [])  # same model, old meaning replaced
        self.assertEqual(g.meanings["nareth"], "clear the state")
        m.resolve("nareth", "reset the state")
        again = tm.TeachingMemory(self.path)
        fresh = Glossary()
        self.assertEqual(again.restore(fresh), [])
        self.assertEqual(fresh.meanings["nareth"], "reset the state")
        _, msgs, _ = again.handle_command("/recall nareth", allow_teach_command=False)
        history = [text.split("] ")[-1] for who, text in msgs if who == "system"]
        self.assertEqual(history, ["keep the state", "clear the state", "clear the state", "reset the state"])
        self.assertEqual([bool(r.get("resolution")) for r in again.history("nareth")],
                         [False, False, True, True])

    def test_teach_does_not_override_dictionary(self):
        m = tm.TeachingMemory(self.path)
        m.remember("lantern", "a blue animal")
        m.remember("lantern", "a red animal")
        g = self.dictionary_glossary()
        self.assertEqual(m.restore(g), [])  # dictionary settles the meaning in use
        self.assertEqual(g.meanings["lantern"], "A portable light.")
        handled, msgs, skipped = m.handle_command(
            "/teach lantern = a green animal", model=g, skipped=[])
        self.assertTrue(handled)
        self.assertEqual(skipped, [])
        self.assertEqual(g.meanings["lantern"], "A portable light.")
        notes = [text for _, text in msgs if "Using the dictionary meaning" in text]
        self.assertEqual(len(notes), 1)
        self.assertIn("/recall lantern", notes[0])
        self.assertEqual(m.message_notices("lantern?", skipped), [])
        again = tm.TeachingMemory(self.path)
        fresh = self.dictionary_glossary()
        self.assertEqual(again.restore(fresh), [])
        self.assertEqual(fresh.meanings["lantern"], "A portable light.")
        self.assertEqual([r["definition"] for r in again.history("lantern")],
                         ["a blue animal", "a red animal", "a green animal"])
        self.assertTrue(again.history("lantern")[-1]["resolution"])

    def test_dictionary_lookup_for_new_taught_word(self):
        g = Glossary()
        calls = []
        def lookup(word):
            calls.append(word)
            if word == "lantern":
                g.dict_cache[word] = "A portable light."
                return "A portable light."
            return ""
        g.lookup_or_fetch = lookup
        m = tm.TeachingMemory(self.path)
        m.handle_command("/teach lantern = a blue animal", model=g)
        m.handle_command("/teach nareth = keep the state", model=g)
        self.assertEqual(g.meanings["lantern"], "A portable light.")
        self.assertEqual(g.meanings["nareth"], "keep the state")
        self.assertEqual(calls, ["lantern", "nareth"])

    def test_identical_dictionary_meaning_needs_no_note(self):
        m = tm.TeachingMemory(self.path)
        m.remember("lantern", "A portable light.")
        g = self.dictionary_glossary()
        self.assertEqual(m.restore(g), [])
        self.assertEqual(m.message_notices("lantern"), [])

    def test_conflict_warning_once_per_term_per_session(self):
        m = tm.TeachingMemory(self.path)
        for word in ("nareth", "vondrik"):
            m.remember(word, "keep the state")
            m.remember(word, "clear the state")
        skipped = m.restore(Glossary())
        notes = m.message_notices("Nareth? nareth and vondrik", skipped)
        self.assertEqual(notes, [
            "'nareth' has conflicting definitions; review with /recall nareth or settle with /teach nareth = …",
            "'vondrik' has conflicting definitions; review with /recall vondrik or settle with /teach vondrik = …",
        ])
        self.assertEqual(m.message_notices("nareth vondrik", skipped), [])
        again = tm.TeachingMemory(self.path)
        g = Glossary()
        skipped = again.restore(g)
        self.assertEqual(len(again.message_notices("nareth", skipped)), 1)
        self.assertNotIn("nareth", g.meanings)

    def test_multiword_conflict_warning(self):
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember("Zorblax Protocol", "first")
        m.remember("Zorblax Protocol", "second")
        self.assertEqual(len(m.message_notices("Tell me about Zorblax Protocol.", ["zorblax protocol"])), 1)
        self.assertEqual(m.message_notices("Zorblax Protocol", ["zorblax protocol"]), [])


class DisputedQwenTests(unittest.TestCase):
    """Offline Qwen prompt tests for Adam's 2026-12-29 09:49 PST decisions."""

    first = "keep the state"
    second = "a brass hand bell rung at the start of a night fishing trip"
    third = "a type of cloud that forms only over deserts"

    def setUp(self):
        from unittest.mock import patch
        import qwen_distinction
        self.q = qwen_distinction
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = Path(self._tmp.name) / "teachings.json"
        self.dictionary = {}
        self.prompts = []

        def fake_chat(*args, **kwargs):
            self.prompts.append(kwargs["messages"][0]["content"])
            return {"message": {"content": "ok"}}

        for name, fn in (
            ("fetch_definition", lambda word, *a, **k: self.dictionary.get(word, "")),
            ("ollama_chat", fake_chat),
        ):
            p = patch.object(qwen_distinction, name, side_effect=fn)
            p.start()
            self.addCleanup(p.stop)

    def make(self):
        return self.q.QwenDistinctionWrapper(
            teachings_path=str(self.path), state_path="", memory_path="",
            dict_cache_path="", seed=42, enable_unknown_gate=False)

    def archive(self, values, word="nareth"):
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        for value in values:
            m.remember(word, value)
        return m

    def ask(self, w, text="What is Nareth?"):
        before = len(self.prompts)
        result = w.send(text)
        self.assertEqual(len(self.prompts), before + 1)
        return result, self.prompts[-1]

    def test_disputed_definitions_distinct_and_ordered(self):
        m = self.archive([self.first, self.second, self.first, self.third, self.second])
        self.assertEqual(m.disputed_definitions("NARETH"), [self.first, self.second, self.third])
        self.assertEqual(m.disputed_definitions("unknown"), [])
        m.resolve("nareth", self.second)
        self.assertEqual(m.disputed_definitions("nareth"), [])
        m.remember("nareth", self.third)
        self.assertEqual(tm.TeachingMemory(self.path).disputed_definitions("nareth"),
                         [self.second, self.third])

    def test_prompt_marks_all_conflict_meanings_disputed(self):
        self.archive([self.first, self.second, self.first, self.third])
        before = self.path.read_bytes()
        w = self.make()
        result, prompt = self.ask(w)
        line = next(l for l in prompt.splitlines() if l.startswith("DISPUTED 'nareth':"))
        for value in (self.first, self.second, self.third):
            self.assertEqual(line.count(value), 1)
        self.assertLess(line.index(self.first), line.index(self.second))
        self.assertLess(line.index(self.second), line.index(self.third))
        self.assertIn("unsettled", prompt)
        self.assertNotIn("User-defined terms:", prompt)
        self.assertNotIn("Definitions taught by the user", prompt)
        self.assertEqual(w.user_glossary, {})
        self.assertEqual(w.replay_facts, [])
        self.assertNotIn("Pinned earlier context", prompt)
        self.assertEqual(result["system_messages"], [tm.conflict_warning("nareth")])
        again, prompt2 = self.ask(w)
        self.assertFalse(again.get("system_messages"))
        self.assertIn(line, prompt2)  # still disputed after the one-time warning
        self.assertEqual(self.path.read_bytes(), before)

    def test_conflict_removes_pinned_fact(self):
        w = self.make()
        w.pin_replay_fact("budget = 500")
        w.pending_unk = "nareth"
        w.send(self.first)
        self.assertIn("nareth = " + self.first, w.replay_facts)
        w.pending_unk = "nareth"
        w.send(self.second)
        self.assertEqual(w.replay_facts, ["budget = 500"])
        _, prompt = self.ask(w)
        self.assertIn("DISPUTED 'nareth':", prompt)
        self.assertIn(self.first, prompt)
        self.assertIn(self.second, prompt)
        self.assertEqual(w.replay_facts, ["budget = 500"])

    def test_resolution_and_reopening(self):
        self.archive([self.first, self.second])
        w = self.make()
        self.ask(w)
        w.send(f"/teach nareth = {self.third}")
        result, prompt = self.ask(w)
        self.assertNotIn("DISPUTED", prompt)
        self.assertIn(self.third, prompt)
        self.assertFalse(result.get("system_messages"))
        w.pending_unk = "nareth"
        w.send(self.first)
        _, reopened = self.ask(self.make())
        line = next(l for l in reopened.splitlines() if l.startswith("DISPUTED 'nareth':"))
        self.assertIn(self.first, line)
        self.assertIn(self.third, line)
        self.assertNotIn(self.second, line)

    def test_dictionary_wins_without_dispute(self):
        self.dictionary["lantern"] = "A portable light."
        m = self.archive([self.first, self.second], word="lantern")
        w = self.make()
        result, prompt = self.ask(w, "What is a lantern?")
        self.assertIn("lantern = A portable light.", prompt)
        self.assertNotIn("DISPUTED", prompt)
        w.send(f"/teach lantern = {self.third}")
        _, resolved_prompt = self.ask(self.make(), "What is a lantern?")
        self.assertIn("lantern = A portable light.", resolved_prompt)
        self.assertNotIn("DISPUTED", resolved_prompt)
        for value in (self.first, self.second, self.third):
            self.assertNotIn(value, resolved_prompt)

    def test_dictionary_added_later_removes_dispute(self):
        self.archive([self.first, self.second])
        w = self.make()
        self.ask(w)
        w.dict_cache["nareth"] = "A dictionary meaning."
        _, prompt = self.ask(w)
        self.assertNotIn("DISPUTED", prompt)
        self.assertIn("nareth = A dictionary meaning.", prompt)

    def test_matching_followups_and_multiword_terms(self):
        self.archive([self.first, self.second])
        w = self.make()
        _, unrelated = self.ask(w, "Tell me about narethian.")
        self.assertNotIn("DISPUTED", unrelated)
        self.ask(w, "What is nareth?")
        _, followup = self.ask(w, "What should I do with it?")
        self.assertIn("DISPUTED 'nareth':", followup)
        w.history.clear()
        _, fresh = self.ask(w, "Hello.")
        self.assertNotIn("DISPUTED", fresh)

        self.archive([self.first, self.second], word="Zorblax Protocol")
        w2 = self.make()
        _, multi = self.ask(w2, "Explain Zorblax Protocol.")
        self.assertIn("DISPUTED 'zorblax protocol':", multi)


class MultiwordKeyTests(DisputedQwenTests):
    """The same multi-word concept must use one key from every teaching path."""

    cases = (
        ("brindleox charm", "What is the brindleox charm?",
         "a carved ox figurine kept for luck by farmers",
         "a knot tied in rope to measure tides"),
        ("silver vornel feather", "What does the silver vornel feather mean?",
         "a bookmark given to new librarians",
         "a flag flown by ice fishermen"),
        ("quelmar basket", "Define the quelmar basket.",
         "a basket for collecting moonlit pears",
         "a song played on copper pipes"),
        ("Zorblax Protocol", "Explain Zorblax Protocol.",
         "a method of sorting letters by color",
         "a dance performed before sailing"),
        ("Velmip Lantern", "Define Velmip Lantern.",
         "a lamp carried by underground gardeners",
         "a wooden puzzle with seven pieces"),
    )


    def setUp(self):
        super().setUp()
        self.dictionary.update({
            "charm": "An object believed to have magic power.",
            "silver": "A white metallic element.",
            "feather": "One of the structures forming the plumage of birds.",
            "basket": "A container woven from strips.",
            "lantern": "A portable light.",
        })

    def gated(self):
        w = self.make()
        w.enable_unknown_gate = True
        unknowns = {"brindleox", "vornel", "quelmar", "zorblax", "zorblax protocol",
                    "velmip", "velmip lantern", "nareth"}
        w.probe_model_familiarity = lambda term: not (set(term.lower().split()) & unknowns)
        return w

    def test_gate_saves_full_phrase_and_detects_conflict(self):
        for i, (term, question, first, second) in enumerate(self.cases):
            with self.subTest(term=term):
                self.path = Path(self._tmp.name) / f"gate_{i}.json"
                w = self.gated()
                asked = w.send(question)
                self.assertTrue(asked["asked_clarification"])
                self.assertEqual(w.pending_unk.lower(), term.lower())
                w.send(first)
                self.assertEqual(w.taught.words(), [term.lower()])
                w.taught.remember(term, second)
                restarted = self.gated()
                self.assertEqual(restarted.skipped_teachings, [term.lower()])
                self.assertEqual(restarted.user_glossary, {})
                result, prompt = self.ask(restarted, f"Tell me about {term}.")
                self.assertEqual(result["system_messages"], [tm.conflict_warning(term.lower())])
                line = next(l for l in prompt.splitlines()
                            if l.startswith(f"DISPUTED '{term.lower()}':"))
                self.assertIn(first, line)
                self.assertIn(second, line)
                again, _ = self.ask(restarted, f"Tell me about {term}.")
                self.assertFalse(again.get("system_messages"))

    def test_legacy_split_archives_merge_in_either_order(self):
        for i, (term, question, first, second) in enumerate(self.cases[:3]):
            short = ("brindleox", "vornel", "quelmar")[i]
            for reverse in (False, True):
                with self.subTest(term=term, reverse=reverse):
                    self.path = Path(self._tmp.name) / f"legacy_{i}_{reverse}.json"
                    m = tm.TeachingMemory(self.path, allow_phrases=True)
                    pairs = [(short, first), (term, second)]
                    if reverse:
                        pairs.reverse()
                    for word, definition in pairs:
                        m.remember(word, definition)
                    before = self.path.read_bytes()
                    w = self.gated()
                    self.assertEqual(w.skipped_teachings, [term])
                    self.assertEqual(w.user_glossary, {})
                    result, prompt = self.ask(w, question)
                    self.assertIn(f"DISPUTED '{term}':", prompt)
                    self.assertIn(first, prompt)
                    self.assertIn(second, prompt)
                    self.assertEqual(result["system_messages"], [tm.conflict_warning(term)])
                    for lookup in (short, term):
                        recall = w.send(f"/recall {lookup}")["reply"]
                        self.assertIn(first, recall)
                        self.assertIn(second, recall)
                        self.assertIn("conflict", recall)
                    self.assertEqual(self.path.read_bytes(), before)
                    result, prompt = self.ask(w, f"Hello, {short}.")
                    self.assertIn(f"DISPUTED '{term}':", prompt)
                    self.assertFalse(result.get("system_messages"))

    def test_multiword_resolution_and_reopening(self):
        term, question, first, second = self.cases[0]
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember("brindleox", first)
        m.remember(term, second)
        w = self.gated()
        w.send(f"/teach brindleox = {first}")
        self.assertEqual(w.user_glossary, {term: first})
        w.send(f"/teach {term} = {second}")
        self.assertEqual(self.gated().user_glossary, {term: second})
        w.pending_unk = "brindleox"
        result = w.send(self.third)
        self.assertTrue(result.get("teaching_conflict"))
        self.assertEqual(w.taught.disputed_definitions(term), [second, self.third])
        self.assertEqual(w.replay_facts, [])

    def test_same_session_merge_removes_stale_meaning_and_replay(self):
        term, question, first, second = self.cases[0]
        w = self.gated()
        w.send("Write a sentence using brindleox.")
        self.assertEqual(w.pending_unk, "brindleox")
        w.send(first)
        self.assertEqual(w.user_glossary, {"brindleox": first})
        w.taught.remember(term, first)
        w._restore_teachings()
        self.assertEqual(w.user_glossary, {term: first})
        self.assertIn(f"brindleox = {first}", w.replay_facts)
        w.taught.remember(term, second)
        w._restore_teachings()
        self.assertEqual(w.user_glossary, {})
        self.assertEqual(w.replay_facts, [])

    def test_phrase_punctuation_case_and_whitespace(self):
        term, question, first, second = self.cases[0]
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember("Brindleox   Charm", first)
        m.remember('"brindleox charm"', second)
        w = self.make()
        self.assertEqual(w.skipped_teachings, [term])
        self.assertEqual(w.taught.disputed_definitions(term), [first, second])
        self.assertIn(first, w.send(f"/recall {term}?")["reply"])

    def test_dictionary_requires_exact_whole_multiword_term(self):
        term, question, first, second = self.cases[0]
        # The dictionary definition of "charm" does not define the whole phrase.
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember(term, first)
        m.remember(term, second)
        m.remember("charm", self.third)
        w = self.gated()
        self.assertEqual(w.skipped_teachings, [term])
        self.assertEqual(w.taught.dictionary_overrides.get("charm"), self.dictionary["charm"])

        # A dictionary entry for the short word keeps that word separate.
        self.path = Path(self._tmp.name) / "part.json"
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember("lantern", first)
        m.remember("lantern vornel", second)
        w = self.gated()
        self.assertEqual(w.user_glossary, {"lantern vornel": second})
        self.assertEqual(w.taught.dictionary_overrides.get("lantern"), "A portable light.")

        # An exact dictionary entry for the whole merged phrase wins, even after /teach.
        self.path = Path(self._tmp.name) / "whole.json"
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember("brindleox", first)
        m.remember(term, second)
        w = self.gated()
        w.dict_cache[term] = "A whole-phrase dictionary definition."
        _, prompt = self.ask(w, question)
        self.assertEqual(w.skipped_teachings, [])
        self.assertIn(f"{term} = A whole-phrase dictionary definition.", prompt)
        self.assertNotIn("DISPUTED", prompt)
        w.send(f"/teach brindleox = {self.third}")
        self.assertEqual(w.user_glossary, {})
        self.assertEqual(w.lookup_or_fetch(term), "A whole-phrase dictionary definition.")

    def test_distinct_phrases_and_single_words_unchanged(self):
        m = tm.TeachingMemory(self.path, allow_phrases=True)
        m.remember("brindleox charm", self.first)
        m.remember("velmip charm", self.second)
        m.remember("brindleox basket", self.third)
        m.remember("nareth", self.first)
        w = self.gated()
        self.assertEqual(w.skipped_teachings, [])
        self.assertEqual(set(w.taught.words()),
                         {"brindleox charm", "velmip charm", "brindleox basket", "nareth"})

        self.path = Path(self._tmp.name) / "single.json"
        w = self.gated()
        self.assertEqual(w.send("What is a Nareth?")["reply"], "what does 'Nareth' mean?")
        w.send(self.first)
        self.assertEqual(w.taught.words(), ["nareth"])

        # Kivy's default archive remains single-word only.
        kivy = tm.TeachingMemory(Path(self._tmp.name) / "kivy.json")
        kivy.remember("nareth", self.first)
        with self.assertRaises(ValueError):
            kivy.remember("brindleox charm", self.second)

        # Without teaching memory, the experimental gate keeps its old question.
        plain = self.q.QwenDistinctionWrapper(state_path="", memory_path="", dict_cache_path="")
        plain.probe_model_familiarity = lambda term: term.lower() != "brindleox"
        self.assertEqual(plain.send("What is the brindleox charm?")["reply"],
                         "what does 'brindleox' mean?")


for _name in list(vars(DisputedQwenTests)):
    if _name.startswith("test_"):
        setattr(MultiwordKeyTests, _name, None)

if __name__ == "__main__":
    unittest.main(verbosity=2)
