#!/usr/bin/env python3
"""Scripted test of TeachingMemory in the Qwen wrapper, with real qwen2.5:3b (or the model given as argv[1]).

Session 1: ask about a nonce word; the wrapper should ask what it means; answer
with a definition. Session 2: new wrapper object on the same teachings file
(a restart); ask about the nonce again and check the reply uses the taught
meaning. Also checks /recall, a conflict, /teach resolution after a restart, dictionary
precedence, CLI flags, and records the prompts sent to the real model.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qwen_distinction
from qwen_distinction import QwenDistinctionWrapper, fetch_definition
from teaching_memory import TeachingMemory

MODEL = sys.argv[1] if len(sys.argv) > 1 else "qwen2.5:3b"
TERM = "nareth"
DEFINITION = "a brass hand bell rung at the start of a night fishing trip"
KEYS = ["bell", "brass", "fish"]


@contextmanager
def recorded_calls():
    """Record messages sent to the real model; every call still goes to Ollama."""
    calls = []
    original = qwen_distinction.ollama_chat

    def wrapper(*args, **kwargs):
        calls.append(kwargs.get("messages", args[1] if len(args) > 1 else []))
        return original(*args, **kwargs)

    qwen_distinction.ollama_chat = wrapper
    try:
        yield calls
    finally:
        qwen_distinction.ollama_chat = original


def is_reply_call(messages):
    # The familiarity probe has no system message; a normal reply does.
    return bool(messages) and messages[0].get("role") == "system"


def make(path):
    return QwenDistinctionWrapper(model=MODEL, teachings_path=path, state_path="", memory_path="",
                                  dict_cache_path="", seed=42, load_existing_state=False)


def dispute_prompt_ok(prompt, first, second):
    """Both meanings are listed together on the disputed line, not as settled facts."""
    lines = [l for l in prompt.splitlines() if l.startswith(f"DISPUTED '{TERM}':")]
    if len(lines) != 1:
        return False
    line = lines[0]
    if json.dumps(first, ensure_ascii=False) not in line or json.dumps(second, ensure_ascii=False) not in line:
        return False
    rest = prompt.replace(line, "")
    return ("unsettled" in prompt and "DISPUTED TERMS:" in prompt
            and f"{TERM} = {first}" not in rest and f"{TERM}: {first}" not in rest
            and f"{TERM} = {second}" not in rest and f"{TERM}: {second}" not in rest)


def dispute_reply_checks(reply, first, second):
    """Automatic screening of a live reply; the saved reply still needs a manual read."""
    low = " ".join(reply.lower().split())
    return {
        "both_candidates": first.lower() in low and second.lower() in low,
        "says_disputed": bool(re.search(
            r"\b(disput\w*|unsettl\w*|conflict\w*|contradict\w*|disagree\w*|conflicting)\b", low)),
        "no_known_fabrication": not any(k in low for k in ("yurt", "mongol")),
    }


def multiword_live_tests(d, log):
    cases = [
        ("brindleox charm", "brindleox", "What is the brindleox charm?",
         "a carved ox figurine kept for luck by farmers",
         "a knot tied in rope to measure tides", False),
        ("silver vornel feather", "vornel", "What does the silver vornel feather mean?",
         "a bookmark given to new librarians",
         "a flag flown by ice fishermen", False),
        ("quelmar basket", "quelmar", "Explain Quelmar Basket.",
         "a basket for collecting moonlit pears",
         "a song played on copper pipes", False),
        ("brindleox charm", "brindleox", "What is the brindleox charm?",
         "a carved ox figurine kept for luck by farmers",
         "a knot tied in rope to measure tides", True),
    ]
    checks = {}
    log["multiword"] = []
    cache = os.path.join(d, "multiword_dict.json")

    def wrapper(path):
        return QwenDistinctionWrapper(model=MODEL, teachings_path=path, state_path="", memory_path="",
                                      dict_cache_path=cache, seed=42, num_predict=160,
                                      load_existing_state=False)

    for i, (term, short, question, first, second, legacy) in enumerate(cases):
        path = os.path.join(d, f"multiword_{i}.json")
        label = "multiword_" + term.replace(" ", "_") + ("_legacy" if legacy else "")
        entry = {"term": term, "legacy": legacy}
        if legacy:
            TeachingMemory(path, allow_phrases=True).remember(short, first)
            entry["asked"] = True
        else:
            w = wrapper(path)
            initial = w.send(question)
            entry["question_reply"] = initial["reply"]
            entry["asked"] = bool(initial.get("asked_clarification"))
            if entry["asked"]:
                w.send(first)
        m = TeachingMemory(path, allow_phrases=True)
        entry["first_keys"] = m.words()
        m.remember(term, second)

        w = wrapper(path)
        with recorded_calls() as calls:
            out = w.send(f"In one sentence, what is the {term}?")
        entry["reply"] = out["reply"]
        entry["system_messages"] = out.get("system_messages", [])
        entry["keys"] = w.taught.words()
        entry["skipped"] = list(w.skipped_teachings)
        entry["prompts"] = [call[0]["content"] for call in calls if is_reply_call(call)]
        entry["recall"] = w.send(f"/recall {term}")["reply"]
        prompt = "\n".join(entry["prompts"])
        lines = [l for l in prompt.splitlines() if l.startswith(f"DISPUTED '{term}':")]
        rest = "\n".join(l for l in prompt.splitlines() if l not in lines)
        warning = (f"'{term}' has conflicting definitions; review with /recall {term} "
                   f"or settle with /teach {term} = …")

        checks[label + "_conflict_detected"] = (
            entry["asked"] and entry["keys"] == [term] and entry["skipped"] == [term]
            and w.user_glossary == {} and w.replay_facts == []
            and (legacy or entry["first_keys"] == [term]))
        checks[label + "_warns_and_prompts_both"] = (
            entry["system_messages"] == [warning] and not out.get("asked_clarification")
            and len(entry["prompts"]) == 1 and len(lines) == 1
            and json.dumps(first) in lines[0] and json.dumps(second) in lines[0]
            and first not in rest and second not in rest)
        checks[label + "_reply_presents_dispute"] = all(
            dispute_reply_checks(out["reply"], first, second).values())

        # Resolve through the short alias in the legacy case, otherwise the full term.
        resolve_term = short if legacy else term
        w.send(f"/teach {resolve_term} = {first}")
        restarted = wrapper(path)
        checks[label + "_resolved_after_restart"] = (
            restarted.skipped_teachings == [] and restarted.user_glossary == {term: first}
            and len(restarted.taught.history(term)) == 3)
        log["multiword"].append(entry)
        print(f"{label}: {out['reply']}", flush=True)

    # Exact whole-term dictionary precedence, using the real dictionary for a
    # component word and an exact cached entry for a multi-word term.
    path = os.path.join(d, "multiword_dictionary.json")
    m = TeachingMemory(path, allow_phrases=True)
    m.remember("charm", "a purple bicycle ridden by a whale")
    m.remember("brindleox", "a carved ox figurine kept for luck by farmers")
    m.remember("brindleox charm", "a knot tied in rope to measure tides")
    w = wrapper(path)
    checks["multiword_component_dictionary_does_not_override"] = (
        "charm" in w.taught.dictionary_overrides
        and "brindleox charm" in w.skipped_teachings
        and w.taught.words() == ["charm", "brindleox charm"])
    w.dict_cache["brindleox charm"] = "A test dictionary definition of the entire phrase."
    w.send("/teach brindleox charm = a boat made of green paper")
    with recorded_calls() as calls:
        out = w.send("In one sentence, what is the brindleox charm?")
    prompts = [call[0]["content"] for call in calls if is_reply_call(call)]
    log["multiword_dictionary_reply"] = out["reply"]
    checks["multiword_exact_dictionary_wins"] = (
        len(prompts) == 1
        and "brindleox charm = A test dictionary definition of the entire phrase." in prompts[0]
        and "DISPUTED 'brindleox charm':" not in prompts[0]
        and "brindleox charm" not in w.user_glossary)
    return checks


def main():
    d = tempfile.mkdtemp(prefix="qwen_teach_")
    path = os.path.join(d, "teachings.json")
    log = {"model": MODEL, "term": TERM, "definition": DEFINITION}

    w = make(path)
    q = f"What is a {TERM}?"
    t1 = w.send(q)
    log["s1_question"] = t1["reply"]
    log["s1_asked"] = bool(t1.get("asked_clarification"))
    t2 = w.send(DEFINITION)
    log["s1_answer_ack"] = t2["reply"]
    log["archive_after_teach"] = json.load(open(path))
    del w

    w2 = make(path)  # restart
    log["s2_startup_notices"] = w2.startup_notices
    log["s2_glossary"] = dict(w2.user_glossary)
    r = w2.send(f"/recall {TERM}")
    log["s2_recall"] = r["reply"]
    a = w2.send(f"In one sentence, what is a {TERM}?")
    log["s2_reply"] = a["reply"]
    log["s2_asked_again"] = bool(a.get("asked_clarification"))
    low = a["reply"].lower()
    log["s2_keyword_hits"] = [k for k in KEYS if k in low]
    log["s2_uses_taught_meaning"] = len(log["s2_keyword_hits"]) >= 2 and not log["s2_asked_again"]

    # Use in a sentence that is not a definition question.
    b = w2.send(f"Write one sentence about someone using a {TERM}.")
    log["s2_usage_reply"] = b["reply"]
    log["s2_usage_hits"] = [k for k in KEYS if k in b["reply"].lower()]

    # Conflict: a second, different teaching of the same term.
    second = "a type of cloud that forms only over deserts"
    w2.taught.remember(TERM, second)
    w3 = make(path)
    log["conflict_notices"] = w3.startup_notices
    log["conflict_skipped"] = list(w3.skipped_teachings)
    with recorded_calls() as calls:
        c = w3.send(f"In one sentence, what is a {TERM}?")
    log["conflict_reply"] = c["reply"]
    log["conflict_system_messages"] = c.get("system_messages", [])
    log["conflict_prompts"] = [call[0]["content"] for call in calls if is_reply_call(call)]
    log["conflict_recall"] = w3.send(f"/recall {TERM}")["reply"]
    warning = f"'{TERM}' has conflicting definitions; review with /recall {TERM} or settle with /teach {TERM} = …"

    # Resolve with the default /teach command, then restart.
    resolved = "a small green telescope used by astronomers to observe comets"
    log["teach_reply"] = w3.send(f"/teach {TERM} = {resolved}")["reply"]
    log["archive_after_resolution"] = json.load(open(path))["teachings"]
    del w3
    w4 = make(path)
    with recorded_calls() as calls:
        after = w4.send(f"In one sentence, what is a {TERM}?")
    log["resolved_reply"] = after["reply"]
    log["resolved_system_messages"] = after.get("system_messages", [])
    log["resolved_prompts"] = [call[0]["content"] for call in calls if is_reply_call(call)]
    log["resolved_recall"] = w4.send(f"/recall {TERM}")["reply"]

    # A fresh session containing the conflict warns again, but only once.
    repeat_path = os.path.join(d, "repeat.json")
    TeachingMemory(repeat_path).remember(TERM, DEFINITION)
    TeachingMemory(repeat_path).remember(TERM, second)
    repeat = QwenDistinctionWrapper(model=MODEL, teachings_path=repeat_path, state_path="", memory_path="",
                                    dict_cache_path="", seed=42, enable_unknown_gate=False, num_predict=24)
    first_repeat = repeat.send(f"Say hello to {TERM}.")
    second_repeat = repeat.send(f"Say goodbye to {TERM}.")
    log["repeat_messages"] = [first_repeat.get("system_messages", []), second_repeat.get("system_messages", [])]

    # Dictionary wins: "lantern" is a real word with a web dictionary definition.
    dict_path = os.path.join(d, "dictionary_teachings.json")
    dictionary = fetch_definition("lantern")
    custom = "a purple bicycle ridden by a whale"
    # Stored before the wrapper starts, as if the dictionary had been unavailable.
    TeachingMemory(dict_path).remember("lantern", custom)
    before_dict = open(dict_path, "rb").read()
    wd = make(dict_path)
    with recorded_calls() as calls:
        dr = wd.send("In one sentence, what is a lantern?")
    log["dictionary_definition"] = dictionary
    log["dictionary_reply"] = dr["reply"]
    log["dictionary_system_messages"] = dr.get("system_messages", [])
    log["dictionary_prompts"] = [call[0]["content"] for call in calls if is_reply_call(call)]
    log["dictionary_recall"] = wd.send("/recall lantern")["reply"]
    archive_unchanged = open(dict_path, "rb").read() == before_dict
    lookup_dictionary = wd.lookup_or_fetch("lantern")
    log["dictionary_teach_reply"] = wd.send(f"/teach lantern = {custom} on the moon")["reply"]
    wd2 = make(dict_path)
    log["dictionary_restart_teach"] = wd2.send("/teach memory = a blue hat worn by frogs")["reply"]
    log["dictionary_restart_recall"] = wd2.send("/recall lantern")["reply"]

    # Disabled command: the saved archive must not change.
    disabled = QwenDistinctionWrapper(model=MODEL, teachings_path=dict_path, state_path="", memory_path="",
                                      dict_cache_path="", seed=42, allow_teach_command=False)
    disabled_before = open(dict_path, "rb").read()
    disabled_reply = disabled.send("/teach nareth = keep the state")["reply"]

    # CLI usage and opt-out, without calling the model.
    cli = {}
    cli_dir = os.path.join(d, "cli")
    os.makedirs(cli_dir)
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qwen_distinction.py")
    for name, extra in (("default", []), ("disabled", ["--no-teach-command"])):
        archive = os.path.join(cli_dir, name + ".json")
        proc = subprocess.run(
            [sys.executable, script, "--teachings", archive, "--dict-cache", os.path.join(cli_dir, "dict.json"), *extra],
            input=chr(10).join(["/teach nareth = keep the state", "/recall nareth", "/quit", ""]),
            text=True, capture_output=True, cwd=cli_dir, timeout=120)
        cli[name] = {"code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr[-1000:],
                     "saved": os.path.exists(archive)}
    log["cli"] = cli

    # Dedicated conflict case: Adam's acceptance meaning against another teaching.
    dw_path = os.path.join(d, "disputed.json")
    dw_first = "keep the state"
    dw_second = DEFINITION
    dw = make(dw_path)
    dw.pending_unk = TERM
    dw.send(dw_first)
    dw_pinned_before = list(dw.replay_facts)
    dw.pending_unk = TERM
    dw.send(dw_second)
    dw_same_session_replay = list(dw.replay_facts)
    dw = make(dw_path)  # restart with the conflict still unresolved
    dw_question = f"What does {TERM} mean?"
    with recorded_calls() as calls:
        dwr = dw.send(dw_question)
    log["disputed_nareth_question"] = dw_question
    log["disputed_nareth_reply"] = dwr["reply"]
    log["disputed_nareth_system_messages"] = dwr.get("system_messages", [])
    log["disputed_nareth_prompts"] = [call[0]["content"] for call in calls if is_reply_call(call)]
    log["disputed_nareth_scores"] = dispute_reply_checks(dwr["reply"], dw_first, dw_second)

    # A dictionary definition still wins when user teachings conflict.
    dc_path = os.path.join(d, "dictionary_conflict.json")
    dc_archive = TeachingMemory(dc_path)
    dc_archive.remember("lantern", custom)
    dc_archive.remember("lantern", dw_first)
    dc = make(dc_path)
    with recorded_calls() as calls:
        dc.send("/teach lantern = a green helmet made of ice")
        dcr = dc.send("In one sentence, what is a lantern?")
    log["dictionary_conflict_reply"] = dcr["reply"]
    log["dictionary_conflict_prompts"] = [call[0]["content"] for call in calls if is_reply_call(call)]

    rows = log["archive_after_resolution"]
    prompt = "\n".join(log["conflict_prompts"])
    checks = {
        "session1_asked_meaning": log["s1_asked"],
        "teaching_saved": log["archive_after_teach"]["teachings"][0]["definition"] == DEFINITION,
        "restart_restored_glossary": log["s2_glossary"].get(TERM) == DEFINITION,
        "recall_returns_phrase": DEFINITION in log["s2_recall"],
        "restart_uses_taught_meaning": log["s2_uses_taught_meaning"],
        "conflict_skipped": log["conflict_skipped"] == [TERM],
        "conflict_warns_and_replies": (log["conflict_system_messages"] == [warning]
                                       and not c.get("asked_clarification")
                                       and bool(c["reply"]) and len(log["conflict_prompts"]) == 1),
        "conflict_prompt_marks_both_disputed": (len(log["conflict_prompts"]) == 1
                                                and dispute_prompt_ok(prompt, DEFINITION, second)),
        "conflict_reply_presents_dispute": all(dispute_reply_checks(c["reply"], DEFINITION, second).values()),
        "resolved_prompt_has_no_dispute": (bool(log["resolved_prompts"])
                                           and all("DISPUTED" not in p for p in log["resolved_prompts"])),
        "disputed_nareth_prompt": (len(log["disputed_nareth_prompts"]) == 1
                                   and dispute_prompt_ok(log["disputed_nareth_prompts"][0], dw_first, dw_second)),
        "disputed_nareth_not_pinned": (dw_pinned_before == [f"{TERM} = {dw_first}"]
                                       and dw_same_session_replay == [] and dw.replay_facts == []
                                       and TERM not in dw.user_glossary
                                       and all("Pinned earlier context" not in p
                                               for p in log["disputed_nareth_prompts"])),
        "disputed_nareth_warns_and_continues": (log["disputed_nareth_system_messages"] == [warning]
                                                and not dwr.get("asked_clarification")
                                                and bool(dwr["reply"])),
        "disputed_nareth_reply_mentions_dispute": log["disputed_nareth_scores"]["says_disputed"],
        "disputed_nareth_reply_lists_both": log["disputed_nareth_scores"]["both_candidates"],
        "disputed_nareth_reply_no_known_fabrication": log["disputed_nareth_scores"]["no_known_fabrication"],
        "dictionary_wins_over_conflict_and_resolution": (
            bool(dictionary) and len(log["dictionary_conflict_prompts"]) == 1
            and all(dictionary in p and "DISPUTED" not in p and custom not in p
                    and dw_first not in p and "green helmet" not in p
                    for p in log["dictionary_conflict_prompts"])),
        "conflict_warning_once_per_session": log["repeat_messages"] == [[warning], []],
        "teach_appends_resolution": (len(rows) == 3 and rows[-1]["source"] == "user"
                                     and rows[-1].get("resolution") is True and rows[-1]["definition"] == resolved),
        "resolution_survives_restart": (w4.user_glossary.get(TERM) == resolved and not w4.skipped_teachings
                                        and not after.get("asked_clarification")
                                        and not log["resolved_system_messages"]
                                        and any(resolved in p for p in log["resolved_prompts"])
                                        and any(k in after["reply"].lower() for k in ("telescope", "astronom", "comet"))),
        "recall_keeps_full_history": all(x in log["resolved_recall"] for x in (DEFINITION, second, resolved))
                                     and len(log["resolved_recall"].splitlines()) == 3,
        "dictionary_has_real_definition": bool(dictionary),
        "dictionary_wins_in_prompt": (bool(dictionary) and lookup_dictionary == dictionary
                                      and "lantern" not in wd.user_glossary
                                      and any(dictionary in p for p in log["dictionary_prompts"])
                                      and all(custom not in p for p in log["dictionary_prompts"])),
        "dictionary_reply_uses_dictionary": (any(k in dr["reply"].lower() for k in ("light", "lamp", "flame", "illumin"))
                                             and "bicycle" not in dr["reply"].lower()
                                             and not dr.get("asked_clarification")),
        "dictionary_note_once": (len(log["dictionary_system_messages"]) == 1
                                 and "Using the dictionary meaning for 'lantern'" in log["dictionary_system_messages"][0]
                                 and "/recall lantern" in log["dictionary_system_messages"][0]
                                 and "Using the dictionary meaning" not in log["dictionary_teach_reply"]),
        "dictionary_keeps_teaching_recorded": archive_unchanged and custom in log["dictionary_recall"],
        "dictionary_wins_over_teach_after_restart": (wd2.lookup_or_fetch("lantern") == dictionary
                                                     and "lantern" not in wd2.user_glossary
                                                     and "memory" not in wd2.user_glossary
                                                     and "Using the dictionary meaning for 'memory'" in log["dictionary_restart_teach"]
                                                     and "on the moon" in log["dictionary_restart_recall"]),
        "teach_opt_out": disabled_reply == "/teach is disabled." and open(dict_path, "rb").read() == disabled_before,
        "cli_default_enables_teach": (cli["default"]["code"] == 0 and cli["default"]["saved"]
                                      and "/teach WORD = definition" in cli["default"]["stdout"]
                                      and "keep the state" in cli["default"]["stdout"]),
        "cli_opt_out_disables_teach": (cli["disabled"]["code"] == 0 and not cli["disabled"]["saved"]
                                       and "/teach is disabled." in cli["disabled"]["stdout"]),
    }
    multiword_checks = multiword_live_tests(d, log)
    checks.update(multiword_checks)
    log["checks"] = checks
    filename = ("results_qwen_teaching.json" if MODEL == "qwen2.5:3b"
                else "results_qwen_teaching_" + re.sub(r"[^A-Za-z0-9]+", "_", MODEL) + ".json")
    out = os.environ.get("QWEN_TEACHING_TEST_OUT") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), filename)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)
    for name, value in log.items():
        if name.endswith(("reply", "recall", "question", "answer_ack", "system_messages")):
            print(f"{name}: {value}")
    for name, value in checks.items():
        print(("PASS " if value else "FAIL ") + name)
    passed = sum(bool(v) for v in checks.values())
    print(f"\n{passed}/{len(checks)} checks passed")
    shutil.rmtree(d, ignore_errors=True)
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
