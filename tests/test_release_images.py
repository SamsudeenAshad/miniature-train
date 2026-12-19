"""Release image workflow tests (Step 369). GHCR publishing on version tags."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github/workflows/release-images.yml"


def _wf():
    data = yaml.safe_load(WF.read_text())
    # PyYAML parses the bare `on` key as boolean True.
    return data, data.get("on", data.get(True))


def test_trigger_scope_and_permissions():
    wf, on = _wf()
    assert on["push"]["tags"] == ["v*.*.*"]
    assert "workflow_dispatch" in on
    assert wf["permissions"] == {"contents": "read", "packages": "write"}


def test_matrix_covers_every_dockerfile():
    wf, _ = _wf()
    include = wf["jobs"]["publish"]["strategy"]["matrix"]["include"]
    on_disk = {
        str(p.relative_to(ROOT)).replace("\\", "/")
        for p in (ROOT / "infra/docker").glob("*.Dockerfile")
    }
    listed = {entry["dockerfile"] for entry in include}
    assert listed == on_disk
    names = {entry["name"] for entry in include}
    assert names == {"backup", "console", "control-api", "executor", "inference", "training"}


def test_publishes_versioned_ghcr_tags_only():
    text = WF.read_text()
    assert "ghcr.io/" in text
    assert "miniature-train/${{ matrix.name }}" in text
    assert "docker build" in text and "docker push" in text
    assert "docker login ghcr.io" in text
    assert "GITHUB_REF_NAME" in text and "v[0-9]+" in text
    assert ":latest" not in text
    assert "actions/checkout@v7" in text
    assert "packages: write" in text
    assert "for attempt in 1 2 3" in text
    assert "::error title=release-images" in text


def test_registry_evidence_indexed():
    evidence = (ROOT / "docs/evidence-index.md").read_text()
    assert ".github/workflows/release-images.yml" in evidence
    assert "infra/image_digests.py" in evidence
    assert "v0.29.0" in evidence
    status = (ROOT / "docs/platform-status.md").read_text()
    assert "release-images" in status and "GHCR" in status


def test_workflow_yaml_parses_and_no_floating_actions():
    wf, _ = _wf()
    steps = wf["jobs"]["publish"]["steps"]
    actions = [s["uses"] for s in steps if "uses" in s]
    assert actions == ["actions/checkout@v7"]
    for step in steps:
        if "run" in step:
            assert not re.search(r"docker\s+push\s+\S*:latest", step["run"])
