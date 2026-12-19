"""Resolve GHCR image digests and pin first-party manifests (Step 374).

Usage:
  python infra/image_digests.py --version v0.29.0 --check
  python infra/image_digests.py --version v0.29.0 --write
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "ghcr.io"
OWNER = "samsudeenashad"
REPO_PREFIX = f"{REGISTRY}/{OWNER}/miniature-train"
COMPONENTS = ("backup", "console", "control-api", "inference", "training")
MANIFEST_FILES = (
    "infra/k8s/backup-cronjob.yaml",
    "infra/k8s/console.yaml",
    "infra/k8s/control-api.yaml",
    "infra/k8s/inference.yaml",
    "infra/workflows/training-dag.yaml",
)
ACCEPT = (
    "application/vnd.oci.image.index.v1+json, "
    "application/vnd.docker.distribution.manifest.list.v2+json"
)
VERSION_RE = re.compile(r"^v\d+\.\d+\.\d+$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
IMAGE_RE = re.compile(
    r"image:\s*"
    + re.escape(REPO_PREFIX)
    + r"/(?P<component>[a-z-]+):(?P<version>v\d+\.\d+\.\d+)"
    + r"(?:@sha256:[0-9a-f]{64})?"
)


def _fetch(url, token=None, accept=None, opener=urllib.request.urlopen):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    with opener(req) as resp:
        return json.load(resp), dict(resp.headers)


def resolve_digest(component, version, opener=urllib.request.urlopen):
    """Return the registry manifest digest for one component at a version tag."""
    if component not in COMPONENTS:
        raise ValueError(f"unknown component: {component}")
    if not VERSION_RE.match(version):
        raise ValueError(f"version must look like vX.Y.Z: {version}")
    repo = f"miniature-train/{component}"
    token_body, _ = _fetch(
        f"https://{REGISTRY}/token?service={REGISTRY}&scope=repository:{OWNER}/{repo}:pull",
        opener=opener,
    )
    token = token_body["token"]
    _, headers = _fetch(
        f"https://{REGISTRY}/v2/{OWNER}/{repo}/manifests/{version}",
        token=token,
        accept=ACCEPT,
        opener=opener,
    )
    digest = None
    for key, value in headers.items():
        if key.lower() == "docker-content-digest":
            digest = value.strip()
            break
    if not digest or not DIGEST_RE.match(digest):
        raise ValueError(f"registry returned no valid digest for {component}:{version}")
    return digest


def resolve_digests(version, opener=urllib.request.urlopen):
    return {name: resolve_digest(name, version, opener=opener) for name in COMPONENTS}


def apply_pins(text, version, digests):
    """Rewrite first-party image references in one manifest text."""
    if not VERSION_RE.match(version):
        raise ValueError(f"version must look like vX.Y.Z: {version}")
    for digest in digests.values():
        if not DIGEST_RE.match(digest):
            raise ValueError(f"invalid digest: {digest}")

    def repl(match):
        component = match.group("component")
        digest = digests.get(component)
        if digest is None:
            return match.group(0)
        return f"image: {REPO_PREFIX}/{component}:{version}@{digest}"

    return IMAGE_RE.sub(repl, text)


def update_manifests(version, digests, root=ROOT, write=False):
    """Return manifest paths whose pins differ; write them when write is True."""
    changed = []
    for rel in MANIFEST_FILES:
        path = Path(root) / rel
        original = path.read_text(encoding="utf-8")
        updated = apply_pins(original, version, digests)
        if updated != original:
            changed.append(rel)
            if write:
                path.write_text(updated, encoding="utf-8", newline="\n")
    return changed


def check_manifests(version, digests, root=ROOT):
    """Return components whose manifests lack the expected version+digest pin."""
    missing = []
    texts = "\n".join((Path(root) / rel).read_text(encoding="utf-8") for rel in MANIFEST_FILES)
    for component, digest in digests.items():
        expected = f"image: {REPO_PREFIX}/{component}:{version}@{digest}"
        if expected not in texts:
            missing.append(component)
    return missing


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, help="release tag, e.g. v0.29.0")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify manifests match GHCR (default)")
    mode.add_argument("--write", action="store_true", help="rewrite manifests with GHCR digests")
    args = parser.parse_args(argv)
    if not VERSION_RE.match(args.version):
        print(f"invalid version: {args.version}", file=sys.stderr)
        return 2
    digests = resolve_digests(args.version)
    if args.write:
        changed = update_manifests(args.version, digests, write=True)
        for rel in changed:
            print(f"updated {rel}")
        if not changed:
            print("manifests already pinned")
        return 0
    missing = check_manifests(args.version, digests)
    if missing:
        print("pin drift: " + ", ".join(missing), file=sys.stderr)
        return 1
    for component in COMPONENTS:
        print(f"{component}: {args.version}@{digests[component]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
