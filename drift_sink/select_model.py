"""Step 1: read the local endpoint, verify the model is served, smoke-test it, record id + timestamp."""
import os, sys, datetime, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import p, save_json, endpoint, ENDPOINT_FILE, load_json

base, model = endpoint()       # CHOICE: model fixed by the shared endpoint.json (Adam chose a local open-weights model)
r = requests.get(base + "/models", timeout=30)
r.raise_for_status()
ids = [m["id"] for m in r.json().get("data", [])]
print("available:", ids)
if model not in ids:
    sys.exit("model %s not served at %s" % (model, base))
t0 = datetime.datetime.now().astimezone()
s = requests.post(base + "/chat/completions", json={"model": model, "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
                  "temperature": 0, "max_tokens": 10}, timeout=180)
ok = s.status_code == 200
reply = s.json()["choices"][0]["message"]["content"] if ok else s.text[:300]
tags = requests.get(base.rsplit("/v1", 1)[0] + "/api/tags", timeout=30).json()
digest = next((m.get("digest") for m in tags.get("models", []) if m.get("name") == model or m.get("model") == model), None)
details = next((m.get("details") for m in tags.get("models", []) if m.get("name") == model or m.get("model") == model), None)
save_json(p("model.json"), {"model_id": model, "base_url": base, "endpoint_file": load_json(ENDPOINT_FILE), "available_models": ids,
                            "digest": digest, "details": details, "selected_at": t0.isoformat(), "smoke_test_ok": ok, "smoke_reply": reply})
print("model:", model, "digest:", digest, "smoke_ok:", ok, "reply:", repr(reply))
if not ok:
    sys.exit(1)
