# littlebit: PyTorch port of Adam's LittleBitLinear / multi-spiral system

## Important caveat
Adam's script as relayed was truncated: about 16,918 characters of the middle (rest of LittleBitLinear,
GeoReasoner, holders, DistinctionHead, MultiSpiralSystem incl. make_distinction, training loop, wiki loading,
save/load) were omitted, and no copy exists on the box.
- original_numpy_spiral_surviving_excerpt.py: the surviving text, exactly as relayed, with the gap marked. Not runnable.
- original_numpy_spiral.py: a RECONSTRUCTION. Every surviving line is copied unchanged; missing parts are
  re-implemented to match surviving call signatures and the earlier review notes (train_step updates only head and
  layers[-1]; head gradient passed directly; magnitude heuristic for g/ell; leak line
  feat = np.concatenate([vals, np.eye(4)[which]])). Parts marked "# RECON:" are guesses. If Adam supplies the full
  script, replace this file and rerun benchmark.py.

## Files
- littlebit_torch.py: LittleBitLinear (frozen +/-1 buffers, bit packing, stored_bits, effective_params, govern,
  ste=True), LittleBitAdapter (+ wrap_linear_layers, merge_into_base), DenseLinear, GeoReasonerTorch,
  DistinctionHeadTorch, MultiSpiralSystemTorch (full autograd, leak-free make_distinction).
- benchmark.py -> benchmark_results.json / .md, benchmark_run.log (3 seeds).
- multi_ai_bridge.py -> bridge_selftest.json. Serves /api/chat (what run_subjects.py/lib.ollama actually call)
  and /v1/chat/completions.
- .venv: CPU torch 2.15.0 + numpy.

## Leak fix
make_distinction in the torch port never appends the one-hot class. The 4 slots are kept, filled with zeros.
In the reconstruction, each class builds its feature vector from a different view of the spiral geometry, so the
class is readable from the features even without the leak. The class-independent test draws the class
independently of the inputs; there leak-free accuracy is at chance (0.25) and only the leaky NumPy head scores high.

## Hugging Face model + tuned adapter (2026-12-17)
- hf_littlebit.py: loads Qwen/Qwen2.5-0.5B-Instruct as a plain PyTorch nn.Module (HF_HOME=/workspace/littlebit/hf_cache), wraps q/k/v/o_proj with LittleBitAdapter, and exposes inspect_weights(), inspect_prompt_deltas() (forward hooks) and base_weight_fingerprint() (SHA-256 of all base tensors).
- verify_hf_littlebit.py: first check (zero perturbation at init; an 8-step lr 5e-3 run that learned but collapsed chat replies). Results in hf_littlebit_verify.json.
- tune_hf_littlebit.py: gentle tune (lr 2e-4, warmup + cosine, 60 steps, clip 1.0, govern clamp, |h| <= 0.5, adapter bias frozen) on 12 hand-written calibration examples. Results in hf_littlebit_tune.json; adapter in hf_littlebit_adapter_tuned.pt (not committed).
- catalog_weights_inspect.py: runs 28 failure-catalog probes (read-only from multi-model-verify) base vs tuned with greedy decoding and per-layer activation deltas; write_inspection_report.py builds the markdown report from the JSON.
- multi_ai_bridge.py --backend hf_littlebit: serves /api/chat, /v1/chat/completions and GET /weights; loads hf_littlebit_adapter_tuned.pt by default, zero-init adapter if absent.
- Python deps: torch 2.15.0 (CPU), transformers 5.27.1, safetensors 0.8.0, accelerate 1.16.0, numpy.
- littlebit_torch.py imports original_numpy_spiral.py (a labelled reconstruction of Adam's NumPy script) for the spiral geometry helpers.
