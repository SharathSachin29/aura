# Model integrity and recovery

Recovery status as of 2026-12-11: chest inference verified on Windows native CPU (`Python 3.12.10`, `torch 2.15.0+cpu`); full neural brain MRI remains unavailable.

The four existing Git LFS artifacts passed `git lfs fsck`. The chest checkpoint SHA-256 remains `6af40ad4eefbe4ef2fdf7399b911c4d8983ec6177eea695f81cb283189a5b4aa`. No trained parameters, calibration artifacts or expected brain hashes were changed. `aura/artifacts/model_manifest.json` records the original pins plus the checked LFS auxiliary-artifact hashes.

On the reviewed native stack (verified on both Linux CPU in the prior pass and Windows Python 3.12.10 CPU here), the ImageNet-initialized and `pretrained=False` DenseNet-121 architectures strictly loaded the same checkpoint: all 727 parameter/buffer entries and fixed-input logits on `aura/sample.jpg` were tensor-for-tensor equal (`pretrained_false_vs_true_tensors_equal: true`, `pretrained_false_vs_true_logits_equal: true`). Real repository-sample upload, case persistence, report generation, model-card retrieval and cookie-session HTTP checks passed natively on Windows. This is software/inference validation, not a clinical accuracy study.

## Missing exports & forensic inspection of Windows backups

| Export | Destination below `aura/artifacts` | Expected SHA-256 | Local Backup / Archive Findings |
|---|---|---|---|
| `brain_mri_multitask.pt` | `brain/checkpoints/best_brain_model.pt` | `732ff9b5afdd09f7db58a6f04b1981087560608fe33b2b5d94f9eff1b2cfc958` | Absent; only historical `v1_broken_quality_head` (`ff986fe6...`, 90,437,231 B) found |
| `brain_mri_encoder.pt` | `brain/checkpoints/brain_encoder.pt` | `80659cae150ebadff8792040f487dcb585e669f7392e0420cda7b471b5488479` | Absent; historical v1 (`42814e8b...`, 25,499,373 B) mismatch |
| `brain_mri_decoder.pt` | `brain/checkpoints/brain_decoder.pt` | `ec01e35bd388cfa591f3e0dd79f60ae256b3d6f048321912370adb9ba8f9c988` | Absent; historical v1 (`985f4246...`, 18,433,441 B) mismatch |
| `brain_mri_embedding_head.pt` | `brain/checkpoints/brain_embedding_head.pt` | `ee65d7abf4b98d01acd1df204cfaf4afdb9196b7e659d8f1b19c4899fc3b8278` | Absent; historical v1 (`ac6ac417...`, 476,181 B) mismatch |

All local Windows backups (`Desktop\rit\presented\AURA-main`, `Desktop\rit\final draft`, `Desktop\rit\one last`, `C:\Users\SHARATH SACHIN S\aura`), five `Downloads\*aura*.zip` archives, OneDrive/Documents, and WSL workspace directories were searched. None contained the `732ff9b5...` export bundle or matching component hashes.

Safe (`weights_only=True`) inspection of the historical backup in `Desktop\rit\presented\AURA-main\aura\artifacts\brain\checkpoints\` and `C:\Users\SHARATH SACHIN S\aura\aura\artifacts\brain\v1_broken_quality_head\checkpoints\` confirmed:
- Metadata: `run_name = "brain_vision_v1"`, `brain_vision_version = "1.0.0"`, `epoch = 21`, `created_at = "2026-07-23T08:35:31Z"`, `monitor = "composite_dice_mean"`, `monitor_value = 0.87621`, `stage_channels = [32, 64, 128, 256, 320]`, 5 heads (`segmentation`, `presence`, `size`, `quality`, `embedding`), `178` tensors in `model_state_dict` / `ema_state_dict` (`encoder.stem.stems.*`, `decoder.*`, `presence_head.*`, `size_head.*`, `quality_head.*`, `embedding_head.*`, `segmentation_head.*`).
- Embedded `metrics["quality"]["diagnostics"]` records a collapsed quality head across 7,407 validation slices (`mean_predicted_clean = 0.77129`, `mean_predicted_degraded = 0.76957`, `separation = 0.00173`, `pearson_r = 0.09703`).

Per project rules, these mismatched historical files were **preserved unmodified and NOT promoted** and expected hashes were **NOT changed**. Full neural brain segmentation remains explicitly unavailable, and the auxiliary `.npz`/`.joblib` embedding artifacts are not substitutes for validated neural segmentation.

## Safe interim behavior

Normal serving refuses executable-pickle fallback everywhere (chest inference, brain metadata/network loading, and `/v1/model-card`). Hash verification and an actual CPU compatibility load precede any available NeuroMind registration; otherwise `/v1/engines` reports `neuromind: unavailable` and registry resolution raises `EngineNotAvailable`. Next recovery requires locating the external `model_export/` release matching the manifest hashes and validating on authorized labelled MRI volumes.
