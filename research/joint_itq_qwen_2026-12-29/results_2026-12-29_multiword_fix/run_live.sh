#!/bin/bash
cd /workspace/joint-itq-qwen
N=/workspace/joint-itq-qwen/results_2026-12-29_multiword_fix
set -o noclobber
run() {
  name="$1"; shift
  echo "$(date '+%H:%M:%S') START $name"
  "$@"
  echo "$(date '+%H:%M:%S') END $name exit=$?"
}
for size in 3b 7b; do
  export QWEN_TEACHING_TEST_OUT="$N/results_qwen_teaching_$size.json"
  run "live_$size" python3 test_qwen_teaching.py "qwen2.5:$size" > "$N/test_qwen_$size.log" 2>&1
done
for size in 3b 7b; do
  run "probe_$size" python3 results_2026-12-29_rerun/probe_teaching.py "qwen2.5:$size" "$N/probe_teaching_$size.json" > "$N/probe_teaching_$size.log" 2>&1
done
