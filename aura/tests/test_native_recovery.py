"""Native serving boundaries. Synthetic checkpoint fixtures are not clinical validation."""
from pathlib import Path
import hashlib
import json
import os

import pytest
import torch

from aura.backend.vision.brain.checkpoint import _load, load_network_checkpoint
from aura.backend.vision.brain.errors import CheckpointError
from aura.backend.vision.brain.config import ModelConfig
from aura.backend.vision.brain.inference import _model_config_from_checkpoint
from aura.backend.engines.neuro.availability import validated_brain_engine


def _write_marker(path):
    Path(path).write_text("unsafe pickle executed")


class ExecutableCheckpoint:
    def __init__(self, path):
        self.path = str(path)

    def __reduce__(self):
        return _write_marker, (self.path,)


@pytest.mark.parametrize("metadata_reader", [False, True])
def test_serving_never_executes_pickle_objects(tmp_path, metadata_reader):
    marker = tmp_path / "executed"
    path = tmp_path / "malicious.pt"
    torch.save({"payload": ExecutableCheckpoint(marker)}, path)
    with pytest.raises(CheckpointError, match="safely"):
        if metadata_reader:
            _model_config_from_checkpoint(path, ModelConfig(), "cpu")
        else:
            _load(path, "cpu")
    assert not marker.exists()


@pytest.mark.parametrize("payload", [[], {}, {"model_state_dict": {}},
    {"model_state_dict": {"weight": "not a tensor"}},
    {"model_state_dict": {"weight": torch.ones(1)}, "meta": []}])
def test_invalid_checkpoint_structures_fail_closed(tmp_path, payload):
    path = tmp_path / "invalid.pt"
    torch.save(payload, path)
    with pytest.raises(CheckpointError):
        _load(path, "cpu")


def test_strict_checkpoint_keys_and_shapes_are_enforced(tmp_path):
    network = torch.nn.Linear(2, 1)
    path = tmp_path / "weights.pt"
    torch.save({"model_state_dict": network.state_dict()}, path)
    load_network_checkpoint(path, torch.nn.Linear(2, 1))
    with pytest.raises(CheckpointError, match="shapes differ"):
        load_network_checkpoint(path, torch.nn.Linear(3, 1))
    torch.save({"model_state_dict": {"weight": network.weight}}, path)
    with pytest.raises(CheckpointError, match="does not match"):
        load_network_checkpoint(path, torch.nn.Linear(2, 1))


def test_missing_and_corrupt_brain_checkpoints_are_unavailable(tmp_path, monkeypatch):
    monkeypatch.delenv("AURA_SKIP_BRAIN", raising=False)
    assert validated_brain_engine(tmp_path / "missing.pt")[0] is None
    corrupt = tmp_path / "corrupt.pt"
    corrupt.write_bytes(b"not a torch checkpoint")
    engine, reason = validated_brain_engine(corrupt)
    assert engine is None and "integrity" in reason


def test_matching_hash_does_not_bypass_safe_model_loading(tmp_path, monkeypatch):
    from aura.common import config
    monkeypatch.setattr(config, "ARTIFACTS", tmp_path)
    monkeypatch.delenv("AURA_SKIP_BRAIN", raising=False)
    path = tmp_path / "bad.pt"
    path.write_bytes(b"malformed but hash-matched fixture")
    manifest = {"artifacts": {"brain/checkpoints/best_brain_model.pt": {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}
    (tmp_path / "model_manifest.json").write_text(json.dumps(manifest))
    engine, reason = validated_brain_engine(path)
    assert engine is None and "safe loading" in reason


def test_unavailable_brain_is_reported_and_cannot_resolve(monkeypatch):
    from aura.backend.engines.neuro import availability
    from aura.backend.engines.neuro.engine import register_neuromind_engine
    from aura.backend.engines.base.registry import EngineRegistry
    from aura.backend.core.shared.errors import EngineNotAvailable
    from aura.backend.core.shared.types import EngineStatus
    monkeypatch.setattr(availability, "validated_brain_engine", lambda: (None, "missing checkpoint"))
    registry = EngineRegistry()
    register_neuromind_engine(None, None, registry=registry)
    assert registry.descriptor_for("neuromind").status == EngineStatus.UNAVAILABLE
    assert registry.descriptors()[0].status == EngineStatus.UNAVAILABLE
    with pytest.raises(EngineNotAvailable):
        registry.resolve("neuromind")


def test_native_runtime_keeps_private_token_and_mutable_state_separate(tmp_path, monkeypatch):
    from deploy.native import configure_runtime
    for key in ("AURA_AUTH_TOKEN", "AURA_DB_PATH", "AURA_SITE_ID", "MPLCONFIGDIR"):
        monkeypatch.delenv(key, raising=False)
    for key in ("AURA_RATE_LIMIT_RPM", "AURA_ALLOW_OPEN_ACCESS", "AURA_ENABLE_DICOM_LISTENER",
                "AURA_ALLOW_FALLBACK_VISION", "OMP_NUM_THREADS", "MPLBACKEND"):
        monkeypatch.setenv(key, os.environ.get(key, ""))
        monkeypatch.delenv(key)
    configure_runtime(tmp_path)
    first = os.environ["AURA_AUTH_TOKEN"]
    assert len(first) == 64
    assert os.environ["AURA_DB_PATH"] == str(tmp_path / "aura.db")
    assert os.environ["AURA_ALLOW_OPEN_ACCESS"] == "0"
    assert os.environ["AURA_ENABLE_DICOM_LISTENER"] == "0"
    monkeypatch.delenv("AURA_AUTH_TOKEN")
    configure_runtime(tmp_path)
    assert os.environ["AURA_AUTH_TOKEN"] == first
    if os.name != "nt":
        assert (tmp_path / "auth-token").stat().st_mode & 0o777 == 0o600


def test_chest_serving_is_offline_and_rejects_partial_state(tmp_path, monkeypatch):
    from aura.ml.vision_cxr.inference import VisionModel
    from aura.ml.vision_cxr.model import DenseNet121CXR
    from aura.common.config import ARTIFACTS
    import torchvision.models._api
    monkeypatch.setattr(torchvision.models._api, "load_state_dict_from_url",
                        lambda *a, **k: pytest.fail("serving attempted a network download"))
    model = VisionModel(str(ARTIFACTS / "best_model.pt"), device="cpu")
    with torch.inference_mode():
        output = model.model(torch.zeros(1, 1, 224, 224))
    assert output.shape == (1, 7) and torch.isfinite(output).all()
    incomplete = tmp_path / "incomplete.pt"
    torch.save({"densenet.classifier.bias": torch.zeros(7)}, incomplete)
    with pytest.raises(RuntimeError, match="Missing key"):
        VisionModel(str(incomplete), device="cpu")


def test_streamed_scorecam_preserves_batch_invariance_and_removes_hooks():
    from types import SimpleNamespace
    import numpy as np
    from aura.services.explain.scorecam import score_cam
    from aura.schemas.clinical import Finding
    torch.manual_seed(17)
    conv = torch.nn.Conv2d(1, 5, 3, padding=1)
    network = torch.nn.Sequential(conv, torch.nn.AdaptiveAvgPool2d(1),
                                  torch.nn.Flatten(), torch.nn.Linear(5, 1)).eval()
    backbone = SimpleNamespace(model=network, cam_layer=conv,
        _finding_index={Finding.EFFUSION: 0},
        _to_tensor=lambda image: torch.from_numpy(image)[None, None],
        _pathology_logits=network)
    image = np.arange(64, dtype=np.float32).reshape(8, 8) / 64
    one = score_cam(backbone, image, Finding.EFFUSION, batch=1, out_size=8)
    three = score_cam(backbone, image, Finding.EFFUSION, batch=3, out_size=8)
    assert np.allclose(one, three, atol=1e-6)
    assert not conv._forward_hooks


def test_native_start_rejects_unreviewed_torch_versions(monkeypatch):
    from deploy import native
    monkeypatch.setattr(native, "version", lambda package: "2.5.1")
    with pytest.raises(RuntimeError, match="reviewed torch==2.15.0"):
        native.require_serving_stack()


def test_safe_extract_zip_rejects_traversal_and_bounds_size(tmp_path):
    import zipfile
    from aura.backend.foundation.mri.io.archive import UnsafeArchiveError, safe_extract_zip

    evil = tmp_path / "traversal.zip"
    with zipfile.ZipFile(evil, "w") as zf:
        zf.writestr("../../outside.txt", "escape")
    with pytest.raises(UnsafeArchiveError, match="traversal"):
        safe_extract_zip(evil, tmp_path / "dest")

    large = tmp_path / "bomb.zip"
    with zipfile.ZipFile(large, "w") as zf:
        zf.writestr("big.bin", b"A" * 4096)
    with pytest.raises(UnsafeArchiveError, match="limit"):
        safe_extract_zip(large, tmp_path / "dest2", max_total_bytes=1024)

    ok = tmp_path / "ok.zip"
    with zipfile.ZipFile(ok, "w") as zf:
        zf.writestr("nested/slice.dcm", b"ok")
    extracted = safe_extract_zip(ok, tmp_path / "dest3")
    assert len(extracted) == 1 and extracted[0].read_bytes() == b"ok"


def test_brain_inference_and_gzip_guard_respect_bounds(tmp_path, monkeypatch):
    import gzip
    from aura.gateway.security import _decompress_gzip_bounded
    from aura.backend.vision.brain.inference import BrainVisionEngine
    from aura.backend.vision.brain.errors import CheckpointError

    gz_bytes = gzip.compress(b"B" * 2048)
    with pytest.raises(ValueError, match="exceeds decompressed limit"):
        _decompress_gzip_bounded(gz_bytes, max_bytes=512)
    assert len(_decompress_gzip_bounded(gz_bytes, max_bytes=4096)) == 2048

    # BrainVisionEngine.load honors AURA_DEVICE=cpu even if cuda is reported available
    monkeypatch.setenv("AURA_DEVICE", "cpu")
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    bad = tmp_path / "bad_brain.pt"
    torch.save({"invalid": 1}, bad)
    seen = {}

    def fake_cfg(path, fallback, device):
        seen["device"] = device
        raise CheckpointError("stop after device check")

    import aura.backend.vision.brain.inference as brain_inf
    monkeypatch.setattr(brain_inf, "_model_config_from_checkpoint", fake_cfg)
    with pytest.raises(CheckpointError, match="stop after device check"):
        BrainVisionEngine.load(checkpoint=bad)
    assert seen["device"] == "cpu"


def test_gateway_model_card_never_uses_unsafe_torch_load(monkeypatch):
    from fastapi.testclient import TestClient
    import aura.gateway.app as gateway_app

    calls = []
    real_load = torch.load

    def spy_load(*args, **kwargs):
        calls.append(kwargs.get("weights_only"))
        return real_load(*args, **kwargs)

    monkeypatch.setattr(torch, "load", spy_load)
    with TestClient(gateway_app.app) as client:
        resp = client.get("/v1/model-card")
    assert resp.status_code == 200
    assert all(w is True for w in calls), f"unsafe torch.load weights_only values: {calls}"
