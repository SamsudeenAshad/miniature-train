"""Release workflow tests (Step 376). GitHub Release publishing from version tags."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github/workflows/release.yml"


def _wf():
    data = yaml.safe_load(WF.read_text())
    # PyYAML parses the bare `on` key as boolean True.
    return data, data.get("on", data.get(True))


def test_triggers_permissions_and_actions():
    wf, on = _wf()
    assert on["push"]["branches"] == ["main"]
    assert "docs/releases/**" in on["push"]["paths"]
    assert ".github/workflows/release.yml" in on["push"]["paths"]
    assert "workflow_dispatch" in on
    assert on["workflow_dispatch"]["inputs"]["tag"]["required"] is True
    assert wf["permissions"] == {"contents": "write"}

    steps = wf["jobs"]["publish"]["steps"]
    actions = [s["uses"] for s in steps if "uses" in s]
    assert actions == ["actions/checkout@v7"]
    checkout = next(s for s in steps if s.get("uses") == "actions/checkout@v7")
    assert checkout["with"]["fetch-depth"] == 0
    assert checkout["with"]["fetch-tags"] is True


def test_publishes_release_from_committed_notes_and_is_idempotent():
    text = WF.read_text()
    assert "gh release create" in text
    assert "--notes-file" in text
    assert "--verify-tag" in text
    assert "docs/releases/${tag}.md" in text
    assert "gh release view" in text
    assert "already exists" in text
    assert "v[0-9]+" in text
    assert "GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}" in text


def test_existing_release_workflow_wired_into_docs():
    evidence = (ROOT / "docs/evidence-index.md").read_text()
    assert ".github/workflows/release.yml" in evidence
    notes = (ROOT / "docs/releases/v0.29.0.md").read_text()
    assert ".github/workflows/release.yml" in notes
