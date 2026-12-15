"""DoD tracker tests (Step 48, SRS 19.1 slice)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dod_items_present_and_honest():
    doc = (ROOT / "docs/definition-of-done.md").read_text()
    lines = doc.splitlines()
    checked = [line for line in lines if line.startswith("- [x]")]
    unchecked = [line for line in lines if line.startswith("- [ ]")]
    assert len(checked) == 9, checked
    assert len(unchecked) == 4, unchecked
    for phrase in ("Source, config,", "lineage traversable + exportable", "Serving package pinned, trusted, reproducible, schema-compatible",
                   "Failed/missing/stale/low-volume evidence triggers documented gate behavior",
                   "Learned AIOps compared", "Grouping/diagnosis", "No prohibited", "Limitations,", "R1/R2"):
        assert any(phrase in line for line in checked), phrase
    for line in checked:
        assert "`tests/" in line or "`docs/" in line or "`git " in line, line
