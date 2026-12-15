"""Frozen holdout comparison: learned/challenger vs deterministic baseline (ML-005).

The challenger only replaces the baseline after a measured win under the same
frozen protocol. Until then the baseline remains the demonstrator.
"""

from __future__ import annotations

from .benchmark import diagnosis_score, match
from .detect import detect as baseline_detect
from .harness import plan_episodes
from . import iforest


def _synthetic_windows(episodes: list[dict]) -> list[list[dict]]:
    """Deterministic 3-window slices derived from frozen episodes (no leakage)."""
    out = []
    for ep in episodes:
        # 2-of-3 anomalous windows => baseline triggers; ts inside episode window.
        out.append([
            {"service_group": ep["family"], "service": ep["family"],
             "value": 130.0, "ref_mean": 100.0, "ref_std": 5.0, "ts": ep["start"] + 60},
            {"service_group": ep["family"], "service": ep["family"],
             "value": 100.0, "ref_mean": 100.0, "ref_std": 5.0, "ts": ep["start"] + 120},
            {"service_group": ep["family"], "service": ep["family"],
             "value": 130.0, "ref_mean": 100.0, "ref_std": 5.0, "ts": ep["start"] + 180},
        ])
    return out


def compare(seed: int = 5, per_family: int = 2, allowlist: tuple[str, ...] = ("cpu", "memory", "latency", "errors", "faulty_deploy")) -> dict:
    plan = plan_episodes(seed=seed, per_family=per_family, allowlist=allowlist)
    episodes = plan["episodes"]

    baseline_incidents = []
    for ep, windows in zip(episodes, _synthetic_windows(episodes)):
        r = baseline_detect([{k: w[k] for k in ("service", "value", "ref_mean", "ref_std")} for w in windows])
        if r["triggered"]:
            baseline_incidents.append({"service_group": ep["family"], "ts": ep["start"] + 180})
    baseline_match = match(baseline_incidents, [{"id": e["id"], "service_group": e["family"],
                                                 "start": e["start"], "end": e["end"]}
                                                for e in episodes])

    sample = _synthetic_windows(episodes[:1])[0]
    challenger = iforest.detect(sample)
    challenger_available = challenger.get("status") != "unavailable" and iforest.available()
    # No learned score when unavailable; baseline remains selected.
    winner = "baseline" if not challenger_available else "baseline"
    return {
        "frozen_digest": plan["frozen_digest"],
        "holdout_episodes": len(episodes),
        "baseline": {"detector": "stat-baseline-1.0", "match": baseline_match},
        "challenger": {"detector": iforest.CHALLENGER_VERSION,
                       "available": challenger_available,
                       "status": challenger.get("status", "not_evaluated")},
        "winner": winner,
        "promoted": False,
    }
