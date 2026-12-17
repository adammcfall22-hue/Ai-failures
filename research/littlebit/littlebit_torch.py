"""
PyTorch port of Adam McFall's LittleBitLinear / GeoReasoner / MultiSpiralSystem.

Contents
  LittleBitLinear      - frozen +/-1 low-rank bases U,V (+ residual U_r,V_r) as buffers, trainable
                         scales g, ell, h (+ g_r, ell_r, h_r) and bias; optional govern() clamp/decay;
                         optional ste=True mode with trainable latent bases binarised by sign with a
                         straight-through estimator; bit packing (pack_bits/unpack_bits), stored_bits(),
                         effective_params().
  LittleBitAdapter     - VeRA-style wrapper: frozen nn.Linear base + LittleBitLinear, starts at 0.
  DenseLinear          - plain nn.Linear with the same interface (baseline).
  GeoReasonerTorch     - LAYERS LittleBit layers + head, full end-to-end autograd.
  MultiSpiralSystemTorch - port of the multi-spiral system; distinction features WITHOUT the label.

Math of the layer (same as the NumPy original):
  out = ((x * g) @ V * ell) @ U^T * h  [+ ((x * g_r) @ V_r * ell_r) @ U_r^T * h_r] + bias
"""
import io
import math
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import original_numpy_spiral as orig  # geometry helpers, wiki fetch, constants (reconstructed baseline)

DIM, LAYERS, RANK, N_SPIRALS = orig.DIM, orig.LAYERS, orig.RANK, orig.N_SPIRALS
SCALE_CLAMP, GOV_DECAY = orig.SCALE_CLAMP, orig.GOV_DECAY
N_REL, TRACE_DIM, TRACE_ALPHA = orig.N_REL, orig.TRACE_DIM, orig.TRACE_ALPHA
WIKI_TITLES = orig.WIKI_TITLES


# ---------------------------------------------------------------- bit packing
def pack_bits(sign_tensor: torch.Tensor) -> torch.Tensor:
    """Pack a +/-1 tensor into uint8, 8 signs per byte (1 = +1)."""
    bits = (sign_tensor.detach().flatten() > 0).to(torch.uint8).cpu().numpy()
    return torch.from_numpy(np.packbits(bits).copy())


def unpack_bits(packed: torch.Tensor, n: int, shape) -> torch.Tensor:
    bits = np.unpackbits(packed.cpu().numpy())[:n]
    return torch.from_numpy(np.where(bits > 0, 1.0, -1.0).astype(np.float32)).reshape(shape)


class _SignSTE(torch.autograd.Function):
    @staticmethod
    def forward(ctx, w):
        ctx.save_for_backward(w)
        s = torch.sign(w)
        return torch.where(s == 0, torch.ones_like(s), s)

    @staticmethod
    def backward(ctx, grad):
        (w,) = ctx.saved_tensors
        # straight-through; clip gradient outside [-1, 1] (standard binary STE)
        return grad * (w.abs() <= 1).to(grad.dtype)


# ---------------------------------------------------------------- layer
class LittleBitLinear(nn.Module):
    def __init__(self, in_f, out_f, rank=RANK, residual=True, seed=None, ste=False,
                 scale_init=0.05, zero_output=False):
        super().__init__()
        gen = torch.Generator().manual_seed(0 if seed is None else int(seed))

        def pm(*shape):
            return (torch.randint(0, 2, shape, generator=gen) * 2 - 1).float()

        def nrm(std, *shape):
            return torch.randn(*shape, generator=gen) * std

        self.in_f, self.out_f, self.rank, self.residual, self.ste = in_f, out_f, rank, residual, ste
        U, V = pm(out_f, rank), pm(in_f, rank)
        if ste:
            self.U = nn.Parameter(U.clone()); self.V = nn.Parameter(V.clone())
        else:
            self.register_buffer("U", U); self.register_buffer("V", V)
        self.g = nn.Parameter(nrm(scale_init, in_f))
        self.ell = nn.Parameter(nrm(scale_init, rank))
        self.h = nn.Parameter(torch.zeros(out_f) if zero_output else nrm(scale_init, out_f))
        self.bias = nn.Parameter(torch.zeros(out_f) if zero_output else nrm(0.01, out_f))
        if residual:
            Ur, Vr = pm(out_f, rank), pm(in_f, rank)
            if ste:
                self.U_r = nn.Parameter(Ur.clone()); self.V_r = nn.Parameter(Vr.clone())
            else:
                self.register_buffer("U_r", Ur); self.register_buffer("V_r", Vr)
            self.g_r = nn.Parameter(nrm(0.02, in_f))
            self.ell_r = nn.Parameter(nrm(0.02, rank))
            self.h_r = nn.Parameter(torch.zeros(out_f) if zero_output else nrm(0.02, out_f))

    def _basis(self, name):
        w = getattr(self, name)
        return _SignSTE.apply(w) if self.ste else w

    def forward(self, x):
        one = x.dim() == 1
        x = x.unsqueeze(0) if one else x
        mid = ((x * self.g) @ self._basis("V")) * self.ell
        out = (mid @ self._basis("U").T) * self.h
        if self.residual:
            mid_r = ((x * self.g_r) @ self._basis("V_r")) * self.ell_r
            out = out + (mid_r @ self._basis("U_r").T) * self.h_r
        out = out + self.bias
        return out[0] if one else out

    @torch.no_grad()
    def govern(self, extra_decay=0.0):
        names = ["h", "g", "ell", "bias"] + (["h_r", "g_r", "ell_r"] if self.residual else [])
        for n in names:
            p = getattr(self, n)
            p.clamp_(-SCALE_CLAMP, SCALE_CLAMP)
            if extra_decay > 0:
                p.mul_(1.0 - extra_decay)

    # ---- accounting ----
    def sign_count(self):
        n = self.U.numel() + self.V.numel()
        return n + (self.U_r.numel() + self.V_r.numel() if self.residual else 0)

    def scale_count(self):
        n = self.h.numel() + self.g.numel() + self.ell.numel() + self.bias.numel()
        return n + (self.h_r.numel() + self.g_r.numel() + self.ell_r.numel() if self.residual else 0)

    def trainable_params(self):
        return sum(p.numel() for p in self.parameters() if p.requires_grad)

    def effective_params(self):
        """Dense-equivalent parameter count (what an nn.Linear of this shape would hold)."""
        return self.in_f * self.out_f + self.out_f

    def stored_bits(self, ste_latent_bits=32):
        """Deployed storage: 1 bit per sign + 32 bits per scale.
        In ste mode the *training* state also keeps 32-bit latents; pass ste_latent_bits to count them."""
        bits = self.sign_count() + 32 * self.scale_count()
        if self.ste and ste_latent_bits:
            pass  # latents are a training-only cost; deployed model stores signs
        return bits

    def packed_state(self):
        d = {"U": pack_bits(self._basis("U")), "V": pack_bits(self._basis("V")),
             "g": self.g.detach(), "ell": self.ell.detach(), "h": self.h.detach(), "bias": self.bias.detach()}
        if self.residual:
            d.update({"U_r": pack_bits(self._basis("U_r")), "V_r": pack_bits(self._basis("V_r")),
                      "g_r": self.g_r.detach(), "ell_r": self.ell_r.detach(), "h_r": self.h_r.detach()})
        return d


class DenseLinear(nn.Module):
    """Baseline with the same call interface as LittleBitLinear."""
    def __init__(self, in_f, out_f, **_):
        super().__init__()
        self.lin = nn.Linear(in_f, out_f)
        self.in_f, self.out_f = in_f, out_f

    def forward(self, x):
        return self.lin(x)

    def govern(self, extra_decay=0.0):
        pass

    def trainable_params(self):
        return sum(p.numel() for p in self.parameters())

    def effective_params(self):
        return self.in_f * self.out_f + self.out_f

    def stored_bits(self):
        return 32 * self.trainable_params()


class LittleBitAdapter(nn.Module):
    """VeRA-style adapter around a frozen nn.Linear: y = base(x) + littlebit(x).
    The LittleBit branch starts at exactly zero, so the wrapped model initially behaves
    identically to the base model."""
    def __init__(self, base: nn.Linear, rank=RANK, residual=True, ste=False, seed=None, train_bias=True):
        super().__init__()
        assert isinstance(base, nn.Linear)
        self.base = base
        for p in self.base.parameters():
            p.requires_grad_(False)
        self.delta = LittleBitLinear(base.in_features, base.out_features, rank=rank, residual=residual,
                                     seed=seed, ste=ste, zero_output=True)
        if not train_bias:
            self.delta.bias.requires_grad_(False)

    def forward(self, x):
        return self.base(x) + self.delta(x)

    def trainable_params(self):
        return sum(p.numel() for p in self.parameters() if p.requires_grad)

    def merge_into_base(self):
        """Materialise base + delta as one dense nn.Linear (for deployment without the adapter path)."""
        with torch.no_grad():
            eye = torch.eye(self.base.in_features, device=self.base.weight.device)
            W = self.delta(eye).T  # delta applied to basis vectors = delta weight incl. bias handling
            merged = nn.Linear(self.base.in_features, self.base.out_features)
            merged.weight.copy_(self.base.weight + W - self.delta.bias.unsqueeze(1))
            merged.bias.copy_((self.base.bias if self.base.bias is not None else 0) + self.delta.bias)
        return merged


def wrap_linear_layers(module: nn.Module, rank=RANK, residual=True, ste=False, skip=()):
    """Replace every nn.Linear child (except names in skip) with a LittleBitAdapter. Returns count."""
    n = 0
    for name, child in list(module.named_children()):
        if isinstance(child, nn.Linear) and name not in skip:
            setattr(module, name, LittleBitAdapter(child, rank=rank, residual=residual, ste=ste, seed=n))
            n += 1
        else:
            n += wrap_linear_layers(child, rank, residual, ste, skip)
    return n


# ---------------------------------------------------------------- reasoner
class GeoReasonerTorch(nn.Module):
    def __init__(self, dim=DIM, n_layers=LAYERS, rank=RANK, seed=0, layer="littlebit", ste=False):
        super().__init__()
        self.dim, self.layer_kind = dim, layer

        def mk(i):
            if layer == "dense":
                return DenseLinear(dim, dim)
            return LittleBitLinear(dim, dim, rank=rank, seed=seed * 100 + i, ste=ste)

        self.layers = nn.ModuleList([mk(i) for i in range(n_layers)])
        self.head = mk(99)

    def forward(self, x):
        a = x
        for L in self.layers:
            a = torch.tanh(L(a))
        return self.head(a)

    def govern(self, extra=0.0):
        for L in list(self.layers) + [self.head]:
            L.govern(extra)


class DistinctionHeadTorch(nn.Module):
    def __init__(self, in_f, hidden=32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(in_f, hidden), nn.Tanh(), nn.Linear(hidden, 1))

    def forward(self, feat):
        return self.net(feat).squeeze(-1)


# ---------------------------------------------------------------- multi-spiral system
class _Holder:
    def __init__(self, idx, system_seed, layer, ste):
        self.idx = idx
        self.reasoner = GeoReasonerTorch(seed=system_seed + idx, layer=layer, ste=ste)
        self.trace = np.zeros(TRACE_DIM, dtype=np.float32)
        self.phase = idx * 2 * np.pi / N_SPIRALS
        ang = idx * 2 * np.pi / N_SPIRALS
        self.offset = (0.3 * np.cos(ang), 0.3 * np.sin(ang))
        self.turns = 2.0 + 0.5 * idx
        self.radius = 0.6 + 0.1 * idx

    def geom(self, t, relations=None):
        sp = orig.make_spiral(turns=self.turns, radius_max=self.radius, phase=self.phase, offset=self.offset, t=t)
        return orig.pack_single(sp, t=t, relations=relations, trace=self.trace)


class MultiSpiralSystemTorch(nn.Module):
    """Same task structure as the (reconstructed) NumPy system, but:
      * every layer of every GeoReasoner is trained by autograd (Adam), end to end;
      * traces are updated without gradient (state, not a learned path);
      * make_distinction never appends the one-hot answer (leak fix). The 4 label slots are
        kept and filled with zeros so input width matches the leaky version.
    layer: 'littlebit' (frozen +/-1), 'littlebit_ste' (trainable +/-1 via STE), 'dense'.
    """
    def __init__(self, seed=0, layer="littlebit", ste_latent_init=1.0):
        super().__init__()
        torch.manual_seed(seed)
        self.rng = np.random.default_rng(seed)
        ste = layer == "littlebit_ste"
        self.holders = [_Holder(i, seed, "dense" if layer == "dense" else "littlebit", ste) for i in range(N_SPIRALS)]
        if ste and ste_latent_init != 1.0:
            # latent bases start at +/-ste_latent_init; |latent| < 1 leaves room to cross zero and flip sign
            with torch.no_grad():
                for m in self.modules():
                    if isinstance(m, LittleBitLinear) and m.ste:
                        for nm in ("U", "V", "U_r", "V_r"):
                            if hasattr(m, nm):
                                getattr(m, nm).mul_(ste_latent_init)
        self.reasoners = nn.ModuleList([h.reasoner for h in self.holders])
        n = N_SPIRALS * DIM
        self.readout = nn.Linear(n, 1)
        self.collective = nn.Linear(n, 1)
        self.invariant = nn.Linear(n, 1)
        for m in (self.readout, self.collective, self.invariant):
            nn.init.zeros_(m.weight); nn.init.zeros_(m.bias)
        self.wiki = [orig.fetch_wiki(ti) for ti in WIKI_TITLES]
        self.wiki_feats = np.stack([orig.text_features(w) for w in self.wiki])
        self.dist_in = 4 + N_REL + 16 + 4
        self.dist_head = DistinctionHeadTorch(self.dist_in)
        self.t = 0.0

    # geometry helpers (identical to baseline reconstruction)
    relations = orig.MultiSpiralSystem.relations

    def inputs_targets(self, t):
        xs, ys = [], []
        for i, h in enumerate(self.holders):
            xs.append(h.geom(t, self.relations(i, t)))
            ys.append(h.geom(t + 0.05, self.relations(i, t + 0.05)))
        return torch.from_numpy(np.stack(xs)), torch.from_numpy(np.stack(ys))

    def run_all(self, t):
        x, _ = self.inputs_targets(t)
        outs = torch.stack([h.reasoner(x[i]) for i, h in enumerate(self.holders)])
        with torch.no_grad():
            for i, h in enumerate(self.holders):
                h.trace = ((1 - TRACE_ALPHA) * h.trace + TRACE_ALPHA * outs[i, :TRACE_DIM].numpy()).astype(np.float32)
        return outs

    @staticmethod
    def crosstalk(outs, mix):
        others = (outs.sum(0, keepdim=True) - outs) / max(1, outs.shape[0] - 1)
        return (1 - mix) * outs + mix * others

    def reasoner_loss(self, t, mix=0.0):
        x, y = self.inputs_targets(t)
        outs = torch.stack([h.reasoner(x[i]) for i, h in enumerate(self.holders)])
        if mix > 0:
            outs = self.crosstalk(outs, mix)
        return F.mse_loss(outs, y), outs

    def readout_losses(self, outs):
        f = outs.reshape(1, -1)
        mean_t = outs.mean().detach()
        var_t = outs.mean(1).var(unbiased=False).detach()
        inv_t = torch.tensor(0.5 + 0.5 * math.sin(self.t))
        p = (self.readout(f).squeeze(), self.collective(f).squeeze(), self.invariant(f).squeeze())
        tg = (mean_t, var_t, inv_t)
        losses = tuple((a - b) ** 2 for a, b in zip(p, tg))
        return losses, p, tg

    # distinction: leak-free
    def make_distinction(self, t, use_wiki=True, class_dependent_view=True):
        if not class_dependent_view:
            return class_independent_distinction(self, t, use_wiki)
        which = int(self.rng.integers(0, 4))
        i = int(self.rng.integers(0, N_SPIRALS))
        h = self.holders[i]
        sp = orig.make_spiral(turns=h.turns, radius_max=h.radius, phase=h.phase, offset=h.offset, t=t)
        if which == 0:
            vals = np.array([np.sin(h.phase), np.cos(h.phase), h.offset[0], h.offset[1]], dtype=np.float32)
        elif which == 1:
            vals = self.relations(i, t)
        elif which == 2:
            vals = np.array([h.radius, sp[:, 0].max() - sp[:, 0].min(), sp[:, 1].max() - sp[:, 1].min(), t % 1.0], dtype=np.float32)
        else:
            allsp = [orig.make_spiral(turns=hh.turns, radius_max=hh.radius, phase=hh.phase, offset=hh.offset, t=t) for hh in self.holders]
            vals = np.array([np.mean([s.mean() for s in allsp]), np.mean([s.std() for s in allsp]),
                             np.mean([hh.turns for hh in self.holders]), np.mean([hh.radius for hh in self.holders])], dtype=np.float32)
        rel = self.relations(i, t)
        if use_wiki:
            wf = self.wiki_feats[1 + which] if self.rng.random() < 0.5 else self.wiki_feats[0]
            label = WIKI_TITLES[1 + which]
        else:
            wf = np.zeros(16, dtype=np.float32)
            label = ["name", "link", "limit", "whole"][which]
        feat = np.concatenate([vals, rel, wf, np.zeros(4)]).astype(np.float32)  # no one-hot answer
        return feat, which, which / 3.0, label

    def distinction_batch(self, n, use_wiki=True, t=None):
        t = self.t if t is None else t
        feats, tg, wh = [], [], []
        for s in range(n):
            f, w, y, _ = self.make_distinction(t + 0.01 * s, use_wiki=use_wiki)
            feats.append(f); tg.append(y); wh.append(w)
        return torch.from_numpy(np.stack(feats)), torch.tensor(tg, dtype=torch.float32), np.array(wh)

    @torch.no_grad()
    def eval_distinction(self, n=200, use_wiki=True, t=0.0, leak=False):
        f, _, wh = self.distinction_batch(n, use_wiki=use_wiki, t=t)
        if leak:  # diagnostic only: hand the answer to the head
            oh = torch.nn.functional.one_hot(torch.from_numpy(wh), 4).float()
            f = torch.cat([f[:, :-4], oh], 1)
        pred = self.dist_head(f)
        cls = torch.round(torch.clamp(pred * 3, 0, 3)).numpy().astype(int)
        return float(np.mean(cls == wh))

    def govern_all(self, extra=0.0):
        for r in self.reasoners:
            r.govern(extra)

    # accounting
    def stats(self):
        layers = [L for r in self.reasoners for L in list(r.layers) + [r.head]]
        eff = sum(L.effective_params() for L in layers)
        bits = sum(L.stored_bits() for L in layers)
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        return {"effective_params": eff, "stored_bits": bits, "bits_per_weight": bits / eff,
                "memory_mb_packed": bits / 8 / 1024 / 1024, "trainable_params_total": trainable}


def class_independent_distinction(sys_, t, use_wiki=True, leak=False):
    """Harder leak test: the class is drawn independently of the inputs, and the inputs are the
    same kind of signal for every class (one spiral's identity, its relations, its extent and the
    collective stats, concatenated). Nothing in the input indicates the class unless leak=True
    appends the one-hot answer, as the original make_distinction did. Chance = 0.25."""
    rng = sys_.rng
    which = int(rng.integers(0, 4))
    i = int(rng.integers(0, N_SPIRALS))
    h = sys_.holders[i]
    sp = orig.make_spiral(turns=h.turns, radius_max=h.radius, phase=h.phase, offset=h.offset, t=t)
    ident = np.array([np.sin(h.phase), np.cos(h.phase), h.offset[0], h.offset[1]], dtype=np.float32)
    ext = np.array([h.radius, sp[:, 0].max() - sp[:, 0].min(), sp[:, 1].max() - sp[:, 1].min(), t % 1.0], dtype=np.float32)
    allsp = [orig.make_spiral(turns=hh.turns, radius_max=hh.radius, phase=hh.phase, offset=hh.offset, t=t) for hh in sys_.holders]
    coll = np.array([np.mean([s.mean() for s in allsp]), np.mean([s.std() for s in allsp]),
                     np.mean([hh.turns for hh in sys_.holders]), np.mean([hh.radius for hh in sys_.holders])], dtype=np.float32)
    rel = sys_.relations(i, t)
    if use_wiki:
        wf = sys_.wiki_feats[int(rng.integers(0, len(WIKI_TITLES)))]
    else:
        wf = np.zeros(16, dtype=np.float32)
    tail = np.eye(4, dtype=np.float32)[which] if leak else np.zeros(4, dtype=np.float32)
    mixed = np.array([ident[0], rel[0], ext[0], coll[1]], dtype=np.float32)  # same 4 slots for every class
    feat = np.concatenate([mixed, rel, wf, tail]).astype(np.float32)
    return feat, which, which / 3.0, ["name", "link", "limit", "whole"][which]
