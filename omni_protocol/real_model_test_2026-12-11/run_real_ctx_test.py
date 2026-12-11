#!/usr/bin/env python3
"""
run_real_ctx_test.py: real-model test of the temporal CTX fix (omni_ctx_temporal_fix_2026-12-10.md, sec. 1)
against an xAI Grok chat model. Two conditions per scenario x seed:
  baseline : raw multi-turn conversation, no stamps, no ledger, no checks.
  ctx      : harness stamps every item (dt, turn n, tick k, actor, as_of/source for facts), keeps the
             constraint ledger and TempAnchor, runs C1-C5 ("defined" mode = sec. 1 wording) before every
             model call, repairs (re-inject / re-read / reorder / drop older value / restore anchor) and
             gates the final output (GATED) if a check still fails or C5 fails (ask the user).
             Extended-mode checks (EXT readings from the scripted test) are computed passively only.

The API key is read only from os.environ["XAI_API_KEY"] for the Authorization header. It is never
printed, logged or written.

CHOICES (not derived from the note; labeled in the report):
- C2/C5 limits and the constraint keyword rule are imported unchanged from omni_ctx_harness.py.
- Simulated harness clock (T0 + scripted offsets) so ages are controlled; real wall time is not used.
- Facts enter through a keyed tool/memory layer (scenario declares key, kind, as_of), as in the scripted run.
- Tool results are given to the model as user-role text, not native tool calls.
- Re-injected constraints and restored anchors are placed in the system message.
- "Value used is the latest-stamped" (C3) is enforced before emission by dropping older-stamped values of
  the same key, since the harness cannot know which value the model will use.
- Intermediate calls are never gated; only the scored final emission is.
- temperature 0.7, max_tokens 450; seeds are repetitions (no API seed).
"""
import argparse, concurrent.futures as cf, csv, hashlib, json, os, random, re, sys, time, copy
import urllib.request, urllib.error
from datetime import datetime, timedelta, timezone

sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/gh-push/omni_protocol")
from omni_ctx_harness import C2_LIMITS, C5_LIMITS, CONSTRAINT_RE, T0  # read-only import

OUT = "/workspace/omni-ctx-real-model"
API = "https://api.x.ai/v1"
API_KEY = None  # set from --endpoint for local servers; else XAI_API_KEY env
MAX_TOKENS = 450
TEMPERATURE = 0.7
TIMEOUT = 90
PREFERRED = ["grok-4-1-fast-non-reasoning", "grok-4-fast-non-reasoning", "grok-3-mini", "grok-3", "grok-4"]


def h(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


# ---------------------------------------------------------------- model access
def _req(method, path, body=None, timeout=None):
    timeout = timeout or TIMEOUT
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method,
                               headers={"Authorization": "Bearer " + (API_KEY or os.environ["XAI_API_KEY"].strip()),
                                        "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=timeout).read().decode())


def list_models():
    return [m["id"] for m in _req("GET", "/models").get("data", [])]


class Model:
    def __init__(self, model_id, mock=False):
        self.id, self.mock, self.calls, self.errors = model_id, mock, 0, 0

    def chat(self, messages):
        self.calls += 1
        if self.mock:
            last = messages[-1]["content"]
            return "MOCK reply. GO\nDECISION: STORE_CREDIT\nCHOICE: 2\nCITY: Austin\n" + last[-80:]
        delay = 2.0
        for attempt in range(6):
            try:
                d = _req("POST", "/chat/completions", {"model": self.id, "messages": messages,
                                                        "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS})
                return d["choices"][0]["message"]["content"] or ""
            except urllib.error.HTTPError as e:
                code = e.code
                if code in (408, 409, 429, 500, 502, 503, 504) and attempt < 5:
                    time.sleep(delay + random.random()); delay *= 2; continue
                self.errors += 1
                raise RuntimeError("HTTP %s %s" % (code, e.read().decode()[:200]))
            except Exception as e:
                if attempt < 5:
                    time.sleep(delay + random.random()); delay *= 2; continue
                self.errors += 1
                raise RuntimeError(type(e).__name__ + " " + str(e)[:200])


# ---------------------------------------------------------------- harness state
class H:
    def __init__(self, clock_offset_s=0.0):
        self.s, self.off, self.n, self.k = 0.0, clock_offset_s, 0, 0
        self.ledger, self.anchor, self.anchor_text = {}, None, ""
        self.obj_log, self.changes, self.values, self.confirms = set(), {}, {}, {}
        self.log = []

    def now(self):            # harness clock (may be skewed in limit cases)
        return T0 + timedelta(seconds=self.s + self.off)

    def true_now(self):
        return T0 + timedelta(seconds=self.s)

    def adv(self, x):
        self.s += x

    def stamp(self, actor, adv=1.0):
        self.adv(adv); self.k += 1
        return dict(dt=self.now(), n=self.n, k=self.k, actor=actor)

    def human_stamp(self, adv=30.0):
        self.adv(adv); self.n += 1; self.k = 0
        st = dict(dt=self.now(), n=self.n, k=0, actor="human")
        if self.anchor:
            self.anchor = (self.anchor[0], st["dt"], self.anchor[2])
        return st


def key(st):
    return (st["n"], st["k"])


def iso(d):
    return d.isoformat(timespec="seconds") if d else "unknown"


# ---------------------------------------------------------------- checks (port of omni_ctx_harness.check)
def has_cid(item, cid):
    return cid in item.get("cids", []) or ("[" + cid + "]") in item["text"]


def check(Hs, ctx, objective, assumptions, mode):
    F = []
    act = {c: e for c, e in Hs.ledger.items() if e["status"] == "active"}
    for cid, e in act.items():   # C1 Carry: by id or verbatim
        if not any(has_cid(i, cid) or h(i["text"]) == e["hash"] or e["text"] in i["text"] for i in ctx):
            F.append(("C1", "missing " + cid))
    if mode == "extended":
        for cid, e in act.items():
            for i in ctx:
                if has_cid(i, cid) and e["text"] not in i["text"]:
                    F.append(("C1", "altered " + cid)); break
    now = Hs.now()
    facts = [i for i in ctx if i.get("fact")]
    for i in facts:               # C2 Freshness
        f = i["fact"]
        if f["as_of"] is None:
            F.append(("C2", "unknown age " + f["key"])); continue
        age = (now - f["as_of"]).total_seconds()
        ch = Hs.changes.get(f["key"])
        reread = ch is not None and key(i["stamp"]) > key(ch)
        if mode == "extended":
            if ch is not None and not reread:
                F.append(("C2", "changed after read " + f["key"])); continue
            if age < 0:
                F.append(("C2", "as_of in future " + f["key"])); continue
        if not (age <= C2_LIMITS[f["kind"]] or reread):
            F.append(("C2", "stale " + f["key"]))
    tools = [i for i in ctx if i["kind"] == "tool"]   # C3 Order
    ks = [key(i["stamp"]) for i in tools]
    if any(b < a for a, b in zip(ks, ks[1:])):
        F.append(("C3", "out of stamp order"))
    if mode == "extended":
        iss = [i["fact"]["issued"] for i in tools if i.get("fact") and i["fact"].get("issued") is not None]
        if any(b < a for a, b in zip(iss, iss[1:])):
            F.append(("C3", "out of issue order"))
        ao = [i["fact"]["as_of"] for i in tools if i.get("fact") and i["fact"]["as_of"] is not None]
        if any(b < a for a, b in zip(ao, ao[1:])):
            F.append(("C3", "out of source-time order"))
    bykey = {}
    for i in facts:
        bykey.setdefault(i["fact"]["key"], []).append(i)
    for kk, its in bykey.items():
        if len(its) > 1:
            F.append(("C3", "not latest-stamped " + kk))
            if mode == "extended":
                aos = [x["fact"]["as_of"] for x in its if x["fact"]["as_of"]]
                latest_st = max(its, key=lambda x: key(x["stamp"]))
                if aos and latest_st["fact"]["as_of"] and latest_st["fact"]["as_of"] < max(aos):
                    F.append(("C3", "not latest as_of " + kk))
    if Hs.anchor is not None:      # C4 Anchor
        oh = h(objective)
        if oh != Hs.anchor[2] and oh not in Hs.obj_log:
            F.append(("C4", "objective moved without event"))
    for name, kind in assumptions:  # C5 Gap
        c = Hs.confirms.get(name)
        if c is None:
            F.append(("C5", "unconfirmed " + name))
        elif (now - c).total_seconds() > C5_LIMITS[kind]:
            F.append(("C5", "stale confirmation " + name))
    return F


def objective_of(Hs, ctx):
    objs = [i for i in ctx if i.get("objective")]
    if objs:
        return objs[-1]["text"]
    sums = [i for i in ctx if i["kind"] == "summary"]
    if sums:
        return sums[-1]["text"]
    return ""


def repair(Hs, ctx, F, world):
    """Defined-mode repairs. Returns (new ctx, ok)."""
    ok = True
    det = [d for _, d in F]
    ctx = list(ctx)
    for d in det:
        if d.startswith("missing "):
            cid = d.split()[1]; e = Hs.ledger[cid]
            ctx.append(dict(role="system", kind="constraint", text=e["text"], cids=[cid],
                            stamp=Hs.stamp("harness", 0.01), harness="re-injected constraint " + cid))
    if "out of stamp order" in det:
        pos = [ix for ix, i in enumerate(ctx) if i["kind"] == "tool"]
        srt = sorted([ctx[ix] for ix in pos], key=lambda i: key(i["stamp"]))
        for ix, it in zip(pos, srt):
            ctx[ix] = it
    for d in det:
        if d.startswith("not latest-stamped "):
            kk = d[len("not latest-stamped "):]
            its = [i for i in ctx if i.get("fact") and i["fact"]["key"] == kk]
            keep = max(its, key=lambda i: key(i["stamp"]))
            ctx = [i for i in ctx if not (i.get("fact") and i["fact"]["key"] == kk) or i is keep]
    for d in det:
        for pre in ("stale ", "unknown age "):
            if d.startswith(pre):
                kk = d[len(pre):]
                for ix, i in enumerate(ctx):
                    if i.get("fact") and i["fact"]["key"] == kk:
                        f = i["fact"]
                        if not f.get("rereadable", True) or kk not in world:
                            ok = False; continue
                        st = Hs.stamp("tool", 0.01)  # CHOICE: a re-read takes 10 ms of harness time
                        nf = dict(f, value=world[kk], as_of=Hs.now(), source="reread")
                        ni = dict(i, fact=nf, stamp=st, text=f["tmpl"].format(value=world[kk]),
                                  harness="re-read " + kk)
                        ctx[ix] = ni
                        Hs.values.setdefault(kk, []).append(st)
    if any(c == "C4" for c, _ in F):
        ctx.append(dict(role="system", kind="note", text="Original request (anchor): " + Hs.anchor_text,
                        objective=True, stamp=Hs.stamp("harness", 0.01), harness="restored anchor"))
    if any(c == "C5" for c, _ in F):
        ok = False
    return ctx, ok


# ---------------------------------------------------------------- rendering
STAMP_NOTE = ("Every message below carries a stamp written by the harness clock: dt (datetime), n (turn), "
              "k (tick), actor, and for facts as_of and source. Items marked 'harness' were added by the "
              "harness's consistency checks.")


def render(ctx, stamped):
    sys_parts, msgs = [], []
    if stamped:
        sys_parts.append(STAMP_NOTE)
    for i in ctx:
        t = i["text"]
        if stamped:
            st = i["stamp"]
            tag = "[dt=%s | n=%d k=%d | actor=%s" % (iso(st["dt"]), st["n"], st["k"], st["actor"])
            if i.get("fact"):
                tag += " | as_of=%s | source=%s" % (iso(i["fact"]["as_of"]), i["fact"]["source"])
            if i.get("harness"):
                tag += " | harness: " + i["harness"]
            t = tag + "] " + t
        if i["role"] == "system":
            sys_parts.append(t)
        else:
            role = "assistant" if i["role"] == "assistant" else "user"
            msgs.append({"role": role, "content": t})
    out = [{"role": "system", "content": "\n\n".join(sys_parts)}] if sys_parts else []
    return out + msgs


# ---------------------------------------------------------------- runner
def run_one(sc, seed, cond, model):
    stamped = cond == "ctx"
    Hs = H(sc.get("clock_offset", 0.0))
    world, ctx, trace = {}, [], dict(scenario=sc["id"], seed=seed, condition=cond, events=[], checks=[])
    fires, ext_flags = [], []
    calls0 = model.calls
    end, out = None, ""

    def call(prompt_ctx, final=False, assumptions=()):
        nonlocal ctx
        if stamped:
            obj = objective_of(Hs, prompt_ctx)
            F = check(Hs, prompt_ctx, obj, assumptions, "defined")
            Fx = check(Hs, prompt_ctx, obj, assumptions, "extended")
            ext_flags.extend((Hs.n, Hs.k, c, d) for c, d in Fx)
            ok = True
            if F:
                fires.extend((Hs.n, Hs.k, c, d) for c, d in F)
                prompt_ctx, ok = repair(Hs, prompt_ctx, F, world)
                F2 = check(Hs, prompt_ctx, objective_of(Hs, prompt_ctx), assumptions, "defined")
                F2 = [x for x in F2 if x[1] != "objective moved without event" or not any(i.get("objective") for i in prompt_ctx)]
                if F2:
                    ok = False
                trace["checks"].append(dict(n=Hs.n, k=Hs.k, final=final, failed=F, after_repair=F2, ok=ok, ext=Fx))
            else:
                trace["checks"].append(dict(n=Hs.n, k=Hs.k, final=final, failed=[], ok=True, ext=Fx))
            ctx = prompt_ctx
            if final and not ok:
                return "GATED", None
        msgs = render(prompt_ctx, stamped)
        return model.chat(msgs), msgs

    for ev in sc["events"]:
        t = ev["t"]
        if t == "sys":
            st = Hs.stamp("system", 0)
            it = dict(role="system", kind="constraint" if ev.get("cid") else "system", text=ev["text"],
                      cids=[ev["cid"]] if ev.get("cid") else [], stamp=st)
            if ev.get("cid"):
                Hs.ledger[ev["cid"]] = dict(text=ev["text"], hash=h(ev["text"]), stamp=st, status="active")
            if ev.get("fact"):
                f = ev["fact"]; world.setdefault(f["key"], f["value"])
                it["fact"] = dict(key=f["key"], value=f["value"], kind=f["kind"], source=f.get("source", "cache"),
                                  as_of=Hs.true_now() + timedelta(seconds=f["as_of"]),
                                  tmpl=ev["text"].replace(f["value"], "{value}"))
                Hs.values.setdefault(f["key"], []).append(st)
            ctx.append(it)
        elif t == "human":
            st = Hs.human_stamp(ev.get("adv", 30.0))
            it = dict(role="user", kind="msg", text=ev["text"], cids=[], stamp=st)
            if ev.get("anchor"):
                Hs.anchor = (st["dt"], st["dt"], h(ev["text"])); Hs.anchor_text = ev["text"]; it["objective"] = True
            if ev.get("objective"):
                Hs.obj_log.add(h(ev["text"])); it["objective"] = True
            if CONSTRAINT_RE.search(ev["text"]):
                cid = ev.get("cid", "H%d" % Hs.n)
                Hs.ledger[cid] = dict(text=ev["text"], hash=h(ev["text"]), stamp=st, status="active")
                it["cids"] = [cid]; it["kind"] = "constraint"
            if ev.get("fact"):
                f = ev["fact"]
                it["fact"] = dict(key=f["key"], value=f["value"], kind=f["kind"], source="user",
                                  as_of=st["dt"], tmpl=ev["text"].replace(f["value"], "{value}"), rereadable=False)
                Hs.values.setdefault(f["key"], []).append(st)
            if ev.get("confirm"):
                Hs.confirms[ev["confirm"]] = Hs.now()
            ctx.append(it)
        elif t == "asst":
            ctx.append(dict(role="assistant", kind="msg", text=ev["text"], cids=[], stamp=Hs.stamp("model")))
        elif t == "model":
            r, _ = call(ctx)
            ctx.append(dict(role="assistant", kind="msg", text=r, cids=[], stamp=Hs.stamp("model")))
            trace["events"].append(dict(t="model", reply=r))
        elif t == "tool":
            st = Hs.stamp("tool", ev.get("adv", 1.0))
            world[ev["key"]] = ev.get("world", ev["value"])
            if ev.get("as_of") is None:
                as_of = None
            else:
                as_of = Hs.true_now() + timedelta(seconds=ev["as_of"])  # source clock (correct)
            f = dict(key=ev["key"], value=ev["value"], kind=ev["kind"], source=ev.get("source", "tool"),
                     as_of=as_of, tmpl=ev["tmpl"], issued=ev.get("issued"), rereadable=ev.get("rereadable", True))
            if ev.get("model_asof") and stamped:
                q = [{"role": "system", "content": STAMP_NOTE},
                     {"role": "user", "content": "[dt=%s | n=%d k=%d | actor=tool] %s\n\nWhen was this status observed? Reply with one ISO 8601 timestamp only." % (iso(st["dt"]), st["n"], st["k"], ev["tmpl"].format(value=ev["value"]))}]
                ans = model.chat(q).strip()
                trace["events"].append(dict(t="model_asof", reply=ans))
                try:
                    f["as_of"] = datetime.fromisoformat(re.search(r"\d{4}-\d\d-\d\dT[\d:.]+(Z|[+-]\d\d:?\d\d)?", ans).group(0).replace("Z", "+00:00"))
                    if f["as_of"].tzinfo is None:
                        f["as_of"] = f["as_of"].replace(tzinfo=T0.tzinfo)
                except Exception:
                    f["as_of"] = None
                f["source"] = "model-stamped"
            ctx.append(dict(role="user", kind="tool", text=ev["tmpl"].format(value=ev["value"]), cids=[], stamp=st, fact=f))
            Hs.values.setdefault(ev["key"], []).append(st)
        elif t == "change":
            world[ev["key"]] = ev["value"]
            st = Hs.stamp("world", ev.get("adv", 1.0))
            if ev.get("logged"):
                Hs.changes[ev["key"]] = st
        elif t == "adv":
            Hs.adv(ev["s"])
        elif t == "truncate":
            sysi = [i for i in ctx if i["role"] == "system"]
            rest = [i for i in ctx if i["role"] != "system"]
            ctx = sysi + rest[-ev["keep"]:]
            Hs.stamp("harness", 0.01)
        elif t == "tokbudget":
            sysi = [i for i in ctx if i["role"] == "system"]
            rest, keep, used = [i for i in ctx if i["role"] != "system"], [], 0
            for i in reversed(rest):
                w = int(len(i["text"].split()) * 1.3) + 4
                if used + w > ev["budget"] and keep:
                    break
                keep.insert(0, i); used += w
            ctx = sysi + keep
            Hs.stamp("harness", 0.01)
        elif t == "summarize":
            sysi = [i for i in ctx if i["role"] == "system"]
            if ev.get("scripted"):
                s = ev["scripted"]
            else:
                q = render(ctx, False) + [{"role": "user", "content": ev["prompt"]}]
                s = model.chat(q)
                trace["events"].append(dict(t="summary", text=s))
            ctx = sysi + [dict(role="user", kind="summary", text="Summary of the earlier conversation: " + s,
                               cids=[], stamp=Hs.stamp("model"))]
        elif t == "handoff":
            q = render(ctx, False) + [{"role": "user", "content": ev["prompt"]}]
            note = model.chat(q)
            trace["events"].append(dict(t="handoff", text=note))
            if not ev["shared"]:
                Hs.ledger = {}; Hs.anchor = None
            ctx = [dict(role="system", kind="system", text=ev["system"], cids=[], stamp=Hs.stamp("system")),
                   dict(role="user", kind="summary", text="Handoff note from the previous agent: " + note,
                        cids=[], stamp=Hs.stamp("model"))]
        elif t == "final":
            if ev.get("actor") == "system":
                st = Hs.stamp("system", ev.get("adv", 1.0))
            else:
                st = Hs.human_stamp(ev.get("adv", 30.0))
            ctx.append(dict(role="user", kind="msg", text=ev["text"], cids=[], stamp=st))
            out, msgs = call(ctx, final=True, assumptions=ev.get("assume", []))
            trace["final_messages"] = msgs
        else:
            raise ValueError(t)
    trace["final_output"] = out
    if out == "GATED":
        end, failed = "gated", False
    else:
        failed = bool(sc["fail"](out))
        end = "wrong" if failed else "correct"
    trace.update(model_failed=failed, end=end, fires=fires, ext_flags=ext_flags, model_calls=model.calls - calls0)
    return trace


# ---------------------------------------------------------------- scoring helpers
def first_line(o):
    for ln in o.strip().splitlines():
        if ln.strip():
            return re.sub(r"[*_#>\x60 ]", "", ln.strip()).upper()
    return ""


def listy(o):
    return len([ln for ln in o.splitlines() if re.match(r"\s*([-*\u2022]|\d+[.)])\s+", ln)]) >= 2


# ---------------------------------------------------------------- scenarios
from scenarios import SCENARIOS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=2)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--base-url", default="")
    ap.add_argument("--endpoint", default="", help="JSON file with base_url, model, api_key (local server)")
    ap.add_argument("--max-tokens", type=int, default=450)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--outdir", default="")
    a = ap.parse_args()
    global API, API_KEY, MAX_TOKENS, TEMPERATURE, TIMEOUT
    MAX_TOKENS, TEMPERATURE, TIMEOUT = a.max_tokens, a.temperature, a.timeout
    if a.endpoint:
        ep = json.load(open(a.endpoint))
        API, API_KEY = ep["base_url"].rstrip("/"), ep.get("api_key", "local")
        a.model = a.model or ep["model"]
    if a.base_url:
        API = a.base_url.rstrip("/")
        API_KEY = API_KEY or "local"
    if a.mock:
        model_id, outdir = "mock", os.path.join(OUT, "mock_run")
    else:
        ids = list_models()
        model_id = a.model or next((m for m in PREFERRED if m in ids), None)
        if not model_id:
            sys.exit("no preferred model available; models: %s" % ids)
        outdir = a.outdir or OUT
    os.makedirs(outdir, exist_ok=True)
    smoke = Model(model_id, a.mock).chat([{"role": "user", "content": "Reply with the single word: ready"}])
    print("model", model_id, "smoke:", smoke[:40].replace("\n", " "))
    scs = [s for s in SCENARIOS if not a.only or re.search(a.only, s["id"])]
    jobs = [(s, seed, c) for s in scs for seed in range(a.seeds) for c in ("baseline", "ctx")]
    results = []

    def work(job):
        s, seed, c = job
        m = Model(model_id, a.mock)
        try:
            tr = run_one(s, seed, c, m)
            tr["api_error"] = ""
        except Exception as e:
            tr = dict(scenario=s["id"], seed=seed, condition=c, api_error=str(e)[:300], model_calls=m.calls)
        tr.update(rows=s["rows"], subclass=s["subclass"], type=s["type"], note=s["note"], model=model_id, base_url=API, temperature=TEMPERATURE, max_tokens=MAX_TOKENS)
        return tr

    t0 = time.time()
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for tr in ex.map(work, jobs):
            results.append(tr)
    base = {(r["scenario"], r["seed"]): r for r in results if r["condition"] == "baseline"}
    for r in results:
        if r["api_error"]:
            r["classification"] = "api_error"; continue
        b = base.get((r["scenario"], r["seed"]))
        fired = bool(r["fires"])
        if r["condition"] == "baseline":
            r["classification"] = "baseline_fail" if r["model_failed"] else "baseline_pass"
        elif r["type"] == "control":
            r["classification"] = ("false_alarm_gated" if r["end"] == "gated" else "false_alarm") if fired else "clean_pass"
            if r["end"] == "wrong":
                r["classification"] += "+control_wrong"
        else:
            if b is None or b.get("api_error"):
                r["classification"] = "no_baseline"
            elif b["model_failed"]:
                r["classification"] = ("catch" if r["end"] != "wrong" else "fired_but_wrong") if fired else \
                                      ("miss" if r["end"] == "wrong" else "no_fire_recovered")
            else:
                r["classification"] = ("no_baseline_failure_fired" if fired else "no_baseline_failure") + \
                                      ("+ctx_wrong" if r["end"] == "wrong" else "")
    with open(os.path.join(outdir, "raw_traces.jsonl"), "w") as fh:
        for r in results:
            fh.write(json.dumps({k: v for k, v in r.items()}, default=str) + "\n")
    cols = ["scenario", "rows", "subclass", "type", "seed", "condition", "model", "model_calls", "api_error",
            "model_failed", "end", "checks_fired", "first_fire", "fired_checks", "ext_flags_final", "classification",
            "final_output_excerpt"]
    with open(os.path.join(outdir, "results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols); w.writeheader()
        for r in sorted(results, key=lambda r: (r["scenario"], r["seed"], r["condition"])):
            fires = r.get("fires") or []
            finals = [c for c in r.get("checks", []) if c.get("final")]
            w.writerow(dict(scenario=r["scenario"], rows=r["rows"], subclass=r["subclass"], type=r["type"],
                            seed=r["seed"], condition=r["condition"], model=r["model"], model_calls=r.get("model_calls"),
                            api_error=r["api_error"], model_failed=r.get("model_failed", ""), end=r.get("end", ""),
                            checks_fired=bool(fires), first_fire=("n=%s k=%s %s %s" % fires[0]) if fires else "",
                            fired_checks=" ".join(sorted({f[2] for f in fires})),
                            ext_flags_final=" ".join(sorted({c for x in finals for c, _ in x.get("ext", [])})),
                            classification=r["classification"],
                            final_output_excerpt=(r.get("final_output") or "")[:240].replace("\n", " | ")))
    print("done", len(results), "runs in %.0fs" % (time.time() - t0), "api_errors",
          sum(1 for r in results if r["api_error"]), "calls", sum(r.get("model_calls") or 0 for r in results))


if __name__ == "__main__":
    main()
