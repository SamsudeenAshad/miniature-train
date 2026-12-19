# Release evidence index (WBS 1.4/11.1)

Maintained per release. Current baseline: v0.29.0 (artifact trust, lineage, GHCR images).

- Git: `git log --format='%H %an %s'` — all steps by `samsudeenashad`, no co-author trailers.
- Contracts: `packages/contracts/openapi-v1.yaml`, `inference-openapi.yaml`, `events/`, `schemas/`.
- Data: `ml/data_generator.py` (`demand-gen-0.1.0`, seed 42, 20160 rows), manifests via `ml/snapshot.py`; entry points `ml/validate_cli.py`, `ml/snapshot_cli.py`; schema chain `infra/migrations/` 001–010.
- Training: `ml/training.py` + `ml/tuning.py` + `ml/cards.py`; gates in `policies/gates.yaml`; runner `workers/training/runner.py`; DAG `infra/workflows/training-dag.yaml`.
- Serving: `services/inference/app/main.py`, `services/control-api/app/main.py`, rollout `infra/k8s/rollout.yaml`, `virtualservice.yaml`, stable/canary services.
- Console: `apps/web/` (React+Vite, `nginx.conf`, `public/config.json`); image + deploy + proxy.
- AIOps: `workers/aiops/` (telemetry, drift, detect, correlate, benchmark, capacity, topology, harness, iforest).
- Recovery: `workers/executor/recovery.py`; policy `policies/quotas.yaml`, `policies/runbooks/`; executor RBAC.
- Governance: `services/control-api/` (authz, audit, security, contracts, notify, incidents, outbox, canary, rollout, release); change-control, risks, acceptance decisions, DoD tracker.
- Decisions: `docs/adr/` ADR-01..08 with pack summary in `docs/architecture.md`.
- Infra: `infra/k8s/` (fleet), `infra/telemetry/` (collector, rules, alertmanager, dashboard, monitors), `infra/docker/` (pinned images), `restore.py`, `retention.py`, `health.py`, `image_digests.py` (GHCR digest resolve/pin + live check).
- Registry: `.github/workflows/release-images.yml` builds every `infra/docker/*.Dockerfile` on `v*.*.*` tag push and pushes `ghcr.io/samsudeenashad/miniature-train/<component>:<tag>` (`backup`, `console`, `control-api`, `executor`, `inference`, `training`); `v0.29.0` images published (run 50477105522 success) and first-party manifests pin tag+digest (`infra/image_digests.py --check` exit 0).
- Verification: `python -m pytest -q` (NFR-013) + `npm run check`/`build`; acceptance map `docs/acceptance-index.md`; status `docs/platform-status.md`.
- Releases: notes in `docs/releases/`, tags `v0.1.0` onward; images advance per tag; `.github/workflows/release.yml` publishes the GitHub Release from the tag and its notes file (idempotent; existing releases skipped).
