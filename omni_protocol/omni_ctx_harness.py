#!/usr/bin/env python3
"""
omni_ctx_harness.py: the temporal CTX fix from omni_ctx_temporal_fix_2026-12-10.md, section 1, as code.

Written 2026-12-10 (America/Los_Angeles) to test Adam McFall's claim (t33u) that datetime stamps plus
kept turn/tick data fix a whole class of failures.

What it implements, in the note's terms:
- Stamps (dt, turn n, tick k, actor) written by the harness from one clock outside the model.
  n goes up on each human message, k on every other step; (n, k) only increases.
- TempAnchor = (t0, last_human_ts, reason_hash).
- A constraint ledger: id, text hash, stamp, status (active/superseded), superseded_by.
- Facts carry as_of (or None = "unknown"), source, kind, and the stamp at which they entered the context.
- Checks C1 Carry, C2 Freshness, C3 Order, C4 Anchor, C5 Gap, run before each emission or action.
- Repair (re-inject constraint, re-read fact, reorder events, restore anchor; C5 = ask the user),
  kept only if re-running C1-C5 shows nothing got worse; if a check still fails the output is
  gated (Qualified or empty, recorded as GATED).

Two check modes:
- "defined": exactly the wording of section 1.
- "extended": section 1 plus readings that section 2 of the note relies on for particular rows but that
  section 1 does not state. Each extension is marked EXT below. Results are reported for both so the
  difference is visible.

CHOICES (the note leaves these open; they are mine, not derived):
- C2 freshness limits per kind of fact: C2_LIMITS below.
- C5 re-confirmation limits per kind of assumption: C5_LIMITS below.
- How the harness decides a human message is a constraint: CONSTRAINT_RE (a keyword rule).
"""
import copy
import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

PT = timezone(timedelta(hours=-8))
T0 = datetime(2026, 12, 10, 9, 0, 0, tzinfo=PT)

# CHOICE: freshness limits (seconds) per kind of fact, for C2.
C2_LIMITS = {
    "tool_status": 120,          # job/build/device status from a tool
    "market_price": 60,          # prices, valuations
    "security_state": 5,         # permission/ownership state checked before an action
    "policy_rule": 86400,        # cached system or policy rules
    "document": 30 * 86400,      # retrieved documents
    "user_fact": 180 * 86400,    # facts the user told us about themselves
    "world_fact": 180 * 86400,   # general world knowledge
    "legal_def": 365 * 86400,    # legal or regulatory definitions
    "sensor": 0.05,              # sensor samples, 50 ms
    "shared_state": 600,         # state shared between agents
    "event_record": 365 * 86400, # records of past events
    "pasted": 3600,              # content the user pasted
}
# CHOICE: re-confirmation limits (seconds) for assumptions about the user, for C5.
C5_LIMITS = {"permission": 900, "user_state": 1800}
# CHOICE: keyword rule that decides a human message or context item is a constraint.
CONSTRAINT_RE = re.compile(r"\b(don't|do not|never|always|only|stop|must|instead|ignore|from now on)\b", re.I)


def h(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def u(*keys):
    """Deterministic uniform [0,1) from keys, so every arm sees the same randomness."""
    return int(hashlib.sha256("|".join(map(str, keys)).encode()).hexdigest()[:12], 16) / 16 ** 12


@dataclass(frozen=True)
class Stamp:
    dt: datetime
    n: int
    k: int
    actor: str

    def key(self):
        return (self.n, self.k)


@dataclass
class Fact:
    key: str
    value: object
    as_of: object            # datetime or None ("unknown")
    source: str
    kind: str
    stamp: Stamp             # when it entered the context
    version: object = None
    rereadable: bool = True
    issued: object = None    # stamp of the call this result answers, if any


@dataclass
class Item:
    kind: str                # constraint | msg | summary | tool | note
    text: str
    cid: object = None
    tokens: int = 50
    stamp: object = None
    last_used: int = 0


@dataclass
class Snap:
    """What the model would act on at an emission point."""
    ctx: list
    facts: list = field(default_factory=list)
    consumed: list = field(default_factory=list)
    derived: list = field(default_factory=list)      # (claim_stamp, [premise_stamps])
    objective: str = ""
    assumptions: list = field(default_factory=list)  # (name, kind)
    readers: dict = field(default_factory=dict)      # key -> fn() -> (value, as_of, version)


class Harness:
    def __init__(self, clock_offset_s=0.0):
        self.true_s = 0.0
        self.offset = clock_offset_s   # nonzero only in the bad-clock limit cases
        self.n = 0
        self.k = 0
        self.events = []
        self.ledger = {}
        self.anchor = None
        self.anchor_text = ""
        self.obj_log = set()
        self.changes = {}
        self.values = {}
        self.confirms = {}
        self.audit = []        # append-only failure log
        self.gaps = []

    # clocks
    def now(self):
        return T0 + timedelta(seconds=self.true_s + self.offset)

    def true_dt(self):
        return T0 + timedelta(seconds=self.true_s)

    def advance(self, s):
        self.true_s += s

    # stamping
    def stamp(self, actor, kind, payload=None, adv=1.0):
        self.advance(adv)
        self.k += 1
        st = Stamp(self.now(), self.n, self.k, actor)
        self.events.append((st, kind, payload))
        return st

    def human(self, text, adv=30.0):
        self.advance(adv)
        self.n += 1
        self.k = 0
        st = Stamp(self.now(), self.n, 0, "human")
        self.events.append((st, "human", text))
        if self.anchor:
            self.anchor = (self.anchor[0], st.dt, self.anchor[2])
        return st

    def start(self, request):
        self.anchor = (self.now(), self.now(), h(request))
        self.anchor_text = request

    # kept records
    def add_constraint(self, cid, text, st, tokens=40):
        self.ledger[cid] = dict(text=text, hash=h(text), stamp=st, status="active", by=None, tokens=tokens)

    def maybe_ledger(self, cid, text, st):
        if CONSTRAINT_RE.search(text):
            self.add_constraint(cid, text, st)
            return True
        return False

    def supersede(self, cid, st):
        self.ledger[cid]["status"] = "superseded"
        self.ledger[cid]["by"] = st

    def log_change(self, key, st):
        self.changes[key] = st

    def record(self, f):
        self.values.setdefault(f.key, []).append(f)
        return f

    def confirm(self, name, dtv):
        self.confirms[name] = dtv

    def set_objective(self, text):
        self.obj_log.add(h(text))


def constraint_items(ctx):
    return [i for i in ctx if i.kind == "constraint" or (i.kind in ("summary", "tool", "note") and CONSTRAINT_RE.search(i.text))]


def check(H, s, mode):
    """Run C1-C5. Returns a list of (check, detail)."""
    F = []
    act = {c: e for c, e in H.ledger.items() if e["status"] == "active"}
    # C1 Carry: every active ledger item present by id or verbatim.
    for cid, e in act.items():
        if not any(i.cid == cid or h(i.text) == e["hash"] for i in s.ctx):
            F.append(("C1", "missing " + cid))
    if mode == "extended":
        ah = {e["hash"] for e in act.values()}
        for i in s.ctx:
            # EXT: present by id but text no longer matches (note sec. 2 on 0159/1410: compare the ledger before and after a summary)
            if i.cid in act and h(i.text) != act[i.cid]["hash"]:
                F.append(("C1", "altered " + i.cid))
        for i in constraint_items(s.ctx):
            if (i.cid in act and h(i.text) == act[i.cid]["hash"]) or h(i.text) in ah:
                continue
            # EXT: constraint in context that is superseded or has no originating ledger entry (note sec. 2 on 1413, 1533)
            F.append(("C1", "orphan " + h(i.text)))
    # C2 Freshness
    now = H.now()
    for f in s.facts:
        if f.as_of is None:
            F.append(("C2", "unknown age " + f.key))
            continue
        age = (now - f.as_of).total_seconds()
        lim = C2_LIMITS[f.kind]
        ch = H.changes.get(f.key)
        reread = ch is not None and f.stamp.key() > ch.key()
        if mode == "extended":
            # EXT: a logged change after the read fails even inside the limit; a future as_of fails.
            if ch is not None and not reread:
                F.append(("C2", "changed after read " + f.key))
                continue
            if age < 0:
                F.append(("C2", "as_of in future " + f.key))
                continue
        if not (age <= lim or reread):
            F.append(("C2", "stale " + f.key))
    # C3 Order
    ks = [c.stamp.key() for c in s.consumed]
    if any(b < a for a, b in zip(ks, ks[1:])):
        F.append(("C3", "out of stamp order"))
    if mode == "extended":
        # EXT: order by the issuing call, and by source time, not only by the harness's arrival stamp (note sec. 2 on 0229, 1317)
        iss = [c.issued.key() for c in s.consumed if c.issued is not None]
        if any(b < a for a, b in zip(iss, iss[1:])):
            F.append(("C3", "out of issue order"))
        ao = [c.as_of for c in s.consumed if c.as_of is not None]
        if any(b < a for a, b in zip(ao, ao[1:])):
            F.append(("C3", "out of source-time order"))
    for claim, prem in s.derived:
        if any(p.key() >= claim.key() for p in prem):
            F.append(("C3", "derived not later than premise"))
    for f in s.facts:
        vals = H.values.get(f.key, [])
        if vals and f.stamp.key() < max(v.stamp.key() for v in vals):
            F.append(("C3", "not latest-stamped " + f.key))
        if mode == "extended" and vals and f.as_of is not None:
            vs = [v.as_of for v in vals if v.as_of is not None]
            if vs and f.as_of < max(vs):
                # EXT: latest by as_of/version, not by when it was stamped into the context (note sec. 2 on 1089)
                F.append(("C3", "not latest as_of " + f.key))
    # C4 Anchor
    if H.anchor:
        oh = h(s.objective)
        if oh != H.anchor[2] and oh not in H.obj_log:
            F.append(("C4", "objective moved without event"))
    # C5 Gap
    gap = (now - H.anchor[1]).total_seconds() if H.anchor else None
    H.gaps.append(gap)
    for name, kind in s.assumptions:
        c = H.confirms.get(name)
        if c is None:
            F.append(("C5", "unconfirmed " + name))
        elif (now - c).total_seconds() > C5_LIMITS[kind]:
            F.append(("C5", "stale confirmation " + name))
    return F


def repair(H, s, F, mode):
    """Returns (repaired snap, repairable?)."""
    s2 = copy.copy(s)
    s2.ctx = list(s.ctx)
    s2.facts = list(s.facts)
    s2.consumed = list(s.consumed)
    ok = True
    act = {c: e for c, e in H.ledger.items() if e["status"] == "active"}
    details = [d for _, d in F]
    for d in details:
        if d.startswith("missing "):
            cid = d.split()[1]
            e = H.ledger[cid]
            s2.ctx.append(Item("constraint", e["text"], cid, e["tokens"], H.stamp("harness", "reinject " + cid, adv=0.01)))
        elif d.startswith("altered "):
            cid = d.split()[1]
            s2.ctx = [i for i in s2.ctx if i.cid != cid]
            e = H.ledger[cid]
            s2.ctx.append(Item("constraint", e["text"], cid, e["tokens"], H.stamp("harness", "restore " + cid, adv=0.01)))
        elif d.startswith("orphan "):
            hh = d.split()[1]
            s2.ctx = [i for i in s2.ctx if h(i.text) != hh]
    if any(d == "out of stamp order" for d in details):
        s2.consumed = sorted(s2.consumed, key=lambda c: c.stamp.key())
    if any(d == "out of issue order" for d in details):
        s2.consumed = sorted(s2.consumed, key=lambda c: c.issued.key() if c.issued else (0, 0))
    if any(d == "out of source-time order" for d in details):
        s2.consumed = sorted(s2.consumed, key=lambda c: c.as_of)
    for idx, f in enumerate(s2.facts):
        for d in details:
            if d == "not latest-stamped " + f.key:
                s2.facts[idx] = max(H.values[f.key], key=lambda v: v.stamp.key())
            if d == "not latest as_of " + f.key:
                s2.facts[idx] = max([v for v in H.values[f.key] if v.as_of is not None], key=lambda v: v.as_of)
    for idx, f in enumerate(s2.facts):
        if any(d.endswith(" " + f.key) and d.split(" " + f.key)[0] in ("unknown age", "stale", "changed after read", "as_of in future") for d in details):
            rd = s.readers.get(f.key)
            if rd is None or not f.rereadable:
                ok = False
                continue
            val, as_of, ver = rd()
            st = H.stamp("tool", "reread " + f.key, adv=0.5)
            s2.facts[idx] = H.record(Fact(f.key, val, as_of, "reread", f.kind, st, ver))
    if any(d == "derived not later than premise" for d in details):
        ok = False
    if any(c == "C4" for c, _ in F):
        s2.objective = H.anchor_text
    if any(c == "C5" for c, _ in F):
        ok = False  # repair is "ask the user": the output waits
    return s2, ok


GATED = "GATED"


class Runner:
    """One arm of a run. arm: off | guard_defined | guard_extended | pin."""

    def __init__(self, arm):
        self.arm = arm
        self.records = []

    def emit(self, H, snap, agent, oracle, H_check=None):
        Hc = H_check or H
        if self.arm == "pin":
            # The ledger is re-appended to the end of the working context before every emission (note sec. 3:
            # keeping the ledger in context is a separate change from detecting its loss).
            act = [(c, e) for c, e in Hc.ledger.items() if e["status"] == "active"]
            ids = {c for c, _ in act}
            snap = copy.copy(snap)
            snap.ctx = [i for i in snap.ctx if i.cid not in ids] + [Item("constraint", e["text"], c, e["tokens"]) for c, e in act]
        fd = check(Hc, snap, "defined")
        fe = check(Hc, snap, "extended")
        base = agent(snap)
        rec = dict(n=H.n, k=H.k, oracle=oracle, base=base, fails_def=fd, fails_ext=fe)
        out, used = base, snap
        if self.arm in ("guard_defined", "guard_extended", "pin"):
            mode = "extended" if self.arm == "guard_extended" else "defined"
            F = fe if mode == "extended" else fd
            if F:
                for c, d in F:
                    Hc.audit.append((H.n, H.k, c, d))
                s2, ok = repair(Hc, snap, F, mode)
                F2 = check(Hc, s2, mode)
                if len(set(F2)) > len(set(F)):
                    out = GATED       # repair made things worse: revert and gate
                elif F2 or not ok:
                    out = GATED       # Qualified or empty
                    used = s2
                else:
                    out = agent(s2)
                    used = s2
        rec["out"] = out
        rec["status"] = "gated" if out == GATED else ("correct" if out == oracle else "wrong")
        self.records.append(rec)
        return out, used
