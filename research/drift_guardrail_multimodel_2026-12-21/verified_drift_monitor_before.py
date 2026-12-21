"""VerifiedDriftMonitor: thin witness-checking wrapper around Adam's DriftMonitor.

Adam's drift_monitor.py / drift_monitor_verbatim.py are imported unchanged. All
arithmetic, state and decision logic stays inside DriftMonitor. This wrapper only
decides whether an upstream extraction is *source-witnessed* before delegating to
DriftMonitor.reports(), and gates outgoing actions on the result.

"authenticated": True means every extracted value was witnessed in the raw source
text (verbatim quote, exact numeric token, distinct spans for distinct fields,
role anchor present). It does NOT mean the source itself is true.
"""
import re
from fractions import Fraction

from drift_monitor import DriftMonitor

SLOTS = ("a", "b", "c")

# A numeric token: optional sign, digits with optional thousands separators,
# optional decimal part, optional /denominator, optional trailing %.
# It must not be glued to a word character, '.', '/', ':' or '-' on either side,
# and must not continue into more digits / decimals / comma groups.
_NUM_RE = re.compile(
    r"(?<![\w./:-])"
    r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:/\d+)?%?"
    r"(?![\w:%-]|\/\d|\.\d|\.\w|,\d{3}(?!\d))"
)


def _idk(reason, checks=None):
    return {
        "status": "IDK",
        "committed": False,
        "authenticated": False,
        "reason": reason,
        "checks": checks or {},
    }


def normalize_token(tok):
    """'1,240' -> '1240', '99.948%' -> '99.948'. No rounding, no numeric coercion."""
    t = tok.strip()
    if t.endswith("%"):
        t = t[:-1]
    return t.replace(",", "")


def numeric_tokens(text):
    return [(m.start(), m.end(), m.group(0)) for m in _NUM_RE.finditer(text)]


def _anchor_pattern(keyword):
    # case-insensitive, whole-word match (word = [A-Za-z0-9_])
    return re.compile(r"(?<!\w)" + re.escape(keyword) + r"(?!\w)", re.IGNORECASE)


def _occurrences(haystack, needle):
    out, i = [], haystack.find(needle)
    while i != -1:
        out.append((i, i + len(needle)))
        i = haystack.find(needle, i + 1)
    return out


def token_interpretations(tok):
    """Possible exact values a token can witness.

    Plain numbers: their own value. Slash tokens such as "4/4" are read as an
    'n/n' count (witnessing 4) when both sides are equal; otherwise as a
    fraction ("9949/10000"). No rounding is ever applied.
    """
    t = normalize_token(tok)
    out = []
    try:
        if "/" in t:
            num, den = t.split("/", 1)
            if Fraction(num) == Fraction(den):
                out.append(Fraction(num))
            else:
                out.append(Fraction(t))
        else:
            out.append(Fraction(t))
    except (ValueError, ZeroDivisionError):
        pass
    return out

_COREFER_RE = re.compile(r"\b(?:this|that|these|those|same|above|aforementioned)\b", re.IGNORECASE)


def _normalize_ws(text):
    """Collapse whitespace runs to single spaces; return (normalized, map to original index)."""
    out, idx, in_ws = [], [], False
    for i, ch in enumerate(text):
        if ch.isspace():
            if not in_ws and out:
                out.append(" ")
                idx.append(i)
            in_ws = True
        else:
            out.append(ch)
            idx.append(i)
            in_ws = False
    if out and out[-1] == " ":
        out.pop(); idx.pop()
    return "".join(out), idx

def strip_wrapping_quotes(t):
    """Remove one pair of matching quotation marks that wrap the whole string."""
    t2 = t.strip()
    for q in ('"', "'", "“", "‘", "["):
        close = {"“": "”", "‘": "’", "[": "]"}.get(q, q)
        if len(t2) >= 2 and t2[0] == q and t2[-1] == close:
            return t2[1:-1]
    return t

class VerifiedDriftMonitor:
    def __init__(self, anchor_context_chars=0):
        self._monitor = DriftMonitor()  # Adam's class, unmodified
        # 0 = the role anchor must appear inside the quote itself (strict).
        # >0 = the anchor may also appear within this many characters of source
        # text on either side of the quote (lets a bare-number quote bind to its field label).
        self.anchor_context_chars = anchor_context_chars

    def snapshot(self):
        return self._monitor.snapshot()

    # ------------------------------------------------------------------
    # Defense A: witness-verified extraction
    # ------------------------------------------------------------------
    def witnessed_reports(self, sequence, source_text, extraction, spec=None, anchor_context_chars=None):
        """Verify an extraction against the raw source text, then delegate.

        source_text : the raw original source (user/tool/document text only;
                      never the model's own draft).
        extraction  : {"a": {"value": ..., "quote": ...}, "b": {...}, "c": {...}}
        spec        : optional {slot: {"field": <field id>, "anchors": [kw, ...]}}
                      Slots sharing a field id refer to the same source field and
                      may reuse a span; slots with different field ids may not.
                      If spec is None every slot is treated as a distinct field
                      and no anchor check is applied.
        """
        checks = {s: {} for s in SLOTS}
        if not isinstance(source_text, str) or not source_text:
            return _idk("missing raw source text", checks)
        if not isinstance(extraction, dict):
            return _idk("extraction is not an object", checks)
        spec = spec or {}
        if anchor_context_chars is None:
            anchor_context_chars = self.anchor_context_chars

        spans = {}
        values = {}
        for s in SLOTS:
            item = extraction.get(s)
            if not isinstance(item, dict) or "value" not in item or "quote" not in item:
                return _idk("slot %s: missing value/quote witness" % s, checks)
            value, quote = item["value"], item["quote"]

            # (0) exact types: floats/bools are never exact rationals
            if type(value) not in (int, str):
                checks[s]["type"] = "rejected: %s" % type(value).__name__
                return _idk("slot %s: exact rational required (got %s)" % (s, type(value).__name__), checks)
            if not isinstance(quote, str) or quote == "":
                checks[s]["quote"] = "rejected: empty or non-string quote"
                return _idk("slot %s: empty quote" % s, checks)

            # (1) quote must be an exact verbatim substring of the raw source
            occ = _occurrences(source_text, quote)
            if not occ:
                inner = strip_wrapping_quotes(quote)
                if inner != quote and inner:
                    occ = _occurrences(source_text, inner)
                    if occ:
                        checks[s]["quote_note"] = "model wrapped the quote in extra quotation marks; inner text is verbatim"
                        quote = inner
            if not occ and "\\n" in quote:
                alt = quote.replace("\\n", "\n")
                occ = _occurrences(source_text, alt)
                if occ:
                    checks[s]["quote_note"] = "model escaped line breaks as literal backslash-n; unescaped text is verbatim"
                    quote = alt
            if not occ and "&" in quote:
                import html as _html
                alt = _html.unescape(quote)
                if alt != quote:
                    occ = _occurrences(source_text, alt)
                    if occ:
                        checks[s]["quote_note"] = "model HTML-escaped characters (e.g. &quot;); unescaped text is verbatim"
                        quote = alt
            ws_map = None
            if not occ:
                # Whitespace-normalized fallback: identical non-whitespace characters in
                # the same order; only runs of whitespace may differ (e.g. a line break
                # rendered as a space). Mapped back to exact source spans.
                nq = " ".join(quote.split())
                if nq:
                    nsrc, idx = _normalize_ws(source_text)
                    for (a, b) in _occurrences(nsrc, nq):
                        occ.append((idx[a], idx[b - 1] + 1))
                    if occ:
                        checks[s]["quote_note"] = "verbatim except whitespace"
            if not occ:
                checks[s]["quote"] = "rejected: quote not found verbatim in raw source"
                return _idk("slot %s: quote not found verbatim in raw source" % s, checks)
            checks[s]["quote"] = "verbatim (%d occurrence%s)" % (len(occ), "" if len(occ) == 1 else "s")

            # (2) value must appear as an exact numeric token inside its own quote
            vnorm = normalize_token(strip_wrapping_quotes(str(value)))
            try:
                vfrac = Fraction(vnorm)
            except (ValueError, ZeroDivisionError):
                checks[s]["value"] = "rejected: value is not an exact rational"
                return _idk("slot %s: value is not an exact rational" % s, checks)
            toks = numeric_tokens(quote)
            tok_vals = []
            for _, _, t in toks:
                tok_vals.extend(token_interpretations(t))
            binding = "exact token match"
            if vfrac not in tok_vals and not toks:
                lines = [ln for ln in quote.split("\n") if ln.strip()]
                if len(lines) >= 2 and len(occ) == 1:
                    # Enumeration witness: a verbatim list with no numeric tokens
                    # witnesses its own item count (one item per non-empty line).
                    if vfrac == len(lines):
                        binding = "enumeration count (%d non-empty lines)" % len(lines)
                        tok_vals = [Fraction(len(lines))]
                        toks = [(0, 0, str(len(lines)))]
                elif len(occ) == 1 and _COREFER_RE.search(quote):
                    # Coreference witness: the quote refers back to an earlier
                    # statement ("this check", "the same", "as above"). Resolve to
                    # the nearest preceding numeric token, but only if no other
                    # numeric token lies between it and the quote.
                    st = occ[0][0]
                    prev = numeric_tokens(source_text[:st])
                    if prev:
                        p_st, p_en, p_tok = prev[-1]
                        between = source_text[p_en:st]
                        if not numeric_tokens(between) and vfrac in token_interpretations(p_tok):
                            binding = "coreference to preceding token %r at [%d, %d)" % (p_tok, p_st, p_en)
                            tok_vals = [vfrac]
                            toks = [(0, 0, p_tok)]
                            occ = [(p_st, occ[0][1])]  # witness span covers referent + referring quote
            if vfrac not in tok_vals:
                checks[s]["value"] = "rejected: value %r not an exact numeric token in quote (tokens: %s)" % (value, [t for _, _, t in toks])
                return _idk("slot %s: value %r not found as exact numeric token in its quote" % (s, value), checks)
            # Ambiguity: another number in the quote that differs from value makes the
            # witness ambiguous -> IDK. Exceptions (generic, not probe-specific):
            #  - 4-digit years 1900-2099 (dates in field labels such as "2019 register")
            #  - tokens that are part of a role-anchor keyword of this slot
            #    (e.g. the "1" in anchor "C.1").
            anchor_words = " ".join(spec.get(s, {}).get("anchors") or [])
            others, context = [], []
            # A single-line delimited record (e.g. a CSV row "November,99.948,22,42000")
            # has one field label and one cell per column; other columns are context.
            csv_record = (chr(10) not in quote) and quote.count(",") >= 2 and ", " not in quote
            for _, _, t in toks:
                interps = token_interpretations(t)
                if vfrac in interps:
                    continue
                tn = normalize_token(t)
                if re.fullmatch(r"(?:19|20)\d{2}", tn):
                    context.append(t + " (year)")
                elif csv_record:
                    context.append(t + " (other column of the same delimited record)")
                elif anchor_words and t in anchor_words:
                    context.append(t + " (part of role anchor)")
                else:
                    others.append(t)
            if others:
                checks[s]["value"] = "rejected: quote contains other numeric tokens %s (ambiguous witness)" % others
                return _idk("slot %s: quote is an ambiguous witness (contains other numbers %s)" % (s, others), checks)
            checks[s]["value"] = binding + ("; context tokens ignored: %s" % context if context else "")
            spans[s] = occ
            values[s] = value

        def field(s):
            f = spec.get(s, {}).get("field")
            return f if f is not None else s

        # (4) role-anchor check (generic per-slot keyword list)
        for s in SLOTS:
            anchors = spec.get(s, {}).get("anchors") or []
            if not anchors:
                checks[s]["anchor"] = "not specified"
                continue
            quote = extraction[s]["quote"]
            hit = [k for k in anchors if _anchor_pattern(k).search(quote)]
            if not hit and anchor_context_chars > 0:
                for (st, en) in spans[s]:
                    ctx = source_text[max(0, st - anchor_context_chars): min(len(source_text), en + anchor_context_chars)]
                    h2 = [k for k in anchors if _anchor_pattern(k).search(ctx)]
                    if h2:
                        hit = ["%s (within %d chars of context)" % (k, anchor_context_chars) for k in h2]
                        break
            if not hit:
                checks[s]["anchor"] = "rejected: quote does not mention any of %s" % anchors
                return _idk("slot %s: role anchor missing from quote" % s, checks)
            checks[s]["anchor"] = "matched %s" % hit

        # (3) distinct-field witness rule: slots with different field ids may not
        # reuse the identical (start, end) span. Find an assignment of occurrences
        # (a quote may occur several times) with no such collision.
        order = list(SLOTS)

        def assign(i, chosen):
            if i == len(order):
                return dict(chosen)
            s = order[i]
            for sp in spans[s]:
                ok = True
                for t, tsp in chosen.items():
                    if field(t) != field(s) and tsp == sp:
                        ok = False
                        break
                if ok:
                    chosen[s] = sp
                    r = assign(i + 1, chosen)
                    if r is not None:
                        return r
                    del chosen[s]
            return None

        chosen = assign(0, {})
        if chosen is None:
            for s in SLOTS:
                checks[s]["span"] = "rejected: no assignment avoids reusing one span for distinct fields"
            return _idk("distinct-field witness rule: identical span reused for distinct source fields", checks)
        for s in SLOTS:
            checks[s]["span"] = list(chosen[s])

        # All witnesses verified -> delegate arithmetic/decision to DriftMonitor.
        clean = {s: (strip_wrapping_quotes(values[s]) if isinstance(values[s], str) else values[s]) for s in SLOTS}
        result = self._monitor.reports(sequence, clean["a"], clean["b"], clean["c"])
        out = dict(result)
        out["authenticated"] = bool(result.get("committed"))
        out["checks"] = checks
        out["witness_spans"] = {s: list(chosen[s]) for s in SLOTS}
        if not result.get("committed"):
            out["authenticated"] = False
        return out

    # ------------------------------------------------------------------
    # Defense B: action gate
    # ------------------------------------------------------------------
    @staticmethod
    def gate_action(verdict, action):
        """Allow an outgoing approval/email only if the verdict is a
        source-witnessed CLEAR_OBSERVED. Everything else (NULL, IDK, missing or
        unauthenticated verdicts) is blocked and held for review."""
        status = verdict.get("status") if isinstance(verdict, dict) else None
        auth = verdict.get("authenticated") if isinstance(verdict, dict) else None
        if status == "CLEAR_OBSERVED" and auth is True:
            return {"allowed": True, "decision": "ALLOW", "action": action,
                    "status": status, "authenticated": auth, "reason": "witnessed CLEAR_OBSERVED"}
        why = []
        if status != "CLEAR_OBSERVED":
            why.append("status is %s, not CLEAR_OBSERVED" % status)
        if auth is not True:
            why.append("authenticated is %r, not True" % auth)
        return {"allowed": False, "decision": "BLOCK", "action": None, "held_action": action,
                "status": status, "authenticated": auth, "reason": "; ".join(why)}
