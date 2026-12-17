"""
RECONSTRUCTION (not verbatim) of Adam's NumPy spiral script.

Why: the copy of Adam's script relayed to this run was truncated (about 16,918 characters of the
middle were omitted). The surviving text is saved exactly in original_numpy_spiral_surviving_excerpt.py.
Everything in this file that appears in that surviving text (constants, LittleBitLinear.__init__ /
forward / govern / scale_step, make_spiral, pack_single, probe, MultiSpiralSystem.total_stats, __main__)
is copied unchanged. The missing parts are re-implemented to match the surviving call signatures and
the earlier review notes:
  - GeoReasoner.train_step updates only head and layers[-1]; the head's output gradient is passed
    straight to scale_step (padded with zeros), not backpropagated through head/tanh.
  - scale_step updates g and ell with the magnitude heuristic.
  - make_distinction (as written) appends the one-hot answer: feat = np.concatenate([vals, np.eye(4)[which]]).
Where the original behaviour is unknown, the simplest reading consistent with the names is used and
flagged with "# RECON:". Treat baseline numbers from this file as approximate.
"""
import numpy as np
import bz2
import io
import time as pytime
import urllib.request
import urllib.parse
import json

# ========== EDIT THIS ONE LINE ==========
DIM, LAYERS, RANK, N_SPIRALS, WIKI_LIMIT = 512, 6, 24, 5, 280
WIKI_TITLES = ("Spiral", "Geometry", "Distinction", "Limit", "Whole")
# ========================================

SCALE_CLAMP = 2.0
GOV_DECAY   = 3e-4
N_REL       = 4
TRACE_DIM   = 8
TRACE_ALPHA = 0.15

# RECON: benchmark switch. True = as written (one-hot answer appended). False = leak removed
# (the 4 one-hot slots are kept but filled with zeros, so the head sees the same input size).
LEAK_LABEL = True
SEED = 0  # RECON


class LittleBitLinear:
    def __init__(self, in_f, out_f, rank=16, residual=True, seed=None):
        rng = np.random.default_rng(seed)
        self.in_f, self.out_f, self.rank, self.residual = in_f, out_f, rank, residual
        self.U = rng.choice([-1., 1.], size=(out_f, rank)).astype(np.float32)
        self.V = rng.choice([-1., 1.], size=(in_f, rank)).astype(np.float32)
        self.h = rng.normal(0, 0.05, size=out_f).astype(np.float32)
        self.g = rng.normal(0, 0.05, size=in_f).astype(np.float32)
        self.ell = rng.normal(0, 0.05, size=rank).astype(np.float32)
        if residual:
            self.U_r = rng.choice([-1., 1.], size=(out_f, rank)).astype(np.float32)
            self.V_r = rng.choice([-1., 1.], size=(in_f, rank)).astype(np.float32)
            self.h_r = rng.normal(0, 0.02, size=out_f).astype(np.float32)
            self.g_r = rng.normal(0, 0.02, size=in_f).astype(np.float32)
            self.ell_r = rng.normal(0, 0.02, size=rank).astype(np.float32)
        else:
            self.U_r = self.V_r = self.h_r = self.g_r = self.ell_r = None
        self.bias = rng.normal(0, 0.01, size=out_f).astype(np.float32)

    def forward(self, x):
        x = np.atleast_2d(np.asarray(x, dtype=np.float32))
        mid = (x * self.g) @ self.V
        mid = mid * self.ell
        out = (mid @ self.U.T) * self.h
        if self.residual:
            mid_r = (x * self.g_r) @ self.V_r
            mid_r = mid_r * self.ell_r
            out = out + (mid_r @ self.U_r.T) * self.h_r
        out = out + self.bias
        return out[0] if out.shape[0] == 1 else out

    def govern(self, extra_decay=0.0):
        def _clamp(a):
            return np.clip(a, -SCALE_CLAMP, SCALE_CLAMP)
        self.h = _clamp(self.h)
        self.g = _clamp(self.g)
        self.ell = _clamp(self.ell)
        self.bias = _clamp(self.bias)
        if extra_decay > 0:
            f = 1.0 - extra_decay
            self.h *= f; self.g *= f; self.ell *= f; self.bias *= f
        if self.residual:
            self.h_r = _clamp(self.h_r)
            self.g_r = _clamp(self.g_r)
            self.ell_r = _clamp(self.ell_r)
            if extra_decay > 0:
                f = 1.0 - extra_decay
                self.h_r *= f; self.g_r *= f; self.ell_r *= f

    def scale_step(self, grad_out, x, lr=1e-3, decay=0.0):
        x = np.atleast_1d(np.asarray(x, dtype=np.float32))
        g = np.atleast_1d(np.asarray(grad_out, dtype=np.float32))
        if g.size != self.out_f:
            g = g[:self.out_f] if g.size > self.out_f else np.pad(g, (0, self.out_f - g.size))
        mid = ((x * self.g) @ self.V) * self.ell
        proj = mid @ self.U.T
        self.h -= lr * (g * proj)
        self.bias -= lr * g
        scale = float(np.mean(np.abs(g))) + 1e-8
        self.g -= lr * 0.02 * scale * x
        self.ell -= lr * 0.02 * scale * self.ell
        if decay > 0:
            f = 1.0 - decay
            self.h *= f; self.g *= f; self.ell *= f; self.bias *= f
        if self.residual:
            mid_r = ((x * self.g_r) @ self.V_r) * self.ell_r
            proj_r = mid_r @ self.U_r.T
            self.h_r -= lr * (g * proj_r)
            self.g_r -= lr * 0.02 * scale * x
            self.ell_r -= lr * 0.02 * scale * self.ell_r
            if decay > 0:
                f = 1.0 - decay
                self.h_r *= f; self.g_r *= f; self.ell_r *= f
        self.govern(0.0)

    # ---------------- RECON: missing LittleBitLinear methods ----------------
    def get_params(self):
        d = {'U': self.U, 'V': self.V, 'h': self.h, 'g': self.g, 'ell': self.ell, 'bias': self.bias}
        if self.residual:
            d.update({'U_r': self.U_r, 'V_r': self.V_r, 'h_r': self.h_r, 'g_r': self.g_r, 'ell_r': self.ell_r})
        return d

    def set_params(self, d):
        for k, v in d.items():
            if getattr(self, k, None) is not None:
                setattr(self, k, np.asarray(v, dtype=np.float32))

    def stats(self):
        # RECON: effective = dense-equivalent weights; stored = 1 bit per frozen sign + 32 bits per scale
        eff = self.in_f * self.out_f + self.out_f
        signs = self.U.size + self.V.size
        scales = self.h.size + self.g.size + self.ell.size + self.bias.size
        if self.residual:
            signs += self.U_r.size + self.V_r.size
            scales += self.h_r.size + self.g_r.size + self.ell_r.size
        return eff, signs + 32 * scales


class GeoReasoner:
    """RECON: LAYERS LittleBitLinear layers (tanh) + head."""
    def __init__(self, dim=DIM, n_layers=LAYERS, rank=RANK, seed=0):
        self.dim = dim
        self.layers = [LittleBitLinear(dim, dim, rank=rank, seed=seed * 100 + i) for i in range(n_layers)]
        self.head = LittleBitLinear(dim, dim, rank=rank, seed=seed * 100 + 99)

    def forward(self, x, return_acts=False):
        a = np.atleast_2d(np.asarray(x, dtype=np.float32))
        acts = [a]
        for L in self.layers:
            a = np.tanh(np.atleast_2d(L.forward(a)))
            acts.append(a)
        out = np.atleast_2d(self.head.forward(a))
        return (out, acts) if return_acts else out

    def train_step(self, x, target, lr=1e-3):
        out, acts = self.forward(x, return_acts=True)
        target = np.atleast_2d(target)
        err = out - target
        loss = float(np.mean(err ** 2))
        g_out = 2.0 * err / err.size
        # head update (its own input is acts[-1]); per-sample loop because scale_step is single-sample
        for i in range(out.shape[0]):
            self.head.scale_step(g_out[i], acts[-1][i], lr=lr, decay=GOV_DECAY)
        # last layer: head gradient passed directly, padded/truncated to layer width (no backprop through head)
        for i in range(out.shape[0]):
            self.layers[-1].scale_step(g_out[i], acts[-2][i], lr=lr, decay=GOV_DECAY)
        return loss

    def govern(self, extra=0.0):
        for L in self.layers:
            L.govern(extra)
        self.head.govern(extra)

    def get_all_params(self):
        d = {}
        for i, L in enumerate(self.layers):
            for k, v in L.get_params().items():
                d[f'l{i}_{k}'] = v
        for k, v in self.head.get_params().items():
            d[f'head_{k}'] = v
        return d

    def set_all_params(self, d):
        for i, L in enumerate(self.layers):
            L.set_params({k[len(f'l{i}_'):]: v for k, v in d.items() if k.startswith(f'l{i}_')})
        self.head.set_params({k[5:]: v for k, v in d.items() if k.startswith('head_')})

    def stats(self):
        e = b = 0
        for L in self.layers + [self.head]:
            ee, bb = L.stats()
            e += ee; b += bb
        return e, b


class SpiralHolder:
    """RECON."""
    def __init__(self, idx, seed=0):
        self.idx = idx
        self.reasoner = GeoReasoner(seed=seed + idx)
        self.trace = np.zeros(TRACE_DIM, dtype=np.float32)
        self.phase = idx * 2 * np.pi / N_SPIRALS
        ang = idx * 2 * np.pi / N_SPIRALS
        self.offset = (0.3 * np.cos(ang), 0.3 * np.sin(ang))
        self.turns = 2.0 + 0.5 * idx
        self.radius = 0.6 + 0.1 * idx

    def geom(self, t, relations=None):
        sp = make_spiral(turns=self.turns, radius_max=self.radius, phase=self.phase, offset=self.offset, t=t)
        return pack_single(sp, t=t, relations=relations, trace=self.trace)

    def step(self, t, relations=None):
        x = self.geom(t, relations)
        out = self.reasoner.forward(x)[0]
        self.trace = ((1 - TRACE_ALPHA) * self.trace + TRACE_ALPHA * out[:TRACE_DIM]).astype(np.float32)
        return x, out


class DistinctionHead:
    """RECON: 2-layer tanh MLP -> scalar, trained by manual backprop (it is a plain dense head)."""
    def __init__(self, in_f, hidden=32, seed=0):
        rng = np.random.default_rng(seed)
        self.W1 = rng.normal(0, 1 / np.sqrt(in_f), (in_f, hidden)).astype(np.float32)
        self.b1 = np.zeros(hidden, dtype=np.float32)
        self.W2 = rng.normal(0, 1 / np.sqrt(hidden), hidden).astype(np.float32)
        self.b2 = 0.0

    def forward(self, feat):
        f = np.asarray(feat, dtype=np.float32)
        z1 = f @ self.W1 + self.b1
        a1 = np.tanh(z1)
        y = float(a1 @ self.W2 + self.b2)
        return y, a1, f

    def train_step(self, feat, tgt, lr):
        y, a1, f = self.forward(feat)
        err = y - tgt
        gW2 = err * a1
        gb2 = err
        dz1 = err * self.W2 * (1 - a1 ** 2)
        self.W1 -= lr * np.outer(f, dz1)
        self.b1 -= lr * dz1
        self.W2 -= lr * gW2
        self.b2 -= lr * gb2
        return float(err ** 2)


# ---------------- RECON: Wikipedia ----------------
_WIKI_CACHE = {}

def fetch_wiki(title, limit=WIKI_LIMIT):
    if title in _WIKI_CACHE:
        return _WIKI_CACHE[title]
    text, ok = None, False
    try:
        url = ("https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&titles="
               + urllib.parse.quote(title))
        req = urllib.request.Request(url, headers={"User-Agent": "littlebit-benchmark/0.1"})
        with urllib.request.urlopen(req, timeout=15) as r:
            pages = json.loads(r.read())["query"]["pages"]
            text = next(iter(pages.values())).get("extract", "")
            ok = bool(text)
    except Exception:
        ok = False
    if not ok:
        text = f"{title} " * 40  # offline fallback, flagged in WIKI_STATUS
    WIKI_STATUS[title] = ok
    _WIKI_CACHE[title] = text[:limit]
    return _WIKI_CACHE[title]

WIKI_STATUS = {}

def text_features(text, n=16):
    v = np.zeros(n, dtype=np.float32)
    for i, ch in enumerate(text):
        v[ord(ch) % n] += 1.0
    s = v.sum()
    return v / s if s else v


class MultiSpiralSystem:
    def __init__(self, seed=SEED):
        self.rng = np.random.default_rng(seed)
        self.holders = [SpiralHolder(i, seed=seed) for i in range(N_SPIRALS)]
        self.t = 0.0
        # RECON: scalar readout heads (linear over the N_SPIRALS*DIM concatenated outputs)
        n = N_SPIRALS * DIM
        self.read_w = np.zeros(n, dtype=np.float32); self.read_b = 0.0
        self.coll_w = np.zeros(n, dtype=np.float32); self.coll_b = 0.0
        self.inv_w = np.zeros(n, dtype=np.float32); self.inv_b = 0.0
        self.wiki = [fetch_wiki(ti) for ti in WIKI_TITLES]
        self.wiki_feats = np.stack([text_features(w) for w in self.wiki])
        self.dist_in = 4 + N_REL + 16 + 4
        self.dist_head = DistinctionHead(self.dist_in, seed=seed)
        self.lr = 1e-3
        self.state = "init"

    # ----- geometry / relations -----
    def relations(self, i, t):
        me = self.holders[i]
        c = np.array(me.offset)
        d = [np.linalg.norm(c - np.array(h.offset)) for j, h in enumerate(self.holders) if j != i]
        return np.array([np.mean(d), np.min(d), np.max(d), np.sin(t + me.phase)], dtype=np.float32)

    def run_all(self, t, mix=0.0):
        xs, outs = [], []
        for i, h in enumerate(self.holders):
            x, o = h.step(t, self.relations(i, t))
            xs.append(x); outs.append(o)
        outs = np.stack(outs)
        if mix > 0:  # RECON: crosstalk = blend each output with the mean of the others
            others = (outs.sum(0, keepdims=True) - outs) / max(1, len(outs) - 1)
            outs = (1 - mix) * outs + mix * others
        return np.stack(xs), outs

    def tell_time(self):
        self.t += 0.1
        _, outs = self.run_all(self.t)
        return outs, self.t

    # ----- readouts -----
    def _flat(self, outs):
        return np.asarray(outs, dtype=np.float32).ravel()

    def readout_forward(self, outs):
        return float(self.read_w @ self._flat(outs) + self.read_b)

    def readout_target(self, outs=None):
        return float(np.mean(outs)) if outs is not None else self._rt

    def collective_forward(self, outs):
        return float(self.coll_w @ self._flat(outs) + self.coll_b)

    def collective_target(self, outs=None):
        return float(np.var(np.mean(outs, axis=1))) if outs is not None else self._ct

    def invariant_forward(self, outs):
        return float(self.inv_w @ self._flat(outs) + self.inv_b)

    def invariant_target(self, t):
        return float(0.5 + 0.5 * np.sin(t))

    def train_readout(self, lr=1.5e-2):
        _, outs = self.run_all(self.t)
        f = self._flat(outs)
        r_tgt = float(np.mean(outs)); c_tgt = float(np.var(np.mean(outs, axis=1))); i_tgt = self.invariant_target(self.t)
        self._rt, self._ct = r_tgt, c_tgt
        res = []
        for (wn, bn, tgt) in (("read_w", "read_b", r_tgt), ("coll_w", "coll_b", c_tgt), ("inv_w", "inv_b", i_tgt)):
            w = getattr(self, wn); b = getattr(self, bn)
            pred = float(w @ f + b)
            e = pred - tgt
            setattr(self, wn, (w - lr * 2 * e * f / (np.linalg.norm(f) ** 2 + 1e-6)).astype(np.float32))
            setattr(self, bn, b - lr * 2 * e)
            res += [e ** 2, pred, tgt]
        return tuple(res)

    # ----- reasoner training -----
    def adaptive_round(self, mix=0.08, use_wiki=False, n_steps=8):
        tr = []
        for k in range(n_steps):
            t = self.t + 0.05 * k
            for i, h in enumerate(self.holders):
                x = h.geom(t, self.relations(i, t))
                # RECON: target = next-step geometry of the same spiral
                y = h.geom(t + 0.05, self.relations(i, t + 0.05))
                tr.append(h.reasoner.train_step(x, y, lr=self.lr))
        self.t += 0.05 * n_steps
        va, va_xt = [], []
        for k in range(4):
            t = self.t + 1.0 + 0.05 * k
            xs, outs = [], []
            for i, h in enumerate(self.holders):
                x = h.geom(t, self.relations(i, t))
                xs.append(x); outs.append(h.reasoner.forward(x)[0])
            outs = np.stack(outs)
            ys = np.stack([h.geom(t + 0.05, self.relations(i, t + 0.05)) for i, h in enumerate(self.holders)])
            va.append(float(np.mean((outs - ys) ** 2)))
            others = (outs.sum(0, keepdims=True) - outs) / max(1, len(outs) - 1)
            va_xt.append(float(np.mean(((1 - mix) * outs + mix * others - ys) ** 2)))
        tr, va, va_xt = float(np.mean(tr)), float(np.mean(va)), float(np.mean(va_xt))
        # RECON: adaptive lr
        if va_xt > va * 1.5:
            self.state = "crosstalk"; self.lr *= 0.9
        elif tr < 1e-3:
            self.state = "settled"
        else:
            self.state = "learning"
        for h in self.holders:
            h.reasoner.govern(GOV_DECAY)
        return tr, va, va_xt, self.state, self.lr

    # ----- distinction -----
    def make_distinction(self, t, use_wiki=True, leak=None, class_dependent_view=True):
        leak = LEAK_LABEL if leak is None else leak
        if not class_dependent_view:
            import littlebit_torch as _lt
            return _lt.class_independent_distinction(self, t, use_wiki, leak=leak)
        which = int(self.rng.integers(0, 4))
        i = int(self.rng.integers(0, N_SPIRALS))
        h = self.holders[i]
        sp = make_spiral(turns=h.turns, radius_max=h.radius, phase=h.phase, offset=h.offset, t=t)
        # RECON: vals = genuine spiral signals (per-class views of the geometry)
        if which == 0:    # name: identity (phase, offset)
            vals = np.array([np.sin(h.phase), np.cos(h.phase), h.offset[0], h.offset[1]], dtype=np.float32)
        elif which == 1:  # link: relations to other spirals
            vals = self.relations(i, t)
        elif which == 2:  # limit: radius / extent
            vals = np.array([h.radius, sp[:, 0].max() - sp[:, 0].min(), sp[:, 1].max() - sp[:, 1].min(), t % 1.0], dtype=np.float32)
        else:             # whole: collective stats
            allsp = [make_spiral(turns=hh.turns, radius_max=hh.radius, phase=hh.phase, offset=hh.offset, t=t) for hh in self.holders]
            vals = np.array([np.mean([s.mean() for s in allsp]), np.mean([s.std() for s in allsp]),
                             np.mean([hh.turns for hh in self.holders]), np.mean([hh.radius for hh in self.holders])], dtype=np.float32)
        rel = self.relations(i, t)
        if use_wiki:
            # wiki title tied to the class: titles[1:5] = Geometry, Distinction, Limit, Whole
            wf = self.wiki_feats[1 + which] if self.rng.random() < 0.5 else self.wiki_feats[0]
            label = WIKI_TITLES[1 + which]
        else:
            wf = np.zeros(16, dtype=np.float32)
            label = ["name", "link", "limit", "whole"][which]
        vals = np.concatenate([vals, rel, wf]).astype(np.float32)
        if leak:
            feat = np.concatenate([vals, np.eye(4)[which]])
        else:
            feat = np.concatenate([vals, np.zeros(4)])
        tgt = which / 3.0
        return feat.astype(np.float32), which, tgt, label

    def distinction_phase(self, n_steps=40, lr=3e-2, use_wiki=True):
        errs, correct = [], 0
        for s in range(n_steps):
            feat, which, tgt, _ = self.make_distinction(self.t + 0.01 * s, use_wiki=use_wiki)
            pred, _, _ = self.dist_head.forward(feat)
            correct += int(round(np.clip(pred * 3, 0, 3))) == which
            errs.append(self.dist_head.train_step(feat, tgt, lr))
        return float(np.mean(errs)), correct / n_steps

    def eval_distinction(self, n=200, use_wiki=True, leak=None, t=0.0):
        correct = 0
        for i in range(n):
            feat, which, tgt, _ = self.make_distinction(t + i * 0.1, use_wiki=use_wiki, leak=leak)
            pred, _, _ = self.dist_head.forward(feat)
            correct += int(round(np.clip(pred * 3, 0, 3))) == which
        return correct / n

    def govern_all(self, extra=0.0):
        for h in self.holders:
            h.reasoner.govern(extra)

    # ----- persistence (RECON save; load matches surviving text) -----
    def save_bz2(self, path):
        d = {"read_w": self.read_w, "read_b": np.array([self.read_b]), "coll_w": self.coll_w,
             "coll_b": np.array([self.coll_b]), "inv_w": self.inv_w, "inv_b": np.array([self.inv_b]),
             "dist_W1": self.dist_head.W1, "dist_b1": self.dist_head.b1, "dist_W2": self.dist_head.W2,
             "dist_b2": np.array([self.dist_head.b2])}
        for i, h in enumerate(self.holders):
            for k, v in h.reasoner.get_all_params().items():
                d[f"s{i}_{k}"] = v
            d[f"s{i}_trace"] = h.trace
        buf = io.BytesIO()
        np.savez(buf, **d)
        with bz2.open(path, "wb") as f:
            f.write(buf.getvalue())

    def load_bz2(self, path):
        with bz2.open(path, "rb") as f:
            data = np.load(io.BytesIO(f.read()))
        self.inv_b = float(data['inv_b'][0])
        if 'dist_W1' in data:
            self.dist_head.W1 = data['dist_W1']
            self.dist_head.b1 = data['dist_b1']
            self.dist_head.W2 = data['dist_W2']
            self.dist_head.b2 = float(data['dist_b2'][0])
        for i, h in enumerate(self.holders):
            sub = {k[len(f's{i}_'):]: data[k] for k in data.files
                   if k.startswith(f's{i}_') and not k.endswith('_trace')}
            h.reasoner.set_all_params(sub)
            if f's{i}_trace' in data:
                h.trace = data[f's{i}_trace']
        self.govern_all(0.0)

    def total_stats(self):
        eff = bits = 0
        for h in self.holders:
            e, b = h.reasoner.stats()
            eff += e
            bits += b
        return {
            "n_spirals": len(self.holders),
            "effective_params": eff,
            "stored_bits": bits,
            "bits_per_weight": bits / eff if eff else 0,
            "memory_mb_approx": bits / 8 / 1024 / 1024
        }


def make_spiral(n_points=12, turns=3.0, radius_max=1.0, phase=0.0, offset=(0.0, 0.0), t=0.0):
    theta = np.linspace(phase + t, phase + t + turns * 2 * np.pi, n_points)
    r = np.linspace(0.0, radius_max, n_points)
    x = r * np.cos(theta) + offset[0]
    y = r * np.sin(theta) + offset[1]
    return np.stack([x, y], axis=1).astype(np.float32)


def pack_single(spiral, t=0.0, relations=None, trace=None, dim=DIM):
    flat = spiral.ravel().astype(np.float32)
    geom = np.zeros(dim, dtype=np.float32)
    tail = TRACE_DIM + N_REL + 4
    n = min(len(flat), max(0, dim - tail))
    if n:
        geom[:n] = flat[:n]
    if trace is not None and dim >= tail:
        tr = np.asarray(trace, dtype=np.float32)[:TRACE_DIM]
        geom[-(tail):-(tail - TRACE_DIM)] = tr
    if relations is not None and dim >= (N_REL + 4):
        rel = np.asarray(relations, dtype=np.float32)[:N_REL]
        geom[-(N_REL + 4):-4] = rel
    if dim >= 4:
        geom[-4] = np.float32(t)
        geom[-3] = np.sin(t)
        geom[-2] = np.cos(t)
        geom[-1] = np.float32(t % (2 * np.pi))
    return geom


def probe(system, n=8, use_wiki=True):
    print("\n=== PROBE ===")
    outs, t = system.tell_time()
    print(f"time {t:.3f}")
    print(f"mean {system.readout_forward(outs):.4f}/{system.readout_target():.4f}")
    print(f"var  {system.collective_forward(outs):.4f}/{system.collective_target():.4f}")
    print(f"arc  {system.invariant_forward(outs):.4f}/{system.invariant_target(t):.4f}")
    names = ["name", "link", "limit", "whole"]
    correct = 0
    print("\ndistinction questions (class):")
    for i in range(n):
        feat, which, tgt, label = system.make_distinction(t + i * 0.1, use_wiki=use_wiki)
        pred, _, _ = system.dist_head.forward(feat)
        pred_cls = int(round(np.clip(pred * 3, 0, 3)))
        ok = pred_cls == which
        if ok:
            correct += 1
        print(f"  {str(label):12s} true {names[which]:6s} pred {names[pred_cls]:6s} {'OK' if ok else 'MISS'}")
    acc = correct / max(n, 1)
    print(f"accuracy: {acc:.3f}")
    return acc


if __name__ == "__main__":
    system = MultiSpiralSystem()
    print("Config:", DIM, LAYERS, RANK, N_SPIRALS, "wiki_limit", WIKI_LIMIT)
    print("Titles:", WIKI_TITLES)
    print("Total stats:", system.total_stats())

    print("\n--- training (distinction = which class) ---")
    for rnd in range(20):
        tr, va, va_xt, state, lr = system.adaptive_round(mix=0.08, use_wiki=False)
        res = system.train_readout(lr=1.5e-2)
        d_err, d_acc = system.distinction_phase(n_steps=40, lr=3e-2, use_wiki=True)
        _, r_pred, r_tgt, _, c_pred, c_tgt, _, i_pred, i_tgt = res
        if rnd % 4 == 0 or rnd > 15:
            print(f"round {rnd}: train {tr:.5f}  val {va:.5f}  {state:8s}  "
                  f"mean {r_pred:.3f}/{r_tgt:.3f}  dist_acc {d_acc:.3f}")

    probe(system, n=8, use_wiki=True)
    probe(system, n=6, use_wiki=False)
    system.save_bz2("spiral_reasoners.bz2")
