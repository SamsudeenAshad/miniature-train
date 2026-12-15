"""Lineage export tests (FR-013/FR-036 slice)."""

import json
import importlib.util
from pathlib import Path

from ml.data_generator import generate_rows
from ml.features import fit_preprocessing
from ml.lineage import export_lineage
from ml import registry
from ml.training import train_and_evaluate

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_audit = _load("audit", ROOT / "services/control-api/audit.py")
_outbox = _load("outbox", ROOT / "services/control-api/outbox.py")


def test_lineage_export_links_dataset_model_and_action():
    rows = generate_rows(seed=42)
    p = fit_preprocessing(rows)
    report = train_and_evaluate(rows, seed=42, train_mean=p["train_mean"])
    registry.reset()
    model = registry.register(report["artifact_digest"], "run-42", {"family": "demand"})

    _audit.reset()
    _outbox.reset()
    evt = _outbox.publish("runbook.action_requested", "p1", {"action": "scale_up", "target": "svc-a"})
    audit_evt = _audit.append("operator1", "p1", "scale_up", "svc-a", "allow", policy="action-policy-v1")

    bundle = export_lineage(
        dataset={"dataset_id": "demand-synth-v1", "dataset_digest": "ds-42", "seed": 42, "split": "time"},
        model={**model, "provenance_digest": "prov-1"},
        action={"event_id": evt["event_id"], "action": evt["payload"]["action"],
                "target": evt["payload"]["target"], "correlation_id": evt["correlation_id"]},
        audit_events=[audit_evt],
    )

    assert bundle["kind"] == "lineage_export"
    assert bundle["dataset"]["dataset_digest"] == "ds-42"
    assert bundle["model"]["artifact_digest"] == report["artifact_digest"]
    assert bundle["model"]["model_version"] == model["version"]
    assert bundle["action"]["event_id"] == evt["event_id"]
    assert bundle["audit_events"][0]["digest"] == audit_evt["digest"]
    # Exportable JSON artifact.
    dumped = json.dumps(bundle, sort_keys=True)
    loaded = json.loads(dumped)
    assert loaded["bundle_digest"] == bundle["bundle_digest"]


def test_lineage_export_requires_links():
    try:
        export_lineage(dataset={}, model={"artifact_digest": "m"})
    except ValueError as e:
        assert str(e) == "dataset_digest_missing"
    else:
        raise AssertionError("expected ValueError")
    try:
        export_lineage(dataset={"dataset_digest": "d"}, model={})
    except ValueError as e:
        assert str(e) == "model_artifact_digest_missing"
    else:
        raise AssertionError("expected ValueError")
