#!/usr/bin/env python3
"""Validate the metadata-only Selene prebuilt evidence contract."""

import argparse
import json
import pathlib
import re


SHA256 = re.compile(r"[0-9a-f]{64}")
GIT_SHA = re.compile(r"[0-9a-f]{40}")
RELEASE = re.compile(r"6\.6\.144-4k-g([0-9a-f]{12})")


def validate(data: dict, platform_lock: dict) -> dict:
    if data.get("schema") != 1:
        raise ValueError("unsupported Selene evidence schema")
    archive = data.get("archive", {})
    if SHA256.fullmatch(archive.get("sha256", "")) is None:
        raise ValueError("invalid evidence archive SHA256")
    if archive.get("published_in_repository") is not False:
        raise ValueError("donor/prebuilt archive must not be published by this repository")
    kernel = data.get("kernel", {})
    if GIT_SHA.fullmatch(kernel.get("revision", "")) is None:
        raise ValueError("kernel evidence needs a full Git revision")
    release = RELEASE.fullmatch(kernel.get("release", ""))
    if release is None or not kernel["revision"].startswith(release.group(1)):
        raise ValueError("kernel release and pinned revision disagree")
    locked = {source["name"]: source["revision"] for source in platform_lock.get("sources", [])}
    expected = {
        "kernel-6.6": kernel["revision"],
        "kernel-modules-6.6": data["device_modules"]["reproducible_successor_revision"],
        "mt6768-connectivity-6.6": data["connectivity"]["revision"],
    }
    if {name: locked.get(name) for name in expected} != expected:
        raise ValueError("platform source lock does not match Selene evidence")
    for sample in data.get("verified_samples", []):
        if sample.get("vermagic") != kernel["release"]:
            raise ValueError(f"module vermagic mismatch: {sample.get('module')}")
    if data.get("physical_boot_verified_by_this_repository") is not False:
        raise ValueError("physical boot cannot be inferred from a supplied archive")
    if data.get("flashable_release") is not False:
        raise ValueError("reference archive must not be advertised as a release")
    return {"locked_sources": expected, "verified_module_samples": len(data.get("verified_samples", []))}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", type=pathlib.Path, default=pathlib.Path("sources/selene-prebuilt-evidence.json"))
    parser.add_argument("--platform-lock", type=pathlib.Path, default=pathlib.Path("sources/platform.lock.json"))
    parser.add_argument("--report", type=pathlib.Path, default=pathlib.Path("selene-evidence-audit.json"))
    args = parser.parse_args()
    result = validate(json.loads(args.evidence.read_text()), json.loads(args.platform_lock.read_text()))
    args.report.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
