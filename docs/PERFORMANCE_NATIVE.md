# Native Score-CAM & Windows CPU performance observation

## Prior Linux CPU paired comparison (2026-12-10)
Measured on 2026-12-10 in the remote Linux CPU workspace, not the user's RTX laptop. Both processes used torch 2.15.0+cpu, the same unchanged trained chest checkpoint, aura/sample.jpg decoded by OpenCV, Finding.EFFUSION, four threads and 16 selected channels. Model initialization is outside the timed function. Peak RSS covers the entire process. This is one paired observation, not a statistical latency benchmark.

## Windows laptop CPU measurement (2026-12-13 / .venv)
Measured natively on the user's Windows laptop (`AMD Ryzen 5`, `15.23 GiB` RAM; `NVIDIA GeForce RTX 3050 6GB` present with `Driver 610.91`, **CPU mode forced** via `AURA_DEVICE=cpu`, `OMP_NUM_THREADS=4`, `Python 3.12.10`, `torch 2.15.0+cpu`):

| Stage / Operation | Measured Time | Notes |
|---|---:|---|
| DenseNet-121 `VisionModel` load (`best_model.pt`) | `0.2795 s` | 727 parameters/buffers, strict load, RSS `587.7 MiB` |
| Image preprocessing (`_to_tensor`) | `0.0012 s` | `aura/sample.jpg` -> `(1, 1, 224, 224)` |
| Single forward pass (`logits`, features) | `0.0905 s` | `score_findings()` = `0.0901 s`, all finite |
| Streamed Score-CAM (`max_channels=16`, `batch=8`) | `1.5306 s` | Finite map (`224x224`), peak RSS `635.4 MiB` |
| `Pipeline.__init__` + SQLite `Store` | `0.7447 s` | Classical + quantum artifacts + safety calibration |
| SQLite `save_case` + `get_case` round-trip | `0.0748 s` | Persisted `CASE-UPLOAD-1` cleanly |
| Quantum 8-qubit simulator (`FusionEngine('quantum')`) | `0.1042 s` | Simulator (`default.qubit`), not QPU hardware |
| Live HTTP `POST /v1/studies/upload` (`sample.jpg`, full channels) | `21.5 s` (`native_e2e`) / `23.546 s` (`start_aura.bat`) | Full end-to-end upload, Score-CAM, report, SQLite |

No GPU speedup or RTX 3050 CUDA throughput is claimed from these CPU measurements.

| Metric | Original implementation | Streaming implementation |
|---|---:|---:|
| Function time | 2.172 s | 1.202 s |
| Peak RSS | 1,229,872 KiB | 756,876 KiB |
| Activation channels measured | 16 | 16 |
| Threads | 4 | 4 |

Observed time reduction: 44.7%. Observed peak-memory reduction: 38.5%. Maximum absolute heatmap difference: 0.0. The heatmaps were finite and nonconstant.

The original implementation materialized full-resolution masks for all feature channels before selection and defaulted to a batch of 64. The new implementation streams masks, removes the capture hook before masked forwards and defaults to batches of 8. It retains every channel by default; the 16-channel cap is only this benchmark's controlled configuration. The unchanged full-channel real-backbone integration test also passes.

No GPU measurement, clinical localization score, diagnostic accuracy change or full-channel speed estimate is implied. Reproduce the baseline from base commit cdbd6613cb4268a8f82472e79b8313edc05ada05:aura/services/explain/scorecam.py and compare with the native implementation under the same environment/input. Separate processes are needed for comparable ru_maxrss high-water marks.

Raw observations:

```json
{
  "before": {
    "torch": "2.15.0+cpu",
    "mode": "before",
    "seconds": 2.171841004000271,
    "peak_rss_kib": 1229872,
    "channels": 16,
    "threads": 4
  },
  "after": {
    "torch": "2.15.0+cpu",
    "mode": "after",
    "seconds": 1.2019640770004116,
    "peak_rss_kib": 756876,
    "channels": 16,
    "threads": 4,
    "max_abs_heatmap_difference": 0.0
  }
}
```
