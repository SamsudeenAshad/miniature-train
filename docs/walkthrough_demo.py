"""Walkthrough demo — local evidence (DoD process support, not process proof)."""

from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
# Ensure the project root is on sys.path so `ml.*` and `workers.*` imports work.
sys.path.insert(0, str(ROOT.parent))


def run_cmd(cmd: list[str]) -> tuple[int, str, str]:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


def test_readme_status():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "v0.29.0" in readme, "README should reference v0.29.0"


def test_pyproject_version():
    import tomllib
    proj = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert proj["version"] == "0.29.0"


def test_web_version():
    import json
    pkg = json.loads((ROOT / "apps/web/package.json").read_text())
    assert pkg["version"] == "0.29.0"


def test_all_image_tags_v029():
    """Only first-party images (miniature-train/) must pin :v0.29.0."""
    bad = []
    for f in list((ROOT / "infra/k8s").glob("*.yaml")) + list((ROOT / "infra/workflows").glob("*.yaml")):
        for d in yaml.safe_load_all(f.read_text()):
            if not d: continue
            for key in ("containers",):
                try:
                    containers = d["spec"]["template"]["spec"][key]
                except (KeyError, TypeError):
                    try:
                        containers = d["spec"]["templates"]
                        containers = [t.get("container", {}) for t in containers if isinstance(t, dict)]
                    except (KeyError, TypeError):
                        continue
                for c in containers:
                    if isinstance(c, dict) and "image" in c:
                        img = c["image"]
                        # Only first-party images must pin :v0.29.0
                        if img.startswith("miniature-train/") and not img.endswith(":v0.29.0"):
                            bad.append((str(f.relative_to(ROOT)), img))
    assert not bad, f"First-party image tag mismatches: {bad[:3]}"


def test_artifacts_module_import():
    from ml import artifacts


def test_drift_module_import():
    from workers.aiops import drift as drift_mod


def test_compare_module_import():
    from workers.aiops.compare import compare


def test_lineage_module_import():
    from ml import lineage


def test_release_notes_exists():
    assert (ROOT / "docs/releases" / "v0.29.0.md").exists()


def run_demo():
    checks = [
        ("README references v0.29.0", test_readme_status),
        ("pyproject version = v0.29.0", test_pyproject_version),
        ("web package version = v0.29.0", test_web_version),
        ("all k8s images :v0.29.0", test_all_image_tags_v029),
        ("artifacts module import", test_artifacts_module_import),
        ("drift module import", test_drift_module_import),
        ("compare module import", test_compare_module_import),
        ("lineage module import", test_lineage_module_import),
        ("release notes file exists", test_release_notes_exists),
    ]

    results = []
    for name, fn in checks:
        try:
            fn()
            results.append((name, "PASS"))
        except Exception as e:
            results.append((name, f"FAIL: {e}"))

    passed = sum(1 for _, s in results if s == "PASS")
    total = len(results)
    failed = [(n, s) for n, s in results if s != "PASS"]

    print(f"\n=== Walkthrough Demo Summary ===")
    print(f"Checks: {passed}/{total} passed")
    for name, status in failed:
        print(f"  FAIL: {name} — {status}")
    print(f"===============================\n")

    return passed, total


if __name__ == "__main__":
    passed, total = run_demo()
    sys.exit(0 if passed == total else 1)