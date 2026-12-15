# Definition of done tracker (SRS 19.1)

Check only when evidence is linked. Unchecked = future obligation, not done.
Nine boxes are checked where CI evidence is linked; the rest stay open by design.

- [ ] FR/NFR/ML behavior implemented with linked verification evidence — partial: AT-21 perf profiles deferred to a cluster (`docs/acceptance-index.md`).
- [x] Source, config, schemas, cards, manifests version-controlled — `git ls-files`, `docs/evidence-index.md`, `tests/test_repo_layout.py`, `tests/test_k8s.py`.
- [x] Dataset-to-model and incident-to-action lineage traversable + exportable — `tests/test_provenance.py`, `tests/test_outbox.py`, `tests/test_governance.py`, `tests/test_lineage.py` (`ml/lineage.py` exports JSON bundle linking dataset digest, model version/artifact/provenance, action, and audit); live cluster end-to-end pipeline not demonstrated.
- [x] Serving package pinned, trusted, reproducible, schema-compatible — pins/schema in `tests/test_image_tags.py`, `tests/test_openapi_parity.py`, `tests/test_prediction_schema.py`; artifact trust exercised outside gates in serving load path `ml/artifacts.py` (`load_verified_model`) + `services/inference/app/main.py`, tested in `tests/test_tuning.py` (local signature convention; no external PKI).
- [x] Failed/missing/stale/low-volume evidence triggers documented gate behavior — training gates fail closed on missing/low-volume (`tests/test_training.py`, `policies/gates.yaml`); drift/retraining block missing/stale/insufficient evidence (`tests/test_observability.py`, `workers/aiops/drift.py`); telemetry inhibits on loss/stale (`tests/test_observability.py`). Not every possible gate path exhaustively enumerated.
- [x] Learned AIOps compared with deterministic baseline on frozen holdout — frozen harness `tests/test_harness.py`, scoring `tests/test_benchmark.py`, comparison `tests/test_compare.py` (`workers/aiops/compare.py`); challenger unavailable in CI (no sklearn), baseline retained, not promoted.
- [x] Grouping/diagnosis retain evidence and acknowledge uncertainty — AT-14 in `docs/acceptance-index.md`; `tests/test_aiops.py` (evidence, limitation, abstention).
- [x] No prohibited runbook executes; duplicate/stale-worker tests pass — AT-16/17; `tests/test_recovery.py`, `tests/test_runbook_parity.py`.
- [ ] Rollback restores behavior and reconciles desired state — `tests/test_rollout.py`, AT-08/10; cluster proof pending.
- [ ] Timed restore checked against digests — `tests/test_backup.py`, AT-20; timed cluster restore pending.
- [x] Limitations, failed targets, pending SLO, exceptions visible — `docs/platform-status.md`, `docs/acceptance-decisions.md`, `docs/risks.md`; `tests/test_platform_status.py`.
- [ ] Second contributor repeats setup + demo from docs alone — `docs/operator-guide.md`, `docs/demo-script.md`, `docs/walkthrough.md` (`tests/test_walkthrough.py` pins the checklist); actual second-contributor run not recorded.
- [x] R1/R2 pilot acceptance recorded; R3 tracked separately — `docs/acceptance-decisions.md`; `tests/test_acceptance.py`.
