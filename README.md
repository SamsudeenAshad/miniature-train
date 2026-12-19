# miniature-train

An integrated MLOps and AIOps platform for reproducible machine learning, observable services, and controlled incident recovery.

Spec: `docs/overview.md` (baseline MT-SRS-WBS-001 v1.0, R1/R2 scope; R3 optional).
Name is the software project name; railway/train control is out of scope.

## Repository layout (SRS 13.5)

- `apps/web/` — console application and UI checks
- `services/control-api/` — authorization, project, lifecycle, incident, action APIs
- `services/inference/` — prediction contract and packaged model loading
- `workers/training/` — trusted template runner and Argo adapter
- `workers/aiops/` — feature aggregation, detection, grouping, ranking
- `workers/executor/` — fenced runbook execution and verification
- `packages/contracts/` — OpenAPI, JSON schemas, events, shared identifiers
- `ml/` — DVC definitions, feature logic, model templates, evaluation scripts
- `infra/` — Compose, Helm, GitOps, telemetry, network, secret-reference config
- `policies/` — versioned gates, quotas, environment policies, runbooks
- `tests/` — contract, integration, security, workload, fault scenarios
- `docs/` — SRS/WBS, architecture decisions, model cards, reports, runbooks, handover

## Quickstart

Requires Python 3.13 (CPU-only, no GPU) and Node 22 for the console.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pip install pip-audit==2.10.1
python -m pytest -q
python -m pip_audit -r requirements.txt
python -m ml.data_generator --seed 42 --out data/demand.csv --manifest data/manifest.json
python -m ml.validate_cli --in data/demand.csv --out data/validation.report.json
python -m ml.snapshot_cli --in data/demand.csv --out data/snapshot
```

```powershell
cd apps/web
npm ci
npm run typecheck
npm run check
npm run test:unit
npm run build
```

Verification (NFR-013): `python -m pytest -q` plus the five web commands above
must pass on a fresh checkout.

## Local stack (needs Docker)

```powershell
$env:POSTGRES_PASSWORD = "dev-only-secret"
docker compose -f infra/docker-compose.yml up --build
# console http://localhost:8080, control API http://localhost:8000
```

Local scope: database, both APIs, and console. Telemetry, delivery, and
workflows run on the cluster profiles, not in compose.

## Release images (GHCR)

Pushing a version tag (`v*.*.*`) runs `.github/workflows/release-images.yml`,
which builds every `infra/docker/*.Dockerfile` and publishes to GitHub Container
Registry. Images can also be built with **Actions → release-images → Run
workflow** while selecting the version tag as the ref.

| Component | Image |
|-----------|-------|
| backup | `ghcr.io/samsudeenashad/miniature-train/backup:v0.29.0` |
| console | `ghcr.io/samsudeenashad/miniature-train/console:v0.29.0` |
| control-api | `ghcr.io/samsudeenashad/miniature-train/control-api:v0.29.0` |
| executor | `ghcr.io/samsudeenashad/miniature-train/executor:v0.29.0` |
| inference | `ghcr.io/samsudeenashad/miniature-train/inference:v0.29.0` |
| training | `ghcr.io/samsudeenashad/miniature-train/training:v0.29.0` |

Registry page: https://github.com/SamsudeenAshad/miniature-train/pkgs/container/miniature-train%2Fcontrol-api
(swap `control-api` for any component). Packages are created by the workflow;
this local environment has no container runtime.

## Status

Shipped through v0.29.0: reproducible data → training → registry → HTTP services
→ canary delivery → AIOps → governed recovery, with manifests, console, and
fleet-wide contract tests. See `docs/releases/` for per-release notes and
`docs/platform-status.md` for what is proven vs pending a cluster.
