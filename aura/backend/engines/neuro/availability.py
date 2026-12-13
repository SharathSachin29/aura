"""Validate the deployed brain checkpoint before advertising neural inference."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


def validated_brain_engine(checkpoint: Path | None = None):
    """Return a safely loaded CPU engine, or a public unavailability reason.

    Checking a name on disk is insufficient. The manifest establishes integrity;
    the serving loader checks architecture, keys and shapes. Keep the verified
    network on CPU so optional MRI does not reserve the chest model's GPU memory.
    """
    if os.environ.get("AURA_SKIP_BRAIN", "0") == "1":
        return None, "disabled by AURA_SKIP_BRAIN"
    from aura.common.config import ARTIFACTS

    path = Path(checkpoint or ARTIFACTS / "brain/checkpoints/best_brain_model.pt")
    if not path.is_file():
        return None, "validated brain checkpoint is missing"
    try:
        manifest = json.loads((Path(ARTIFACTS) / "model_manifest.json").read_text())
        expected = manifest["artifacts"]["brain/checkpoints/best_brain_model.pt"]["sha256"]
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            return None, "brain checkpoint integrity verification failed"
        from aura.backend.vision.brain.inference import BrainVisionEngine

        return BrainVisionEngine.load(checkpoint=path, device="cpu"), ""
    except Exception:
        # Do not expose filesystem paths or checkpoint metadata to API callers.
        return None, "brain checkpoint compatibility or safe loading verification failed"
