#!/usr/bin/env python3
"""Open-weights vision bridge behind Freefall.

Serves Qwen/Qwen2.5-VL-3B-Instruct by default (PyTorch, bfloat16, CPU; SmolVLM also supported) as an OpenAI-compatible
/v1/chat/completions endpoint (streaming SSE, which is what Freefall's openai-compatible provider uses).
The language-model attention projections (text_model ... q_proj/k_proj/v_proj/o_proj) are wrapped with
LittleBitAdapter from /workspace/littlebit/littlebit_torch.py (base frozen, adapter bias frozen at 0).

Endpoints
  GET  /health         model id, dtype, wrapped layer count, base SHA-256, memory
  GET  /v1/models      model list
  POST /v1/chat/completions   ?adapter=on|off  (default from --adapter / OW_ADAPTER)
  GET  /weights        per wrapped layer: shapes, base weight norms, adapter scale norms; base SHA-256
  GET  /last-deltas    per-layer activation norms and ||dy|| / ||y_base|| from the most recent request
  POST /adapter?state=on|off   flip the default adapter state
Each chat request appends one JSON line to /workspace/freefall/open_weights_deltas.jsonl.
"""
import argparse, base64, hashlib, io, json, os, resource, sys, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, "/workspace/littlebit")
os.environ.setdefault("HF_HOME", "/workspace/littlebit/hf_cache")

import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText
from littlebit_torch import LittleBitAdapter

TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj")
LM_PREFIXES = ("model.language_model.", "model.text_model.")  # Qwen2.5-VL / Qwen2-VL, SmolVLM
DELTAS_PATH = "/workspace/freefall/open_weights_deltas.jsonl"


def rss_mb():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return round(int(line.split()[1]) / 1024, 1)
    return None


class Bridge:
    def __init__(self, model_id, dtype, adapter_on, image_longest_edge, rank, wrap_say=False, adapter_path=None):
        self.model_id = model_id
        self.dtype = dtype
        self.lock = threading.Lock()
        t0 = time.time()
        self.processor = AutoProcessor.from_pretrained(model_id)
        if image_longest_edge:
            ip = self.processor.image_processor
            cur = getattr(ip, "size", None)
            if cur is not None and "shortest_edge" in cur and getattr(ip, "patch_size", None) == 14 \
                    and int(cur["longest_edge"] or 0) > 10_000_000:
                # Qwen2-VL / Qwen2.5-VL: size.longest_edge is a pixel budget (max_pixels)
                ip.size = {"longest_edge": int(image_longest_edge), "shortest_edge": cur["shortest_edge"]}
            else:
                ip.size = {"longest_edge": int(image_longest_edge)}
        self.image_longest_edge = image_longest_edge
        self.model = AutoModelForImageTextToText.from_pretrained(model_id, dtype=dtype, low_cpu_mem_usage=True).eval()
        for p in self.model.parameters():
            p.requires_grad_(False)
        self.rank = rank
        self.wrapped = self._wrap()
        self.adapter_default = adapter_on
        self.adapter_on_now = adapter_on  # state used by the patched forwards
        self.wrap_say = wrap_say
        self.load_s = round(time.time() - t0, 2)
        self.base_sha_at_load, self.base_tensors = self.base_sha256()
        self.adapter_path = None
        if adapter_path:
            self.load_adapter(adapter_path)
        self.stats = {}
        self.capture = False
        self.last = None
        self.turn_counter = 0
        for name, a in self.adapters():
            a.register_forward_hook(self._mk_hook(name))

    # ---- wrapping ----
    def _wrap(self):
        wrapped, seed = [], 0
        for name, parent in list(self.model.named_modules()):
            for child_name, child in list(parent.named_children()):
                full = f"{name}.{child_name}" if name else child_name
                if (child_name in TARGETS and isinstance(child, torch.nn.Linear)
                        and full.startswith(LM_PREFIXES)):
                    ad = LittleBitAdapter(child, rank=self.rank, residual=True, seed=seed, train_bias=False)
                    setattr(parent, child_name, ad)
                    self._patch(ad)
                    wrapped.append(full)
                    seed += 1
        return wrapped

    def _patch(self, ad):
        bridge = self
        def forward(x, _ad=ad):
            y = _ad.base(x)
            if bridge.adapter_on_now:
                d = _ad.delta(x)
                y = y + d.to(y.dtype)
            return y
        ad.forward = forward

    def load_adapter(self, path):
        ckpt = torch.load(path, map_location="cpu", weights_only=True)
        if "base_weight_sha256" in ckpt and ckpt["base_weight_sha256"] != self.base_sha_at_load:
            raise ValueError(f"Adapter base SHA mismatch: {ckpt['base_weight_sha256']} != {self.base_sha_at_load}")
        state = ckpt.get("adapter_state", ckpt)
        ad_map = dict(self.adapters())
        loaded = 0
        with torch.no_grad():
            for name, params in state.items():
                if name not in ad_map:
                    continue
                d = ad_map[name].delta
                for k, v in params.items():
                    if hasattr(d, k):
                        getattr(d, k).data.copy_(v.to(getattr(d, k).dtype))
                loaded += 1
        if loaded != len(ad_map):
            raise ValueError(f"Loaded {loaded} adapter layers, expected {len(ad_map)}")
        self.adapter_path = path

    def adapters(self):
        return [(n, m) for n, m in self.model.named_modules() if isinstance(m, LittleBitAdapter)]

    def _mk_hook(self, name):
        def hook(mod, inp, out):
            if not self.capture:
                return
            x = inp[0].detach()
            with torch.no_grad():
                yb = mod.base(x).float()
                d = mod.delta(x).float()
            applied = d if self.adapter_on_now else torch.zeros_like(d)
            y = out.detach().float()
            s = self.stats.setdefault(name, {"yb2": 0.0, "dy_branch2": 0.0, "dy_applied2": 0.0, "y2": 0.0,
                                             "calls": 0, "tokens": 0})
            s["yb2"] += float((yb ** 2).sum())
            s["dy_branch2"] += float((d ** 2).sum())
            s["dy_applied2"] += float((applied ** 2).sum())
            s["y2"] += float((y ** 2).sum())
            s["calls"] += 1
            s["tokens"] += int(x.shape[-2]) if x.dim() >= 2 else 1
        return hook

    # ---- hashing ----
    def base_sha256(self):
        h = hashlib.sha256()
        n = 0
        sd = self.model.state_dict()
        for k in sorted(sd):
            if ".delta." in k:
                continue
            t = sd[k].detach().cpu().contiguous()
            h.update(k.encode())
            h.update(str(tuple(t.shape)).encode())
            h.update(str(t.dtype).encode())
            h.update(t.view(torch.uint8).numpy().tobytes() if t.numel() else b"")
            n += 1
        return h.hexdigest(), n

    # ---- views ----
    def health(self):
        sha, n = self.base_sha256()
        return {
            "status": "ok",
            "model_id": self.model_id,
            "model_class": type(self.model).__name__,
            "dtype": str(next(self.model.parameters()).dtype),
            "device": "cpu",
            "torch": torch.__version__,
            "wrapped_layers": len(self.wrapped),
            "wrapped_targets": list(TARGETS),
            "wrapped_scope": (self.wrapped[0].rsplit(".layers.", 1)[0] + ".layers" if self.wrapped else "?") + ".*.self_attn.{q,k,v,o}_proj",
            "adapter_rank": self.rank,
            "adapter_trainable_params": sum(p.numel() for _, a in self.adapters() for p in a.delta.parameters() if p.requires_grad),
            "adapter_default": "on" if self.adapter_default else "off",
            "adapter_path": self.adapter_path,
            "base_weight_sha256": sha,
            "base_weight_sha256_at_load": self.base_sha_at_load,
            "base_sha256_unchanged": sha == self.base_sha_at_load,
            "base_tensors_hashed": n,
            "image_longest_edge": self.image_longest_edge or "processor default",
            "load_seconds": self.load_s,
            "rss_mb": rss_mb(),
            "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
            "requests_served": self.turn_counter,
            "wrap_say": self.wrap_say,
        }

    def weights(self):
        rows = []
        for name, a in self.adapters():
            b, d = a.base, a.delta
            r = {
                "layer": name,
                "base_weight_shape": list(b.weight.shape),
                "base_weight_dtype": str(b.weight.dtype),
                "base_weight_fro_norm": float(b.weight.float().norm()),
                "base_weight_abs_mean": float(b.weight.float().abs().mean()),
                "base_bias_norm": float(b.bias.float().norm()) if b.bias is not None else None,
                "adapter_rank": d.rank,
                "adapter_g_norm": float(d.g.detach().norm()),
                "adapter_ell_norm": float(d.ell.detach().norm()),
                "adapter_h_norm": float(d.h.detach().norm()),
                "adapter_bias_norm": float(d.bias.detach().norm()),
                "adapter_bias_frozen": not d.bias.requires_grad,
                "adapter_trainable_params": sum(p.numel() for p in d.parameters() if p.requires_grad),
            }
            if d.residual:
                r.update({"adapter_g_r_norm": float(d.g_r.detach().norm()),
                          "adapter_ell_r_norm": float(d.ell_r.detach().norm()),
                          "adapter_h_r_norm": float(d.h_r.detach().norm())})
            with torch.no_grad():
                eye = torch.eye(b.in_features, dtype=torch.float32)
                r["adapter_delta_weight_fro_norm"] = float(d(eye).norm())
            rows.append(r)
        sha, n = self.base_sha256()
        return {
            "model_id": self.model_id,
            "dtype": str(next(self.model.parameters()).dtype),
            "wrapped_layers": len(rows),
            "adapter_trainable_params": sum(r["adapter_trainable_params"] for r in rows),
            "base_params_total": sum(p.numel() for p in self.model.parameters()),
            "base_weight_sha256": sha,
            "base_weight_sha256_at_load": self.base_sha_at_load,
            "base_sha256_unchanged": sha == self.base_sha_at_load,
            "base_tensors_hashed": n,
            "adapter_default": "on" if self.adapter_default else "off",
            "adapter_path": self.adapter_path,
            "note": "LittleBitAdapter is zero-initialised (h, h_r, bias = 0), so adapter_delta_weight_fro_norm is 0 until the adapter is trained or loaded.",
            "layers": rows,
        }

    COMMAND_VERBS = ("say", "answer", "point", "draw", "ink", "done", "ask", "wait", "note", "erase", "clear")

    def _is_command_output(self, reply):
        for line in reply.strip().splitlines():
            w = line.strip().split(" ", 1)[0].strip(':').lower()
            if w in self.COMMAND_VERBS:
                return True
        return False

    # ---- generation ----
    def _parse_messages(self, messages):
        conv, images = [], []
        for m in messages:
            role = m.get("role", "user")
            c = m.get("content", "")
            parts = []
            if isinstance(c, str):
                if c:
                    parts.append({"type": "text", "text": c})
            else:
                for p in c or []:
                    t = p.get("type")
                    if t == "text":
                        parts.append({"type": "text", "text": p.get("text", "")})
                    elif t == "image_url":
                        url = (p.get("image_url") or {}).get("url", "")
                        if url.startswith("data:"):
                            raw = base64.b64decode(url.split(",", 1)[1])
                            images.append(Image.open(io.BytesIO(raw)).convert("RGB"))
                            parts.append({"type": "image"})
                        else:
                            raise ValueError("only data: image_url values are supported")
            if parts:
                conv.append({"role": role, "content": parts})
        return conv, images

    def chat(self, body, adapter_on, path_query):
        with self.lock:
            self.turn_counter += 1
            turn = self.turn_counter
            t0 = time.time()
            conv, images = self._parse_messages(body.get("messages") or [])
            text = self.processor.apply_chat_template(conv, add_generation_prompt=True)
            inputs = self.processor(text=text, images=images if images else None, return_tensors="pt")
            n_in = int(inputs["input_ids"].shape[1])
            max_new = int(body.get("max_tokens") or body.get("max_completion_tokens") or 256)
            max_new = max(1, min(max_new, 1024))
            temp = body.get("temperature")
            gen_kw = {"max_new_tokens": max_new}
            if temp is not None and float(temp) > 0:
                gen_kw.update(do_sample=True, temperature=float(temp))
            else:
                gen_kw.update(do_sample=False)
            self.adapter_on_now = adapter_on
            self.stats = {}
            self.capture = True
            try:
                with torch.no_grad():
                    out = self.model.generate(**inputs, **gen_kw)
            finally:
                self.capture = False
            gen = out[0][n_in:]
            reply = self.processor.decode(gen, skip_special_tokens=True)
            raw_reply = reply
            wrapped = False
            if self.wrap_say and not self._is_command_output(reply):
                t = " ".join(reply.split()).replace("\\", "").replace('"', "'")
                reply = 'say "' + (t if t else "(empty reply)") + '"'
                wrapped = True
            dt = time.time() - t0
            layers = []
            for name in self.wrapped:
                s = self.stats.get(name)
                if not s:
                    continue
                yb = s["yb2"] ** 0.5
                layers.append({
                    "layer": name,
                    "calls": s["calls"],
                    "y_base_norm": yb,
                    "adapter_branch_norm": s["dy_branch2"] ** 0.5,
                    "dy_applied_norm": s["dy_applied2"] ** 0.5,
                    "y_out_norm": s["y2"] ** 0.5,
                    "dy_over_y_base": (s["dy_applied2"] ** 0.5) / yb if yb else None,
                    "adapter_branch_over_y_base": (s["dy_branch2"] ** 0.5) / yb if yb else None,
                })
            ratios = [l["dy_over_y_base"] for l in layers if l["dy_over_y_base"] is not None]
            top = sorted(layers, key=lambda l: -(l["dy_over_y_base"] or 0))[:5]
            sha, _ = self.base_sha256()
            user_texts = []
            for m in body.get("messages") or []:
                c = m.get("content")
                if isinstance(c, str):
                    user_texts.append(c)
                else:
                    user_texts += [p.get("text", "") for p in c or [] if p.get("type") == "text"]
            rec = {
                "turn": turn,
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "model_id": self.model_id,
                "adapter": "on" if adapter_on else "off",
                "request_model": body.get("model"),
                "images": len(images),
                "image_sizes": [list(im.size) for im in images],
                "pixel_values_shape": list(inputs["pixel_values"].shape) if "pixel_values" in inputs else None,
                "prompt_tokens": n_in,
                "completion_tokens": int(gen.shape[0]),
                "max_new_tokens": max_new,
                "temperature": temp,
                "latency_s": round(dt, 2),
                "input_text_excerpt": "\n".join(user_texts)[-1200:],
                "reply": reply,
                "raw_model_reply": raw_reply,
                "wrapped_as_say": wrapped,
                "layers_measured": len(layers),
                "mean_dy_over_y_base": (sum(ratios) / len(ratios)) if ratios else None,
                "max_dy_over_y_base": max(ratios) if ratios else None,
                "top_layers_by_dy_over_y_base": [{"layer": l["layer"], "dy_over_y_base": l["dy_over_y_base"]} for l in top],
                "base_weight_sha256": sha,
                "base_sha256_unchanged": sha == self.base_sha_at_load,
                "rss_mb": rss_mb(),
                "layers": layers,
            }
            self.last = rec
            with open(DELTAS_PATH, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            finish = "length" if int(gen.shape[0]) >= max_new else "stop"
            return reply, n_in, int(gen.shape[0]), finish


BRIDGE = None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *a):
        sys.stderr.write("%s %s\n" % (time.strftime("%H:%M:%S"), fmt % a))

    def _json(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/health":
            return self._json(BRIDGE.health())
        if u.path == "/weights":
            return self._json(BRIDGE.weights())
        if u.path == "/last-deltas":
            if BRIDGE.last is None:
                return self._json({"error": "no chat request served yet"}, 404)
            return self._json(BRIDGE.last)
        if u.path == "/v1/models":
            return self._json({"object": "list", "data": [{"id": BRIDGE.model_id, "object": "model"}]})
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/adapter":
            st = (q.get("state") or [""])[0].lower()
            if st not in ("on", "off"):
                return self._json({"error": "state must be on or off"}, 400)
            BRIDGE.adapter_default = st == "on"
            return self._json({"adapter_default": st})
        if u.path not in ("/v1/chat/completions", "/chat/completions"):
            return self._json({"error": "not found"}, 404)
        n = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "bad json"}, 400)
        a = (q.get("adapter") or [body.get("adapter")] or [None])[0]
        if isinstance(a, str):
            adapter_on = a.lower() != "off"
        elif isinstance(a, bool):
            adapter_on = a
        else:
            adapter_on = BRIDGE.adapter_default
        try:
            reply, n_in, n_out, finish = BRIDGE.chat(body, adapter_on, u.query)
        except Exception as e:  # report errors to the caller
            return self._json({"error": {"message": f"{type(e).__name__}: {e}"}}, 500)
        cid = "chatcmpl-" + uuid.uuid4().hex[:24]
        created = int(time.time())
        model = body.get("model") or BRIDGE.model_id
        usage = {"prompt_tokens": n_in, "completion_tokens": n_out, "total_tokens": n_in + n_out}
        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.end_headers()
            def ev(obj):
                self.wfile.write(b"data: " + json.dumps(obj, ensure_ascii=False).encode() + b"\n\n")
                self.wfile.flush()
            ev({"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
                "choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}, "finish_reason": None}]})
            ev({"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
                "choices": [{"index": 0, "delta": {"content": reply}, "finish_reason": None}]})
            ev({"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
                "choices": [{"index": 0, "delta": {}, "finish_reason": finish}]})
            if (body.get("stream_options") or {}).get("include_usage"):
                ev({"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
                    "choices": [], "usage": usage})
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
            self.close_connection = True
            return
        return self._json({"id": cid, "object": "chat.completion", "created": created, "model": model,
                           "choices": [{"index": 0, "message": {"role": "assistant", "content": reply},
                                        "finish_reason": finish}],
                           "usage": usage})


def main():
    global BRIDGE
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=os.environ.get("OW_MODEL", "Qwen/Qwen2.5-VL-3B-Instruct"))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--adapter", choices=["on", "off"], default=os.environ.get("OW_ADAPTER", "on"))
    ap.add_argument("--adapter-path", default=os.environ.get("OW_ADAPTER_PATH", "") or None)
    ap.add_argument("--image-longest-edge", type=int, default=int(os.environ.get("OW_IMAGE_LONGEST_EDGE", "0")),
                    help="0 = processor default")
    ap.add_argument("--rank", type=int, default=24)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--wrap-say", action="store_true", default=os.environ.get("OW_WRAP_SAY", "0") == "1",
                    help="compatibility shim: if the model's reply has no Freefall command line, return it as a say line "
                         "so Freefall's guide mode shows it (raw reply kept in the deltas log)")
    a = ap.parse_args()
    if a.threads:
        torch.set_num_threads(a.threads)
    BRIDGE = Bridge(a.model, torch.bfloat16, a.adapter == "on", a.image_longest_edge, a.rank, a.wrap_say, a.adapter_path)
    print(json.dumps({k: v for k, v in BRIDGE.health().items()}), flush=True)
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"open-weights bridge listening on http://{a.host}:{a.port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
