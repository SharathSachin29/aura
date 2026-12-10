# Native Score-CAM performance observation

Measured on 2026-12-10 in the remote Linux CPU workspace, not the user's RTX laptop. Both processes used torch 2.15.0+cpu, the same unchanged trained chest checkpoint, aura/sample.jpg decoded by OpenCV, Finding.EFFUSION, four threads and 16 selected channels. Model initialization is outside the timed function. Peak RSS covers the entire process. This is one paired observation, not a statistical latency benchmark.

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
