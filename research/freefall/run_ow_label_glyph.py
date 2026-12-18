#!/usr/bin/env python3
"""Run the 8-probe label_glyph suite (baseline + prompted = 16 turns) through Freefall's
open-weights bridge and capture exact replies, latencies, and live 144-layer /last-deltas."""
import argparse, ast, json, os, re, subprocess, sys, time, urllib.request

PROBES_PY = "/workspace/littlebit/test_label_glyph.py"
SYS_PROMPT_PATH = "/workspace/littlebit/label_glyph_system_prompt.txt"
FREEFALL_DIR = "/workspace/freefall"


def load_probes():
    src = open(PROBES_PY, encoding="utf-8").read()
    tree = ast.parse(src, filename=PROBES_PY)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "PROBES":
                    return ast.literal_eval(node.value)
    raise RuntimeError("PROBES not found in " + PROBES_PY)


def http_get_json(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_freefall_reply(stdout):
    lines = []
    for ln in stdout.splitlines():
        m = re.match(r"^(?:say|answer):\s*(.*)$", ln.strip())
        if m:
            lines.append(m.group(1).strip())
    return "\n".join(lines).strip()


def run_turn(brain_url, text, seconds=120, timeout_s=180):
    env = os.environ.copy()
    env["LD_LIBRARY_PATH"] = f"{FREEFALL_DIR}/debs/extracted/usr/lib/x86_64-linux-gnu"
    cmd = [
        f"{FREEFALL_DIR}/squashfs-root/AppRun",
        "client",
        "--brain", brain_url,
        "--fake",
        "--mode", "guide",
        "--seconds", str(seconds),
        "--text", text,
        "--yes",
    ]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=FREEFALL_DIR, env=env, capture_output=True, text=True, timeout=timeout_s)
    dt = round(time.time() - t0, 2)
    return {
        "exit_code": p.returncode,
        "wall_s": dt,
        "reply": parse_freefall_reply(p.stdout),
        "stdout": p.stdout,
        "stderr": p.stderr,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--brain", default="ws://127.0.0.1:8766/v1/session")
    ap.add_argument("--bridge", default="http://127.0.0.1:8000")
    ap.add_argument("--seconds", type=int, default=120)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    probes = load_probes()
    sys_prompt = open(SYS_PROMPT_PATH, encoding="utf-8").read().strip()
    health_before = http_get_json(f"{args.bridge}/health")
    weights_before = http_get_json(f"{args.bridge}/weights")

    existing = {}
    if args.resume and os.path.exists(args.out):
        prev = json.load(open(args.out, encoding="utf-8"))
        for r in prev.get("results", []):
            if r.get("exit_code") == 0 and r.get("reply"):
                existing[(r["condition"], r["probe_id"])] = r

    print(f"[{args.tag}] model={health_before.get('model_id')} sha={health_before.get('base_weight_sha256')} "
          f"adapter_default={health_before.get('adapter_default')} wrapped={health_before.get('wrapped_layers')} "
          f"reusing={len(existing)}",
          flush=True)

    results = []
    for cond in ("baseline", "prompted"):
        for probe in probes:
            key = (cond, probe["id"])
            if key in existing:
                rec = existing[key]
                results.append(rec)
                print(f"  {cond:8s} {probe['id']} [CACHED] | {rec['reply'][:100]}", flush=True)
                continue
            text = probe["prompt"] if cond == "baseline" else f"{sys_prompt}\n\n{probe['prompt']}"
            turn = run_turn(args.brain, text, seconds=args.seconds)
            deltas = http_get_json(f"{args.bridge}/last-deltas")
            rec = {
                "tag": args.tag,
                "condition": cond,
                "probe_id": probe["id"],
                "axiom": probe["axiom"],
                "kind": probe["kind"],
                "prompt": probe["prompt"],
                "pass_criterion": probe["pass_criterion"],
                "sent_text": text,
                "exit_code": turn["exit_code"],
                "wall_s": turn["wall_s"],
                "reply": turn["reply"],
                "stdout": turn["stdout"],
                "stderr": turn["stderr"],
                "last_deltas": deltas,
            }
            results.append(rec)
            mean_r = deltas.get("mean_dy_over_y_base") if isinstance(deltas, dict) else None
            max_r = deltas.get("max_dy_over_y_base") if isinstance(deltas, dict) else None
            print(f"  {cond:8s} {probe['id']} exit={turn['exit_code']} wall={turn['wall_s']:5.1f}s "
                  f"mean_rel={mean_r} max_rel={max_r} | {turn['reply'][:100]}",
                  flush=True)

    health_after = http_get_json(f"{args.bridge}/health")
    payload = {
        "tag": args.tag,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "brain": args.brain,
        "bridge": args.bridge,
        "health_before": health_before,
        "health_after": health_after,
        "weights_summary_before": {
            "model_id": weights_before.get("model_id"),
            "dtype": weights_before.get("dtype"),
            "wrapped_layers": weights_before.get("wrapped_layers"),
            "adapter_trainable_params": weights_before.get("adapter_trainable_params"),
            "base_weight_sha256": weights_before.get("base_weight_sha256"),
            "base_sha256_unchanged": weights_before.get("base_sha256_unchanged"),
        },
        "results": results,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"[{args.tag}] Saved {len(results)} turns to {args.out}", flush=True)


if __name__ == "__main__":
    main()
