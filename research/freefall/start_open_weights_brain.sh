#!/bin/bash
# Start the open-weights vision bridge (default Qwen/Qwen2.5-VL-3B-Instruct, PyTorch bfloat16, CPU,
# LittleBitAdapter on the LM attention projections) on http://127.0.0.1:8000/v1 and a separate
# Freefall brain on ws://127.0.0.1:8766 that uses it. The Ollama brain on 8765 is left as is.
#
# Memory: the 3B bf16 model needs ~8 GB RSS. Before starting, idle Ollama models are unloaded
# (ollama stop) so the box does not run out of RAM. If an Ollama model looks busy (llama-server CPU
# active, or an Ollama POST in the last 2 minutes) nothing is unloaded and the script exits 3.
#
# Usage: start_open_weights_brain.sh                 (adapter on, no say shim)
#        OW_ADAPTER=off start_open_weights_brain.sh
#        OW_WRAP_SAY=1 start_open_weights_brain.sh   (wrap replies lacking a command line as say "...")
#        OW_MODEL=Qwen/Qwen2-VL-2B-Instruct start_open_weights_brain.sh
#        OW_KEEP_OLLAMA=1 start_open_weights_brain.sh (skip the Ollama idle check/unload)
# Ask Freefall through it:
#   cd /workspace/freefall && LD_LIBRARY_PATH=$PWD/debs/extracted/usr/lib/x86_64-linux-gnu \
#     squashfs-root/AppRun client --brain ws://127.0.0.1:8766/v1/session --fake --mode guide --text "..." --yes
cd /workspace/freefall
MODEL=${OW_MODEL:-Qwen/Qwen2.5-VL-3B-Instruct}
MAXPIX=${OW_IMAGE_MAX_PIXELS:-401408}   # Qwen pixel budget; keeps CPU vision encoding fast
OLLAMA=/workspace/local-llm/ollama/bin/ollama
export OLLAMA_MODELS=/workspace/local-llm/models
up() { (exec 3<>/dev/tcp/127.0.0.1/$1) 2>/dev/null; }

if ! curl -s localhost:8000/health >/dev/null; then
  if [ -z "$OW_KEEP_OLLAMA" ] && curl -s localhost:11434/api/ps >/dev/null; then
    loaded=$(curl -s localhost:11434/api/ps | python3 -c 'import json,sys; print(" ".join(m["name"] for m in json.load(sys.stdin).get("models",[])))')
    if [ -n "$loaded" ]; then
      busy=0
      for pid in $(pgrep -f "llama-server --model"); do
        c1=$(awk '{print $14+$15}' /proc/$pid/stat); sleep 2; c2=$(awk '{print $14+$15}' /proc/$pid/stat)
        [ $((c2 - c1)) -gt 20 ] && busy=1
      done
      if [ -f ollama_serve.log ]; then
        last=$(grep 'POST' ollama_serve.log | tail -1 | awk '{print $3, $4}')
        if [ -n "$last" ]; then
          age=$(( $(date +%s) - $(date -d "$last" +%s) ))
          [ "$age" -lt 120 ] && busy=1
        fi
      fi
      if [ "$busy" = 1 ]; then
        echo "Loaded Ollama model(s) [$loaded] look busy; not unloading. Re-run later or set OW_KEEP_OLLAMA=1 if RAM allows." >&2
        exit 3
      fi
      for m in $loaded; do
        echo "unloading idle Ollama model $m"
        $OLLAMA stop "$m" >/dev/null 2>&1
      done
      sleep 3
    fi
  fi
  free -m | sed -n 2p
  OW_ADAPTER=${OW_ADAPTER:-on} nohup ow_bridge/.venv/bin/python open_weights_vl_bridge.py --port 8000 \
    --model "$MODEL" --image-longest-edge "$MAXPIX" \
    --adapter ${OW_ADAPTER:-on} ${OW_ADAPTER_PATH:+--adapter-path "$OW_ADAPTER_PATH"} ${OW_WRAP_SAY:+--wrap-say} > /workspace/freefall/ow_bridge/bridge.log 2>&1 &
  for i in $(seq 1 90); do curl -s localhost:8000/health >/dev/null && break; sleep 2; done
fi
if ! up 8766; then
  export LD_LIBRARY_PATH=$PWD/debs/extracted/usr/lib/x86_64-linux-gnu
  FREEFALL_OPENAI_COMPATIBLE_BASE_URL=http://127.0.0.1:8000/v1 \
  nohup squashfs-root/AppRun brain --host 127.0.0.1 --port 8766 \
    --provider openai-compatible:$MODEL --decider local \
    --runs-dir /workspace/freefall/runs > /workspace/freefall/ow_bridge/brain_ow.log 2>&1 &
  for i in $(seq 1 30); do up 8766 && break; sleep 1; done
fi
curl -s localhost:8000/health; echo
tail -2 /workspace/freefall/ow_bridge/brain_ow.log
