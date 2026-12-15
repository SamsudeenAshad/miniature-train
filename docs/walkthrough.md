# Second-contributor walkthrough (local, pilot)

Purpose: a second contributor can follow this checklist using docs alone. This is a
process checklist; the DoD box remains unchecked until an actual second-contributor
run is recorded.

## Prereqs
- Python 3.13 (`py -3.13` or `python`) and Node/npm available.
- No cluster or Docker required for the local evidence path.

## Local setup
1. Clone the repo and enter it.
2. Install Python deps: `python -m pip install -r requirements.txt`
3. Install web deps: `npm --prefix apps/web ci`

## Verify (must be green before merge)
4. `python -m pytest -q`
5. `python -m pip_audit -r requirements.txt` (or review CI-installed pinned version)
6. `npm audit --prefix apps/web --omit=dev`
7. `npm --prefix apps/web run test:unit`
8. `npm --prefix apps/web run test:integration`
9. `npm --prefix apps/web run test:e2e:ci`
10. `npm --prefix apps/web run build`

## Demo / evidence to inspect
11. Read `docs/demo-script.md` and run the local-safe checks it references.
12. Inspect evidence: `docs/evidence-index.md`, `docs/definition-of-done.md`, `docs/platform-status.md`.
13. Confirm limitations are explicit (no cluster claims without cluster proof).

## Record outcome
- Record pass/fail, tester name, date, and any doc gaps in an issue/PR note.
- If a step fails, do not mark the DoD walkthrough box; fix docs or code first.
