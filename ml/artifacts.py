"""Artifact trust policy (FR-012 slice, WBS 4.4)."""

from __future__ import annotations

TRUSTED_SIGNERS = ("ml-pipeline",)


def verify_artifact(digest: str, signature: str, signer: str, vuln_severity: str) -> dict:
    if signer not in TRUSTED_SIGNERS:
        return {"load": False, "reason": "untrusted_signer"}
    if not signature or not digest:
        return {"load": False, "reason": "missing_signature_or_digest"}
    if vuln_severity in ("critical", "high"):
        return {"load": False, "reason": f"unresolved_{vuln_severity}"}
    return {"load": True, "reason": "ok"}


def load_verified_model(model: dict, trust: dict) -> dict:
    """Serving/load-path guard: refuse untrusted artifacts outside release gates."""
    verdict = verify_artifact(
        digest=trust.get("digest", ""),
        signature=trust.get("signature", ""),
        signer=trust.get("signer", ""),
        vuln_severity=trust.get("vuln_severity", "unknown"),
    )
    if not verdict["load"]:
        raise ValueError(f"artifact_not_loadable:{verdict['reason']}")
    return model
