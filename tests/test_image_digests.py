"""Image digest pin tool tests (Step 374)."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("image_digests", ROOT / "infra/image_digests.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

DIGEST = "sha256:" + "a" * 64
DIGEST2 = "sha256:" + "b" * 64


class _Resp:
    def __init__(self, body, headers):
        self._body = body
        self.headers = headers

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return json.dumps(self._body).encode()

    def json(self):
        return self._body


def _opener(calls):
    def open_(req):
        calls.append((req.full_url, req.get_header("Authorization"), req.get_header("Accept")))
        if "/token?" in req.full_url:
            return _Resp({"token": "tok"}, {})
        assert "Bearer tok" in (req.get_header("Authorization") or "")
        return _Resp({}, {"Docker-Content-Digest": DIGEST})

    return open_


def test_resolve_digest_reads_registry_manifest_header():
    calls = []
    digest = MOD.resolve_digest("backup", "v0.29.0", opener=_opener(calls))
    assert digest == DIGEST
    assert len(calls) == 2
    assert "scope=repository:samsudeenashad/miniature-train/backup:pull" in calls[0][0]
    assert calls[1][0].endswith("/v2/samsudeenashad/miniature-train/backup/manifests/v0.29.0")
    assert "application/vnd.oci.image.index.v1+json" in calls[1][2]


def test_resolve_digest_rejects_bad_inputs_and_missing_header():
    with pytest.raises(ValueError):
        MOD.resolve_digest("unknown", "v0.29.0", opener=_opener([]))
    with pytest.raises(ValueError):
        MOD.resolve_digest("backup", "latest", opener=_opener([]))

    def missing(req):
        return _Resp({"token": "tok"}, {}) if "/token?" in req.full_url else _Resp({}, {})

    with pytest.raises(ValueError):
        MOD.resolve_digest("backup", "v0.29.0", opener=missing)


def test_apply_pins_rewrites_tag_only_and_is_idempotent():
    text = (
        "image: ghcr.io/samsudeenashad/miniature-train/backup:v0.29.0\n"
        "image: postgres:16.4\n"
        "image: ghcr.io/mlflow/mlflow:v2.16.0\n"
    )
    out = MOD.apply_pins(text, "v0.29.0", {"backup": DIGEST})
    assert f"image: ghcr.io/samsudeenashad/miniature-train/backup:v0.29.0@{DIGEST}" in out
    assert "image: postgres:16.4" in out
    assert "image: ghcr.io/mlflow/mlflow:v2.16.0" in out
    assert MOD.apply_pins(out, "v0.29.0", {"backup": DIGEST}) == out


def test_apply_pins_advances_version_and_digest():
    text = "image: ghcr.io/samsudeenashad/miniature-train/console:v0.28.0@sha256:" + "0" * 64
    out = MOD.apply_pins(text, "v0.29.0", {"console": DIGEST2})
    assert out == f"image: ghcr.io/samsudeenashad/miniature-train/console:v0.29.0@{DIGEST2}"


def test_apply_pins_rejects_invalid_version_and_digest():
    with pytest.raises(ValueError):
        MOD.apply_pins("", "0.29.0", {})
    with pytest.raises(ValueError):
        MOD.apply_pins("", "v0.29.0", {"backup": "sha256:short"})


def _fixture_root(tmp_path):
    pages = {
        "infra/k8s/backup-cronjob.yaml": "backup",
        "infra/k8s/console.yaml": "console",
        "infra/k8s/control-api.yaml": "control-api",
        "infra/k8s/inference.yaml": "inference",
        "infra/workflows/training-dag.yaml": "training",
    }
    for rel, component in pages.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"image: ghcr.io/samsudeenashad/miniature-train/{component}:v0.29.0\n",
            encoding="utf-8",
        )
    return tmp_path


def test_update_and_check_manifests(tmp_path):
    root = _fixture_root(tmp_path)
    digests = {name: DIGEST for name in MOD.COMPONENTS}
    assert MOD.check_manifests("v0.29.0", digests, root=root) == list(MOD.COMPONENTS)
    changed = MOD.update_manifests("v0.29.0", digests, root=root, write=True)
    assert changed == list(MOD.MANIFEST_FILES)
    assert MOD.check_manifests("v0.29.0", digests, root=root) == []
    assert MOD.update_manifests("v0.29.0", digests, root=root, write=False) == []


def test_repo_manifests_are_pinned_to_v029():
    version = "v0.29.0"
    seen = {}
    for rel in MOD.MANIFEST_FILES:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for match in MOD.IMAGE_RE.finditer(text):
            seen[match.group("component")] = text[match.start():match.end()]
    assert set(seen) == set(MOD.COMPONENTS)
    for component, ref in seen.items():
        assert f":{version}@sha256:" in ref, component
        assert MOD.DIGEST_RE.match(ref.split("@", 1)[1]), ref
