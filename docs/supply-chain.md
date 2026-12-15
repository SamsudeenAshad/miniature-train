# Supply-chain notes (NFR-008 slice)

- Python: `python -m pip_audit -r requirements.txt` runs in CI and must be clean.
  Every entry in `requirements.txt` is pinned with `==`; pin upgrades are their
  own commits with the full suite green.
- Web: `npm audit --prefix apps/web --omit=dev` runs in CI and must be clean for
  the shipped dependency tree. Dev-server-only findings are reviewed per
  dependency change; they do not ship (production is static nginx) and live in
  `apps/web/SECURITY.md`.
- Images: every tag pinned, swept by `test_image_tags.py`; first-party tags advance
  uniformly with releases.
- Residuals are documented with scope and revisit condition — never silently accepted.
