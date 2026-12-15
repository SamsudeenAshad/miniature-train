"""Lineage export (dataset -> model -> action) (FR-013 slice).

Builds a JSON-serializable lineage bundle so dataset/model/action links can be
traversed and exported for audit. This is a local evidence artifact, not a
cluster end-to-end pipeline proof.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def export_lineage(
    *,
    dataset: dict,
    model: dict,
    action: dict | None = None,
    audit_events: list[dict] | None = None,
) -> dict:
    """Return a traversable, exportable lineage bundle.

    Required links:
    - dataset.dataset_digest (or digest) identifies the data input
    - model.artifact_digest / model.version identify the model
    - action/audit records (when present) link incident/runbook action
    """
    ds_digest = dataset.get("dataset_digest") or dataset.get("digest") or dataset.get("snapshot_digest")
    model_digest = model.get("artifact_digest")
    if not ds_digest:
        raise ValueError("dataset_digest_missing")
    if not model_digest:
        raise ValueError("model_artifact_digest_missing")

    bundle = {
        "schema_version": "1.0",
        "kind": "lineage_export",
        "dataset": {
            "dataset_digest": ds_digest,
            "dataset_id": dataset.get("dataset_id") or dataset.get("name"),
            "split": dataset.get("split"),
            "seed": dataset.get("seed"),
            "manifest_digest": dataset.get("manifest_digest"),
        },
        "model": {
            "model_version": model.get("version") or model.get("model_version"),
            "artifact_digest": model_digest,
            "run_id": model.get("run_id"),
            "provenance_digest": model.get("provenance_digest"),
            "model_card_digest": model.get("model_card_digest"),
        },
        "action": action,
        "audit_events": audit_events or [],
    }
    bundle["bundle_digest"] = _digest(bundle)
    # JSON round-trip proves exportability.
    json.dumps(bundle, sort_keys=True, default=str)
    return bundle
