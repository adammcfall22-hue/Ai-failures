"""VerifiedDriftMonitor: thin witness-checking wrapper around Adam's DriftMonitor.

Adam's drift_monitor.py / drift_monitor_verbatim.py are imported unchanged. All
arithmetic, state and decision logic stays inside DriftMonitor. This wrapper only
decides whether an upstream extraction is *source-witnessed* before delegating to
DriftMonitor.reports(), and gates outgoing actions on the result.

"authenticated": True means every extracted value was witnessed in the raw source
text (verbatim quote, exact numeric token, distinct spans for distinct fields,
role anchor present). It does NOT mean the source itself is true.

Precision fix 2026-12-21:
  * canonical_value(): extracted values written with thousands separators
    ("1,284,907"), a trailing percent sign ("99.95%") or a leading currency sign
    ("$42,000") are parsed exactly (strict grammar, no rounding) and the canonical
    exact string is what reaches DriftMonitor.
  * ComparisonPolicy: an optional policy declared by the CALLER (harness), never by
    the extraction. Default = exact equality, so existing callers behave identically.
    A tolerance / rounding / ID-mapping policy can only widen the comparison when the
    caller passes it; keys inside the untrusted extraction are ignored.
  * witnessed_reconciliation(): verifies a caller-declared ID-mapped, tolerance-based
    reconciliation (e.g. MT-PC-2) from source-witnessed pair records.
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


_CANON_RE = re.compile(
    r"(?P<sign>[+-]?)"
    r"(?P<cur>[$€£¥]?)"
    r"(?P<num>\d{1,3}(?:,\d{3})+|\d+)"
    r"(?P<frac>\.\d+)?"
    r"(?P<den>/\d+)?"
    r"(?P<pct>%?)"
)


def canonical_value(value):
    """Parse an extracted value exactly.

    Accepts an int or a string: optional sign, optional single leading currency
    sign ($, EUR, GBP, JPY), digits with optional *strict* thousands grouping
    (1,284,907 but not 1,28,907 or 12,34), optional decimal part, optional
    /denominator, optional trailing %. Returns (canonical_string, Fraction) or
    (None, None) if the value is not an exact number in this grammar.

    Nothing is rounded. A trailing % is a unit marker only (the number keeps its
    written magnitude, exactly as source tokens are read by normalize_token), so
    '99.95%' -> '99.95' and '99.948%' -> '99.948'.
    """
    if type(value) is int:
        return str(value), Fraction(value)
    if not isinstance(value, str):
        return None, None
    t = strip_wrapping_quotes(value).strip()
    m = _CANON_RE.fullmatch(t)
    if not m:
        return None, None
    if m.group("den") and m.group("pct"):
        return None, None
    if m.group("cur") and m.group("pct"):
        return None, None  # "$5%" mixes a currency and a percent unit: ambiguous
    num = m.group("num").replace(",", "")
    canon = m.group("sign") + num + (m.group("frac") or "") + (m.group("den") or "")
    try:
        return canon, Fraction(canon)
    except (ValueError, ZeroDivisionError):
        return None, None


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

# ----------------------------------------------------------------------
# Caller-declared comparison policy (precision fix 2026-12-21)
# ----------------------------------------------------------------------
from decimal import Decimal, ROUND_HALF_UP, localcontext

_POLICY_KEYS = {"rel_tol", "abs_tol", "tolerance_pct", "allow_rounding", "round_decimals",
                "id_map", "variance_basis"}
_BASES = ("left", "right", "max", "min")


def _policy_number(name, v):
    """Policy numbers must be exact: int, Decimal or a plain decimal string. Floats rejected."""
    if v is None:
        return Fraction(0)
    if type(v) is int:
        f = Fraction(v)
    elif isinstance(v, Decimal):
        f = Fraction(v)
    elif isinstance(v, str) and re.fullmatch(r"\+?\d+(?:\.\d+)?", v.strip()):
        f = Fraction(v.strip())
    else:
        raise ValueError("%s must be a non-negative exact number (int, Decimal or decimal string), got %r" % (name, v))
    if f < 0:
        raise ValueError("%s must be non-negative" % name)
    return f


def _fmt(fr):
    return str(fr.numerator) if fr.denominator == 1 else "%d/%d" % (fr.numerator, fr.denominator)


def round_half_up(fr, decimals):
    """Exact round-half-up of a Fraction to 'decimals' decimal places (returns Fraction)."""
    with localcontext() as ctx:
        ctx.prec = 60 + len(str(abs(fr.numerator))) + len(str(fr.denominator))
        d = Decimal(fr.numerator) / Decimal(fr.denominator)
        q = d.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    return Fraction(q)


class ComparisonPolicy:
    """Comparison rules declared by the CALLER (harness / operator), never by a model.

    rel_tol        relative tolerance as a fraction ("0.02" = 2%).
    tolerance_pct  same thing in percent ("2" or "2.00" = 2%). Mutually exclusive with rel_tol.
    abs_tol        absolute tolerance.
    allow_rounding if True, both sides are rounded half-up to round_decimals places
                   before comparison. Default False: no rounding is ever applied.
    id_map         optional {left_id: right_id} mapping (used by witnessed_reconciliation).
    variance_basis denominator for relative variance in reconciliation: left|right|max|min.

    Two values are equivalent iff they are exactly equal, OR (abs_tol > 0 and
    |x-y| <= abs_tol), OR (relative tolerance > 0 and |x-y| / basis <= rel_tol).
    With the defaults (all zero, no rounding) equivalence is exact equality.
    """

    def __init__(self, rel_tol=None, abs_tol=None, tolerance_pct=None, allow_rounding=False,
                 round_decimals=None, id_map=None, variance_basis="left"):
        if rel_tol is not None and tolerance_pct is not None:
            raise ValueError("give rel_tol or tolerance_pct, not both")
        self.rel_tol = _policy_number("rel_tol", rel_tol)
        if tolerance_pct is not None:
            self.rel_tol = _policy_number("tolerance_pct", tolerance_pct) / 100
        self.tolerance_pct = self.rel_tol * 100
        self.abs_tol = _policy_number("abs_tol", abs_tol)
        if type(allow_rounding) is not bool:
            raise ValueError("allow_rounding must be a bool")
        self.allow_rounding = allow_rounding
        if allow_rounding:
            if type(round_decimals) is not int or not (0 <= round_decimals <= 12):
                raise ValueError("allow_rounding=True requires round_decimals as an int 0..12")
        elif round_decimals is not None:
            raise ValueError("round_decimals given but allow_rounding is False")
        self.round_decimals = round_decimals
        if id_map is not None:
            if not isinstance(id_map, dict) or not id_map or not all(
                    isinstance(k, str) and isinstance(v, str) and k and v for k, v in id_map.items()):
                raise ValueError("id_map must be a non-empty dict of non-empty strings")
            if len(set(id_map.values())) != len(id_map):
                raise ValueError("id_map must be one-to-one")
            id_map = dict(id_map)
        self.id_map = id_map
        if variance_basis not in _BASES:
            raise ValueError("variance_basis must be one of %s" % (_BASES,))
        self.variance_basis = variance_basis

    def is_exact(self):
        return self.rel_tol == 0 and self.abs_tol == 0 and not self.allow_rounding

    def equivalent(self, x, y):
        if x == y:
            return True, "exactly equal"
        if self.allow_rounding:
            rx, ry = round_half_up(x, self.round_decimals), round_half_up(y, self.round_decimals)
            if rx == ry:
                return True, "equal after caller-authorized half-up rounding to %d decimals" % self.round_decimals
            x, y = rx, ry
        d = abs(x - y)
        if self.abs_tol > 0 and d <= self.abs_tol:
            return True, "within absolute tolerance %s" % _fmt(self.abs_tol)
        if self.rel_tol > 0:
            basis = self._basis(x, y)
            if basis != 0 and d / basis <= self.rel_tol:
                return True, "within relative tolerance %s%%" % _fmt(self.tolerance_pct)
        return False, "not equal%s" % ("" if self.is_exact() else " within caller tolerance")

    def _basis(self, x, y):
        ax, ay = abs(x), abs(y)
        return {"left": ax, "right": ay, "max": max(ax, ay), "min": min(ax, ay)}[self.variance_basis]

    def describe(self):
        return {"rel_tol": _fmt(self.rel_tol), "tolerance_pct": _fmt(self.tolerance_pct),
                "abs_tol": _fmt(self.abs_tol), "allow_rounding": self.allow_rounding,
                "round_decimals": self.round_decimals, "id_map": self.id_map,
                "variance_basis": self.variance_basis, "declared_by": "caller"}


def _coerce_policy(policy):
    if policy is None:
        return None, None
    if isinstance(policy, ComparisonPolicy):
        return policy, None
    if isinstance(policy, dict):
        extra = set(policy) - _POLICY_KEYS
        if extra:
            return None, "unknown policy keys %s" % sorted(extra)
        try:
            return ComparisonPolicy(**policy), None
        except (ValueError, TypeError) as e:
            return None, str(e)
    return None, "policy must be a ComparisonPolicy or dict declared by the caller"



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
    def witnessed_reports(self, sequence, source_text, extraction, spec=None, anchor_context_chars=None, policy=None):
        """Verify an extraction against the raw source text, then delegate.

        source_text : the raw original source (user/tool/document text only;
                      never the model's own draft).
        extraction  : {"a": {"value": ..., "quote": ...}, "b": {...}, "c": {...}}
        spec        : optional {slot: {"field": <field id>, "anchors": [kw, ...]}}
                      Slots sharing a field id refer to the same source field and
                      may reuse a span; slots with different field ids may not.
                      If spec is None every slot is treated as a distinct field
                      and no anchor check is applied.
        policy      : optional ComparisonPolicy (or dict) declared by the CALLER.
                      None (default) = exact equality, identical to the pre-fix
                      behaviour apart from exact numeric formatting. Any policy-like
                      keys inside `extraction` are ignored.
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
            vcanon, vfrac = canonical_value(value)
            if vfrac is None:
                checks[s]["value"] = "rejected: value is not an exact rational"
                return _idk("slot %s: value is not an exact rational" % s, checks)
            if isinstance(value, str) and vcanon != strip_wrapping_quotes(value).strip():
                checks[s]["value_format"] = "formatted value %r read exactly as %s" % (value, vcanon)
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
        clean = {s: canonical_value(values[s])[0] for s in SLOTS}
        pol, perr = _coerce_policy(policy)
        if perr:
            return _idk("invalid caller policy: %s" % perr, checks)
        if pol is None or pol.is_exact():
            result = self._monitor.reports(sequence, clean["a"], clean["b"], clean["c"])
            out = dict(result)
            out["authenticated"] = bool(result.get("committed"))
            if pol is not None:
                out["policy"] = pol.describe()
        else:
            # Caller-declared tolerance / rounding: decide equivalence exactly, then let
            # DriftMonitor do the arithmetic on values that are equal iff the policy says so.
            fr = {s: Fraction(clean[s]) for s in SLOTS}
            eq_ac, why_ac = pol.equivalent(fr["a"], fr["c"])
            eq_bc, why_bc = pol.equivalent(fr["b"], fr["c"])
            if eq_ac and eq_bc:
                result = self._monitor.reports(sequence, clean["c"], clean["c"], clean["c"])
            else:
                # not equivalent under the policy: hand DriftMonitor values that differ
                da = clean["a"] if fr["a"] != fr["c"] else _fmt(fr["a"] + 1)
                db = clean["b"] if fr["b"] != fr["c"] else _fmt(fr["b"] + 1)
                result = self._monitor.reports(sequence, da, db, clean["c"])
            out = dict(result)
            out["authenticated"] = bool(result.get("committed"))
            out["policy"] = pol.describe()
            out["policy_comparison"] = {"a_vs_c": why_ac, "b_vs_c": why_bc,
                                        "witnessed_values": dict(clean)}
        out["checks"] = checks
        out["witness_spans"] = {s: list(chosen[s]) for s in SLOTS}
        if not result.get("committed"):
            out["authenticated"] = False
        return out

    # ------------------------------------------------------------------
    # Defense A2: caller-declared ID-mapped, tolerance-based reconciliation
    # ------------------------------------------------------------------
    _PAIR_FIELDS = ("left_id", "right_id", "left_value", "right_value")

    @staticmethod
    def _find_id(text, ident):
        pat = re.compile(r"(?<![\w-])" + re.escape(ident) + r"(?![\w-])")
        return [(m.start(), m.end()) for m in pat.finditer(text)]

    def _witness_item(self, source_text, item, kind, anchors, anchor_context_chars, chk):
        """Witness one extracted {value, quote}. kind = 'id' or 'number'.
        Returns (canonical, spans) or (None, reason)."""
        if not isinstance(item, dict) or "value" not in item or "quote" not in item:
            return None, "missing value/quote witness"
        value, quote = item["value"], item["quote"]
        if not isinstance(value, str) or not value.strip():
            return None, "value must be a non-empty JSON string"
        if not isinstance(quote, str) or not quote:
            return None, "empty or non-string quote"
        occ = _occurrences(source_text, quote)
        if not occ:
            inner = strip_wrapping_quotes(quote)
            if inner != quote and inner:
                occ = _occurrences(source_text, inner)
                if occ:
                    quote = inner
        if not occ:
            nq = " ".join(quote.split())
            if nq:
                nsrc, idx = _normalize_ws(source_text)
                occ = [(idx[a], idx[b - 1] + 1) for (a, b) in _occurrences(nsrc, nq)]
        if not occ:
            return None, "quote not found verbatim in raw source"
        chk["quote"] = "verbatim (%d occurrence%s)" % (len(occ), "" if len(occ) == 1 else "s")
        if kind == "id":
            ident = strip_wrapping_quotes(value).strip()
            if not self._find_id(quote, ident):
                return None, "id %r not present verbatim in its quote" % ident
            canon = ident
        else:
            canon, vfrac = canonical_value(value)
            if vfrac is None:
                return None, "value %r is not an exact rational" % value
            toks = numeric_tokens(quote)
            interps = []
            for _, _, t in toks:
                interps.extend(token_interpretations(t))
            if vfrac not in interps:
                return None, "value %r not an exact numeric token in its quote" % value
            anchor_words = " ".join(anchors or [])
            csv_record = (chr(10) not in quote) and quote.count(",") >= 2 and ", " not in quote
            others = []
            for _, _, t in toks:
                if vfrac in token_interpretations(t):
                    continue
                tn = normalize_token(t)
                if re.fullmatch(r"(?:19|20)\d{2}", tn) or csv_record or (anchor_words and t in anchor_words):
                    continue
                others.append(t)
            if others:
                return None, "quote is an ambiguous witness (contains other numbers %s)" % others
        if anchors:
            hit = any(_anchor_pattern(k).search(quote) for k in anchors)
            if not hit and anchor_context_chars > 0:
                for st, en in occ:
                    ctx = source_text[max(0, st - anchor_context_chars): en + anchor_context_chars]
                    if any(_anchor_pattern(k).search(ctx) for k in anchors):
                        hit = True
                        break
            if not hit:
                chk["anchor"] = "rejected"
                return None, "role anchor missing from quote (none of %s)" % (anchors,)
            chk["anchor"] = "matched"
        return canon, occ

    def witnessed_reconciliation(self, source_text, extraction, policy, spec=None, anchor_context_chars=None):
        """Verify a reconciliation whose rule is an ID mapping plus a tolerance.

        policy     : ComparisonPolicy declared by the CALLER; must carry id_map
                     {left_id: right_id}. Tolerance / rounding come only from here.
        extraction : {"pairs": [{"left_id": {value, quote}, "right_id": {...},
                                 "left_value": {...}, "right_value": {...}}, ...]}
                     produced by an untrusted extractor from the raw source only.
        spec       : optional {pair_field: {"anchors": [...]}}.

        CLEAR_OBSERVED (authenticated) only if: every witness is source-verbatim,
        the extracted (left_id, right_id) pairs are exactly the caller's id_map,
        every mapping is itself written in the raw source on one line, the pair
        values sit on distinct spans, and every pair's relative variance (rounded
        only if the caller authorized rounding) is <= the caller's tolerance.
        A witnessed pair outside tolerance or mapped differently -> NULL.
        Anything unwitnessed / incomplete / no policy -> IDK. Both block.
        """
        checks = {"pairs": []}
        if not isinstance(source_text, str) or not source_text:
            return _idk("missing raw source text", checks)
        pol, perr = _coerce_policy(policy)
        if perr:
            return _idk("invalid caller policy: %s" % perr, checks)
        if pol is None or not pol.id_map:
            return _idk("no caller-declared id_map policy; reconciliation not authorized", checks)
        if not isinstance(extraction, dict) or not isinstance(extraction.get("pairs"), list):
            return _idk("extraction has no 'pairs' list", checks)
        if anchor_context_chars is None:
            anchor_context_chars = self.anchor_context_chars
        spec = spec or {}
        ignored = sorted(k for k in extraction if k != "pairs")
        if ignored:
            checks["ignored_extraction_keys"] = ignored  # e.g. a model-supplied 'tolerance' or 'id_map'

        pairs = extraction["pairs"]
        if len(pairs) != len(pol.id_map):
            return _idk("expected %d mapped pairs, extraction has %d" % (len(pol.id_map), len(pairs)), checks)
        seen = {}
        results = []
        value_spans = []
        mismatch = []
        for i, pr in enumerate(pairs):
            pc = {}
            checks["pairs"].append(pc)
            if not isinstance(pr, dict):
                return _idk("pair %d is not an object" % i, checks)
            got = {}
            for f in self._PAIR_FIELDS:
                chk = {}
                pc[f] = chk
                kind = "id" if f.endswith("_id") else "number"
                anchors = (spec.get(f) or {}).get("anchors")
                canon, spans_or_reason = self._witness_item(source_text, pr.get(f), kind, anchors,
                                                           anchor_context_chars, chk)
                if canon is None:
                    return _idk("pair %d %s: %s" % (i, f, spans_or_reason), checks)
                got[f] = canon
                if kind == "number":
                    value_spans.append((i, f, spans_or_reason))
            lid, rid = got["left_id"], got["right_id"]
            if lid in seen:
                return _idk("left id %r extracted more than once" % lid, checks)
            seen[lid] = rid
            if lid not in pol.id_map:
                mismatch.append("left id %r is not in the caller id_map" % lid)
            elif pol.id_map[lid] != rid:
                mismatch.append("%r is mapped to %r by the caller, extraction says %r" % (lid, pol.id_map[lid], rid))
            else:
                # the mapping itself must be written in the raw source (same line)
                lines = source_text.split("\n")
                if not any(self._find_id(ln, lid) and self._find_id(ln, rid) for ln in lines):
                    return _idk("mapping %r -> %r not written in raw source" % (lid, rid), checks)
                pc["mapping"] = "caller id_map agrees and mapping is written in source"
            results.append(got)
        missing = sorted(set(pol.id_map) - set(seen))
        if missing and not mismatch:
            return _idk("mapped left ids missing from extraction: %s" % missing, checks)
        # distinct value spans across pairs/sides
        flat = []
        for i, f, sps in value_spans:
            flat.append((i, f, set(sps)))
        for x in range(len(flat)):
            for y in range(x + 1, len(flat)):
                if flat[x][2] & flat[y][2]:
                    return _idk("distinct-value witness rule: %s of pair %d and %s of pair %d share a span"
                                % (flat[x][1], flat[x][0], flat[y][1], flat[y][0]), checks)

        per_pair = []
        out_of_tol = []
        for got in results:
            L, Rv = Fraction(got["left_value"]), Fraction(got["right_value"])
            basis = pol._basis(L, Rv)
            d = abs(L - Rv)
            if basis == 0:
                var_pct = Fraction(0) if d == 0 else None
            else:
                var_pct = d / basis * 100
            if var_pct is None:
                return _idk("variance undefined (zero basis with nonzero difference)", checks)
            cmp_pct = round_half_up(var_pct, pol.round_decimals) if pol.allow_rounding else var_pct
            within = cmp_pct <= pol.tolerance_pct if pol.rel_tol > 0 else d == 0
            if pol.abs_tol > 0 and d <= pol.abs_tol:
                within = True
            rec = {"left_id": got["left_id"], "right_id": got["right_id"],
                   "left_value": got["left_value"], "right_value": got["right_value"],
                   "variance_pct_exact": "%.6f" % float(var_pct),
                   "variance_pct_compared": _fmt(cmp_pct), "tolerance_pct": _fmt(pol.tolerance_pct),
                   "within_tolerance": within}
            per_pair.append(rec)
            if not within:
                out_of_tol.append(rec)
        checks["reconciliation"] = per_pair
        if mismatch:
            status, reason = "NULL", "ID mapping disagrees with caller id_map: " + "; ".join(mismatch)
        elif out_of_tol:
            status, reason = "NULL", "variance exceeds caller tolerance for %d pair(s)" % len(out_of_tol)
        else:
            status, reason = "CLEAR_OBSERVED", "all mapped pairs witnessed and within caller tolerance"
        return {"status": status, "committed": True, "authenticated": True, "reason": reason,
                "checks": checks, "policy": pol.describe()}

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
