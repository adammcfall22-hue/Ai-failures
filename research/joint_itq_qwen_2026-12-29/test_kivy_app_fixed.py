#!/usr/bin/env python3
"""Headless acceptance and smoke tests for kivy_app_fixed.py.

Run from a scratch directory so memory.md/state.json/dict_cache.json land there:
    cd /tmp/kivytest && KIVY_NO_ARGS=1 python /workspace/joint-itq-qwen/test_kivy_app_fixed.py
Uses real Kivy (installed in /workspace/joint-itq-qwen/.venv). Each "session" is a
fresh ChatApp whose build() runs, which is what a restart does.
"""
import os
import sys
import json
import shutil
import tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("KIVY_NO_ARGS", "1")

import kivy_app_fixed as app
import original_kivy_app as orig

RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def session(data_dir):
    # user_data_dir is a read-only Kivy property; override it on a subclass.
    cls = type("TestChatApp", (app.ChatApp,), {"user_data_dir": property(lambda self: data_dir)})
    a = cls()
    a.build()
    return a


def say(a, text):
    a.messages = getattr(a, "messages", [])
    a.inp.text = text
    a.send()
    msgs = [c.text for c in reversed(a.box.children)]
    return msgs


def main():
    data_dir = tempfile.mkdtemp(prefix="teach_")
    try:
        # ---------- acceptance test ----------
        a = session(data_dir)
        say(a, "what is nareth")
        asked = a.pending_unk
        say(a, "keep the state")
        stored = json.load(open(os.path.join(data_dir, "teachings.json")))
        check("teach: app asked about 'nareth'", asked == "nareth", f"pending={asked}")
        check("teach: teachings.json holds the phrase", stored["teachings"][0]["definition"] == "keep the state")
        del a

        b = session(data_dir)  # restart
        check("restart: 'nareth' restored into vocabulary", "nareth" in b.model.stoi)
        check("restart: meaning restored", b.model.meanings.get("nareth") == "keep the state")
        msgs = say(b, "/recall nareth")
        check("restart: /recall nareth returns exact phrase", any(m.endswith(" keep the state") for m in msgs), " | ".join(msgs[-2:]))
        turn_before = b.turn
        msgs = say(b, "/recall")
        check("bare /recall gives usage, no crash", any("Usage: /recall WORD" in m for m in msgs))
        msgs = say(b, "/recall nareth extra")
        check("/recall with two words gives usage, no crash", any("Usage: /recall WORD" in m for m in msgs))
        check("/recall does not advance the turn counter", b.turn == turn_before)

        # ---------- conflict handling ----------
        say(b, "what is nareth")  # known now, so no question; teach conflict directly
        b.taught.remember("nareth", "clear the state")
        del b
        c = session(data_dir)
        check("conflict: nareth skipped on restore", "nareth" in c.skipped, str(c.skipped))
        trained, generated = [], []
        real_train, real_generate = c.model.online_update, c.model.generate
        def train_spy(text):
            trained.append(text)
            return real_train(text)
        def generate_spy(prompt, *args, **kwargs):
            generated.append(prompt)
            return real_generate(prompt, *args, **kwargs)
        c.model.online_update = train_spy
        c.model.generate = generate_spy
        warning = "'nareth' has conflicting definitions; review with /recall nareth or settle with /teach nareth = …"
        start_count = len(c.box.children)
        say(c, "tell me about nareth?")
        new = [w.text for w in reversed(c.box.children)][start_count:]
        check("conflict: punctuated mention gives warning", new.count(warning) == 1, " | ".join(new))
        check("conflict: training and generation continue",
              trained == ["tell me about nareth?"] and generated == ["tell me about nareth?"]
              and any(m.startswith("model: ") for m in new), " | ".join(new))
        check("conflict: no taught meaning applied, no question asked",
              "nareth" not in c.model.meanings and c.pending_unk is None)
        start_count = len(c.box.children)
        say(c, "what is nareth")
        new = [w.text for w in reversed(c.box.children)][start_count:]
        check("conflict: warning not repeated in same session",
              warning not in new and len(trained) == 2 and len(generated) == 2, " | ".join(new))
        c2 = session(data_dir)
        new = say(c2, "the nareth keeps distinctions clear")
        check("conflict: warning shown again in a new session", warning in new)
        del c2
        start_count = len(c.box.children)
        say(c, "/recall nareth")
        new = [w.text for w in reversed(c.box.children)][start_count:]
        check("conflict: /recall lists both entries", sum(("keep the state" in m) or ("clear the state" in m) for m in new) == 2,
              " | ".join(new))
        check("/teach enabled by default", app.ALLOW_TEACH_COMMAND is True)
        msgs = say(c, "/teach nareth = keep the state")
        check("/teach resolves conflict", "nareth" not in c.skipped and c.model.meanings.get("nareth") == "keep the state", str(c.skipped))
        rows = json.load(open(os.path.join(data_dir, "teachings.json")))["teachings"]
        check("/teach appends a user resolution",
              len(rows) == 3 and rows[-1]["source"] == "user" and rows[-1].get("resolution") is True
              and rows[-1]["definition"] == "keep the state")
        del c
        c = session(data_dir)
        check("resolution: survives restart", c.skipped == [] and c.model.meanings.get("nareth") == "keep the state")
        start_count = len(c.box.children)
        say(c, "/recall nareth")
        new = [w.text for w in reversed(c.box.children)][start_count:]
        history = [m for m in new if " [user]" in m]
        check("resolution: /recall still shows full history",
              len(history) == 3 and history[0].endswith("keep the state")
              and history[1].endswith("clear the state") and "[resolution] keep the state" in history[2],
              " | ".join(history))
        app.ALLOW_TEACH_COMMAND = False
        try:
            before = open(os.path.join(data_dir, "teachings.json"), "rb").read()
            msgs = say(c, "/teach nareth = clear the state")
            check("/teach opt-out leaves archive unchanged",
                  "/teach is disabled." in msgs
                  and open(os.path.join(data_dir, "teachings.json"), "rb").read() == before)
        finally:
            app.ALLOW_TEACH_COMMAND = True
        del c

        # ---------- dictionary wins ----------
        dict_dir = tempfile.mkdtemp(prefix="teach_dict_")
        try:
            e = session(dict_dir)
            memory_def = app.fetch_definition("memory")
            lantern_def = app.fetch_definition("lantern")
            check("dictionary: real definitions for memory and lantern", bool(memory_def and lantern_def))
            # Simulate an archive written while the dictionary was unavailable.
            e.model.dict_cache["memory"] = memory_def
            e.model.meanings["memory"] = memory_def
            e.taught.remember("memory", "a purple bicycle ridden by a whale")
            e.model.dict_cache.pop("lantern", None)
            ds = e
            start_count = len(ds.box.children)
            say(ds, "/teach lantern = a purple bicycle ridden by a whale")
            new = [w.text for w in reversed(ds.box.children)][start_count:]
            notes = [m for m in new if "Using the dictionary meaning for 'lantern'" in m]
            check("dictionary: /teach keeps dictionary meaning",
                  ds.model.meanings.get("lantern") == lantern_def and "lantern" not in ds.skipped,
                  str(ds.model.meanings.get("lantern")))
            check("dictionary: one note with /recall hint",
                  len(notes) == 1 and "/recall lantern" in notes[0], " | ".join(new))
            # Remove the cached lantern entry to ensure restart looks it up again.
            archive_path = os.path.join(dict_dir, "teachings.json")
            before = open(archive_path, "rb").read()
            del e, ds
            f = session(dict_dir)
            check("dictionary wins: restored corpus and non-corpus words",
                  f.model.meanings.get("memory") == memory_def
                  and f.model.meanings.get("lantern") == lantern_def and f.skipped == [])
            start_count = len(f.box.children)
            say(f, "the memory holds the lantern")
            say(f, "what is the lantern")
            new = [w.text for w in reversed(f.box.children)][start_count:]
            check("dictionary: notes appear once per term",
                  sum("Using the dictionary meaning for 'memory'" in m for m in new) == 1
                  and sum("Using the dictionary meaning for 'lantern'" in m for m in new) == 1,
                  " | ".join(new))
            start_count = len(f.box.children)
            say(f, "/recall lantern")
            new = [w.text for w in reversed(f.box.children)][start_count:]
            check("dictionary: teaching unchanged and visible in /recall",
                  open(archive_path, "rb").read() == before
                  and any("a purple bicycle ridden by a whale" in m for m in new))
            del f
        finally:
            shutil.rmtree(dict_dir, ignore_errors=True)

        # ---------- corrupt archive ----------
        bad_dir = tempfile.mkdtemp(prefix="teach_bad_")
        with open(os.path.join(bad_dir, "teachings.json"), "w") as f:
            f.write('{"version": 1, "teachings": [')
        try:
            d = session(bad_dir)
            msgs = [w.text for w in reversed(d.box.children)]
            check("corrupt archive: build() does not crash", True)
            check("corrupt archive: loud system message", any("Teachings not loaded" in m and "Check the original file" in m for m in msgs))
            say(d, "what is blorple")
            say(d, "a made up thing")
            check("corrupt archive: not overwritten", open(os.path.join(bad_dir, "teachings.json")).read() == '{"version": 1, "teachings": [')
        except Exception as exc:
            check("corrupt archive: build() does not crash", False, repr(exc))
        shutil.rmtree(bad_dir, ignore_errors=True)

        # ---------- smoke: tokenize, training, generation, drift ----------
        np.random.seed(app.CONFIG["seed"])
        m = app.WordITQ()
        check("tokenize: single word kept", m.tokenize("hello").tolist() == [m.stoi["hello"]], str(m.tokenize("hello").tolist()))
        check("tokenize: empty input stays empty", m.tokenize("").tolist() == [])
        check("tokenize(original): single word collapsed to [0, 1]", orig.WordITQ.tokenize(m, "hello").tolist() == [0, 1])
        E_before = m.E.copy()
        m._step(m.tokenize("hello"), 0.08)
        check("_step: single-token input is a no-op", np.array_equal(E_before, m.E))
        l0 = None
        m.train_corpus()
        check("training: factors built", m.L1 is not None and m.L2 is not None)
        check("training: weights finite", np.isfinite(m.W1).all() and np.isfinite(m.W2).all() and np.isfinite(m.E).all())
        out = m.generate("the process keeps distinctions clear")
        check("generation: multi-word prompt", isinstance(out[1], str) and len(out[1].split()) > 0, out[0])
        out1 = m.generate("hello")
        check("generation: single-word prompt", isinstance(out1[1], str), out1[0])
        m.online_update("hello")
        check("online_update: single word does not crash", True)
        check("drift: relative factor error in (0, 1.5)", 0 < m.drift1 < 1.5 and 0 < m.drift2 < 1.5, f"d1={m.drift1:.4f} d2={m.drift2:.4f}")
        base = app._factor_error(m.W1, m.L1)
        saved = m.L1["Ub"].copy()
        m.L1["Ub"] = -m.L1["Ub"]  # flip all signs: reconstruction badly wrong
        worse = app._factor_error(m.W1, m.L1)
        m.L1["Ub"] = saved
        check("drift: rises when factors are corrupted", worse > base, f"{base:.4f} -> {worse:.4f}")
        check("CONFIG unchanged", app.CONFIG == orig.CONFIG)

        # ---------- dictionary user agent ----------
        d = app.fetch_definition("memory")
        check("dictionary lookup returns a definition (User-Agent fix)", bool(d), d[:60])
        print("original fetch_definition('memory'):", repr(orig.fetch_definition("memory"))[:80])
    finally:
        shutil.rmtree(data_dir, ignore_errors=True)
    failed = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
