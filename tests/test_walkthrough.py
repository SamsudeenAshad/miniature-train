"""Walkthrough doc test (DoD process-evidence support, not process proof)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_walkthrough_covers_local_setup_verify_and_recording():
    doc = (ROOT / "docs/walkthrough.md").read_text(encoding="utf-8")
    for needle in (
        "Second-contributor walkthrough",
        "python -m pip install -r requirements.txt",
        "npm --prefix apps/web ci",
        "python -m pytest -q",
        "npm audit --prefix apps/web --omit=dev",
        "npm --prefix apps/web run test:unit",
        "npm --prefix apps/web run test:integration",
        "npm --prefix apps/web run test:e2e:ci",
        "npm --prefix apps/web run build",
        "docs/demo-script.md",
        "docs/evidence-index.md",
        "docs/definition-of-done.md",
        "Record pass/fail",
        "DoD box remains unchecked",
    ):
        assert needle in doc, needle
