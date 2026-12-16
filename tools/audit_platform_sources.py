#!/usr/bin/env python3
"""Materialize and verify the platform sources pinned by platform.lock.json."""

import argparse
import json
import pathlib
import re
import subprocess


NAME_PATTERN = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")
REVISION_PATTERN = re.compile(r"[0-9a-f]{40}")
TRUSTED_URL_PREFIX = "https://gitlab.com/mt6768-dev/"


def validate_source(source: dict) -> tuple[str, str, str]:
    try:
        name, url, revision = (source[key] for key in ("name", "url", "revision"))
    except KeyError as exc:
        raise ValueError(f"source entry is missing {exc.args[0]!r}") from exc

    if not isinstance(name, str) or NAME_PATTERN.fullmatch(name) is None:
        raise ValueError(f"invalid source name: {name!r}")
    if not isinstance(url, str) or not url.startswith(TRUSTED_URL_PREFIX):
        raise ValueError(f"untrusted source URL for {name}: {url!r}")
    if not isinstance(revision, str) or REVISION_PATTERN.fullmatch(revision) is None:
        raise ValueError(f"invalid pinned revision for {name}: {revision!r}")
    return name, url, revision


def kernel_version(makefile: str) -> str:
    values = []
    for key in ("VERSION", "PATCHLEVEL", "SUBLEVEL"):
        match = re.search(rf"^{key}\s*=\s*(\d+)", makefile, re.MULTILINE)
        if match is None:
            raise ValueError(f"kernel Makefile is missing {key}")
        values.append(match.group(1))
    return ".".join(values)


def audit(manifest_path: pathlib.Path, root: pathlib.Path, report_path: pathlib.Path) -> None:
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("schema") != 1:
        raise ValueError(f"unsupported source lock schema: {manifest.get('schema')!r}")

    root.mkdir(parents=True, exist_ok=False)
    report = []
    for source in manifest.get("sources", []):
        name, url, revision = validate_source(source)
        dest = root / name
        subprocess.run(["git", "init", str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "fetch", "--depth=1", url, revision], check=True)
        subprocess.run(["git", "-C", str(dest), "checkout", "--detach", "FETCH_HEAD"], check=True)
        actual = subprocess.check_output(
            ["git", "-C", str(dest), "rev-parse", "HEAD"], text=True
        ).strip()
        if actual != revision:
            raise ValueError(f"revision mismatch for {name}: expected {revision}, got {actual}")
        report.append({"name": name, "revision": actual, "url": url})

    version = kernel_version((root / "kernel-6.6" / "Makefile").read_text())
    if not version.startswith("6.6."):
        raise ValueError(f"pinned kernel is not Linux 6.6: {version}")
    report_path.write_text(
        json.dumps(
            {
                "sources": report,
                "kernel_version": version,
                "target_version_match": version == "6.6.144",
                "flashable": False,
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Verified kernel version: {version}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path("sources/platform.lock.json"))
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path("upstream"))
    parser.add_argument("--report", type=pathlib.Path, default=pathlib.Path("source-audit.json"))
    args = parser.parse_args()
    audit(args.manifest, args.root, args.report)


if __name__ == "__main__":
    main()
