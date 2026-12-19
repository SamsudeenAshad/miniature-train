# Image tag policy

- Every container image is pinned: no `:latest`, no floating tags.
- `ghcr.io/samsudeenashad/miniature-train/*` images advance one release at a time,
  all together, in a single bump commit (uniformity enforced by
  `test_first_party_tags_uniform`).
- Third-party images pin full upstream versions (e.g. `postgres:16.4`).
- GHCR publishing: `.github/workflows/release-images.yml` builds all
  `infra/docker/*.Dockerfile` and pushes
  `ghcr.io/samsudeenashad/miniature-train/<component>:<version>` on version-tag
  pushes (components: backup, console, control-api, executor, inference,
  training). Only version-tag refs are accepted; no floating tags are pushed.
- First-party deployment manifests pin immutable tag+digest references
  (`ghcr.io/samsudeenashad/miniature-train/<component>:vX.Y.Z@sha256:<digest>`),
  recorded from the GHCR release-images build; an image rebuild is a new digest
  and therefore a new bump commit.
- Digest refresh is scripted: after `release-images` succeeds for a version,
  `python infra/image_digests.py --version vX.Y.Z --write` resolves each GHCR
  manifest digest and rewrites the manifests; `--check` verifies the committed
  pins match the registry (network required, CI-runnable).
- The local environment has no container runtime, so image builds and pushes are
  CI-only and not verified locally. `git log` on `infra/k8s` remains the tag
  audit trail.
