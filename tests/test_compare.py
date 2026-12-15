"""Frozen baseline-vs-challenger comparison tests (ML-005/DoD slice)."""

from workers.aiops.compare import compare


def test_baseline_compared_on_frozen_holdout():
    a = compare(seed=5, per_family=2)
    b = compare(seed=5, per_family=2)
    assert a["frozen_digest"] == b["frozen_digest"]
    assert a["holdout_episodes"] == 10
    assert a["baseline"]["detector"] == "stat-baseline-1.0"
    assert a["baseline"]["match"]["tp"] == 10
    assert a["challenger"]["detector"] == "iforest-1.0"
    assert a["challenger"]["available"] is False
    assert a["winner"] == "baseline"
    assert a["promoted"] is False
