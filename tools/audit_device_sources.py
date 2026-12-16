#!/usr/bin/env python3
"""Verify pinned device donor revisions and required board source paths."""

import argparse
import json
import pathlib
import re
import subprocess


SHA_PATTERN = re.compile(r"[0-9a-f]{40}")
CODENAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TRUSTED_DEVICE_SOURCES = {"https://github.com/MiCode/Xiaomi_Kernel_OpenSource.git"}


def validate_device(device: dict) -> None:
    codename = device.get("codename")
    source = device.get("source", {})
    if not isinstance(codename, str) or CODENAME_PATTERN.fullmatch(codename) is None:
        raise ValueError(f"invalid device codename: {codename!r}")
    if source.get("url") not in TRUSTED_DEVICE_SOURCES:
        raise ValueError(f"untrusted device source for {codename}: {source.get('url')!r}")
    if SHA_PATTERN.fullmatch(source.get("revision", "")) is None:
        raise ValueError(f"invalid device source revision for {codename}")
    if source.get("license") != "GPL-2.0":
        raise ValueError(f"unexpected source license for {codename}: {source.get('license')!r}")
    paths = device.get("required_paths")
    if not isinstance(paths, list) or not paths or len(paths) != len(set(paths)):
        raise ValueError(f"required_paths must be a non-empty unique list for {codename}")
    for path in paths:
        if not isinstance(path, str) or path.startswith("/") or ".." in pathlib.PurePosixPath(path).parts:
            raise ValueError(f"unsafe required path for {codename}: {path!r}")


def audit(manifest_path: pathlib.Path, root: pathlib.Path, report_path: pathlib.Path) -> None:
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("schema") != 1:
        raise ValueError(f"unsupported device lock schema: {manifest.get('schema')!r}")
    root.mkdir(parents=True, exist_ok=False)
    report = []
    for device in manifest.get("devices", []):
        validate_device(device)
        codename = device["codename"]
        source = device["source"]
        dest = root / codename
        subprocess.run(["git", "init", str(dest)], check=True)
        subprocess.run(
            ["git", "-C", str(dest), "fetch", "--depth=1", source["url"], source["revision"]],
            check=True,
        )
        actual = subprocess.check_output(
            ["git", "-C", str(dest), "rev-parse", "FETCH_HEAD"], text=True
        ).strip()
        if actual != source["revision"]:
            raise ValueError(f"revision mismatch for {codename}: expected {source['revision']}, got {actual}")
        tree_paths = set(
            subprocess.check_output(
                ["git", "-C", str(dest), "ls-tree", "-r", "--name-only", "FETCH_HEAD"], text=True
            ).splitlines()
        )
        missing = sorted(set(device["required_paths"]) - tree_paths)
        if missing:
            raise ValueError(f"missing required source paths for {codename}: {missing}")
        report.append(
            {
                "codename": codename,
                "models": device["models"],
                "revision": actual,
                "required_paths_verified": device["required_paths"],
                "build_verified": False,
                "flashable": False,
            }
        )
    report_path.write_text(json.dumps({"devices": report}, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path("sources/devices.lock.json"))
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path("device-sources"))
    parser.add_argument("--report", type=pathlib.Path, default=pathlib.Path("device-source-audit.json"))
    args = parser.parse_args()
    audit(args.manifest, args.root, args.report)


if __name__ == "__main__":
    main()
