# Model integrity and recovery

Recovery status as of 2026-12-10: chest inference verified; full neural brain MRI unavailable.

The four existing Git LFS artifacts were retrieved and `git lfs fsck` passed. The chest checkpoint SHA-256 remains `6af40ad4eefbe4ef2fdf7399b911c4d8983ec6177eea695f81cb283189a5b4aa`. No trained parameters, calibration artifacts or expected brain hashes were changed. The manifest records the original pins plus the checked LFS auxiliary-artifact hashes.

On the reviewed native stack, the ImageNet-initialized and offline-initialized DenseNet architectures strictly loaded the same checkpoint: all 727 parameter/buffer entries and fixed-input logits were exactly equal. Real repository-sample upload, report/case retrieval and model-card retrieval passed native HTTP smoke checks. This is software/inference validation, not a clinical accuracy study.

## Missing exports

| Export | Destination below aura/artifacts |
|---|---|
| brain_mri_multitask.pt | brain/checkpoints/best_brain_model.pt |
| brain_mri_encoder.pt | brain/checkpoints/brain_encoder.pt |
| brain_mri_decoder.pt | brain/checkpoints/brain_decoder.pt |
| brain_mri_embedding_head.pt | brain/checkpoints/brain_embedding_head.pt |

The current main tree contains none of these exports. GitHub reported one branch (main), no releases, and empty path-specific commit histories for all four destinations. This does not prove that weights never existed under other names or in an external account. The user's Windows and WSL backup paths are inaccessible from this remote workspace. Previously reported historical checkpoint sizes and hash mismatches were not freshly inspected.

Without the binaries, their tensor values, architecture compatibility, five-head outputs and calibration compatibility cannot be established. No old model was promoted, renamed to bypass verification, retrained or exported with invented provenance. The auxiliary sequence classifier and embedding indexes do not establish working segmentation.

## Safe interim behavior

Normal serving refuses executable-pickle fallback, including the architecture-metadata path. Hash verification and an actual CPU compatibility load precede an available NeuroMind registration; otherwise the API reports unavailable and registry resolution refuses inference. The console displays this state. Synthetic fixture tests exercise malformed checkpoint rejection and strict keys/shapes; they are not evidence of MRI accuracy.

Next recovery requires authorized access to the actual exports/backups. Preserve their original bytes, compare SHA-256 and tensor contents safely, reproduce architecture and output-head contracts, then validate on appropriately labelled MRI data. A successful load alone is insufficient to approve a historical model. Dataset and derived-artifact redistribution rights remain unresolved and require their own review.
