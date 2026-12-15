"""Handover checks (AT-25, NFR-013 slice)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DOCS = ["docs/overview.md", "docs/operator-guide.md", "docs/acceptance-index.md",
                 "docs/evidence-index.md", "docs/adr/ADR-001-modular-monolith.md",
                 "docs/demo-script.md", "docs/architecture.md", "docs/transfer-record.md",
                 "docs/runbook-add-service.md", "docs/supply-chain.md", "docs/platform-status.md",
                 "docs/change-control.md", "docs/risks.md", "docs/acceptance-decisions.md",
                 "docs/definition-of-done.md", "docs/controller-ownership.md",
                 "docs/restore-runbook.md", "docs/image-tags.md", "docs/platform-requirements.md",
                 "apps/web/SECURITY.md", "CONTRIBUTING.md"]


def test_handover_docs_present():
    missing = [d for d in REQUIRED_DOCS if not (ROOT / d).exists()]
    assert not missing, missing
    cards = list((ROOT / "docs/model-cards").glob("*.md"))
    assert len(cards) >= 2, cards
    adrs = list((ROOT / "docs/adr").glob("ADR-*.md"))
    assert len(adrs) >= 8, adrs
    assert list((ROOT / "docs/releases").glob("v*.md")), "no release notes"
    assert list((ROOT / "infra/migrations").glob("*.sql")), "no migrations"
    guide = (ROOT / "docs/operator-guide.md").read_text()
    for keyword in ("Idempotency-Key", "Location", "X-Subject", "action-policy", "anonymous",
                    "10 KB", "Quotas", "warming"):
        assert keyword in guide, keyword
    import re as _re

    section = guide.split("## ML lifecycle")[1].split("## ")[0]
    nums = [int(m.group(1)) for m in _re.finditer(r"^(\d+)\. ", section, _re.M)]
    assert nums == list(range(1, len(nums) + 1)), nums
    index = (ROOT / "docs/evidence-index.md").read_text()
    for path in ("infra/k8s/", "apps/web/", "docs/releases/", "infra/workflows/",
                 "ml/validate_cli.py", "infra/migrations/", "docs/adr/"):
        assert path in index, path


def test_readme_documents_verification_command():
    readme = (ROOT / "README.md").read_text()
    assert "python -m pytest -q" in readme
    for cmd in ("npm ci", "npm run typecheck", "npm run check", "npm run test:unit",
                "npm run build", "pip_audit"):
        assert cmd in readme, cmd
    for cmd in ("ml.data_generator", "ml.validate_cli", "ml.snapshot_cli"):
        assert cmd in readme, cmd
    assert "docker compose" in readme and "POSTGRES_PASSWORD" in readme
    assert "Local scope" in readme
    import re

    def _ver(f):
        m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\.md", f.name)
        return tuple(int(x) for x in m.groups())

    latest = sorted((ROOT / "docs/releases").glob("v*.md"), key=_ver)[-1].stem
    assert f"Shipped through {latest}" in readme, latest


def test_contributing_names_active_branches():
    doc = (ROOT / "CONTRIBUTING.md").read_text()
    assert "`dev/round2`" in doc
    assert "dev/rolling" not in doc


def test_ci_gates_match_docs():
    wf = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "npm run test:unit --prefix apps/web" in wf
    assert "npm test --prefix apps/web" not in wf
    assert "fetch-depth: 0" in wf and "fetch-tags: true" in wf
    con = (ROOT / "CONTRIBUTING.md").read_text()
    assert "`test:unit`" in con
    assert "`fetch-tags: true`" in con


def test_ci_actions_pinned_current():
    wf = (ROOT / ".github/workflows/ci.yml").read_text()
    for action in ("actions/checkout@v7", "actions/setup-python@v7",
                   "actions/setup-node@v7"):
        assert action in wf, action
    for old in ("actions/checkout@v4", "actions/setup-python@v5",
                "actions/setup-node@v4"):
        assert old not in wf, old
    con = (ROOT / "CONTRIBUTING.md").read_text()
    assert "`actions/checkout@v7`" in con
    assert "`actions/setup-python@v7`" in con
    assert "`actions/setup-node@v7`" in con
