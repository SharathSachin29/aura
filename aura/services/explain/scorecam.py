"""Score-CAM — gradient-free class-activation mapping for the CNN backbone.

Why this exists
---------------
Grad-CAM / Grad-CAM++ weight each activation channel by its *gradient*. Score-CAM
(Wang et al., CVPR-W 2020) instead weights each channel by the **actual change in
the target score** when the input is masked by that channel's (upsampled) activation
map. It needs no gradients — only forward passes — so it is robust to gradient
saturation and gives smoother, often better-localized maps. It complements the
gradient methods already in ``methods.py``.

The map is normalized to [0,1] on the display grid so the console/overlays consume
it unchanged. torch is imported lazily; nothing here runs without a CNN backbone.
"""
from __future__ import annotations

import numpy as np

from aura.schemas.clinical import Finding
from .methods import _resize01, _target_index


def score_cam(backbone, img: np.ndarray, finding: Finding,
              batch: int = 8, max_channels: int | None = None,
              out_size: int = 64) -> np.ndarray:
    """Score-CAM heatmap for one finding.

    Parameters
    ----------
    batch        : masked inputs are forwarded in mini-batches (GPU-friendly).
    max_channels : cap the number of activation channels scored (top-activation
                   channels first) to bound cost on very wide feature maps; None
                   uses every channel.
    """
    import torch
    import torch.nn.functional as F

    idx = _target_index(backbone, finding)
    if idx is None:
        return np.zeros((out_size, out_size), dtype=float)

    model = backbone.model
    acts: dict[str, torch.Tensor] = {}

    def fwd_hook(_m, _i, o):
        acts["v"] = o.detach()

    h = backbone.cam_layer.register_forward_hook(fwd_hook)
    try:
        if batch < 1:
            raise ValueError("Score-CAM batch must be positive")
        with torch.inference_mode():
            x = backbone._to_tensor(img)               # (1,C_in,224,224)
            base_logits = backbone._pathology_logits(x)
            A = acts.pop("v")[0]                        # (C,h,w)
            h.remove()  # masked forwards must not retain another feature batch
            C, Hf, Wf = A.shape
            H, W = x.shape[-2], x.shape[-1]

            # Preserve the existing optional channel selection, computing energy
            # in chunks instead of materializing all 1024 full-resolution masks.
            if max_channels is not None and C > max_channels:
                energy = torch.cat([
                    F.interpolate(A[start:start + batch][None], size=(H, W),
                                  mode="bilinear", align_corners=False)[0].flatten(1).sum(1)
                    for start in range(0, C, batch)
                ])
                keep = torch.topk(energy, max_channels).indices
                A = A[keep]
                C = A.shape[0]

            base_score = torch.sigmoid(base_logits[0, idx])
            weights = torch.zeros(C, device=x.device)
            for start in range(0, C, batch):
                masks = F.interpolate(A[start:start + batch][None], size=(H, W),
                                      mode="bilinear", align_corners=False)[0]
                flat = masks.flatten(1)
                mn = flat.min(1, keepdim=True).values
                mx = flat.max(1, keepdim=True).values
                mb = ((flat - mn) / (mx - mn + 1e-9)).view(-1, 1, H, W)
                masked = x * mb                                # broadcast over channels
                logits = backbone._pathology_logits(masked)    # (b,n_findings)
                s = torch.sigmoid(logits[:, idx])
                # Score-CAM increment: channel importance = target activation drop-in.
                weights[start:start + batch] = torch.relu(s - 0.0)
            weights = weights * base_score / (base_score + 1e-9)

            cam = torch.relu((weights[:, None, None] * A).sum(0)).cpu().numpy()
    finally:
        h.remove()

    return _resize01(cam, out_size)
