#!/usr/bin/env python3
"""Validate and apply repository-owned patches for an enabled target build."""

import argparse
import json
import pathlib
import subprocess


def safe_relative_path(value: str, field: str) -> pathlib.PurePosixPath:
    path = pathlib.PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe {field}: {value!r}")
    return path


def prepare(
    config_path: pathlib.Path,
    target_name: str,
    workspace: pathlib.Path,
    repository: pathlib.Path,
    report_path: pathlib.Path,
    apply_patches: bool,
) -> None:
    repository = repository.resolve()
    config = json.loads(config_path.read_text())
    target = config.get("targets", {}).get(target_name)
    if target is None:
        raise ValueError(f"unknown target: {target_name}")
    if not target.get("enabled"):
        raise ValueError(f"target {target_name} is disabled")
    build = target.get("build", {})
    if not build.get("enabled"):
        raise ValueError(f"build for {target_name} is disabled")

    source_dir = workspace / safe_relative_path(build["source_dir"], "source_dir")
    if not source_dir.is_dir():
        raise ValueError(f"materialized source directory is missing: {source_dir}")
    verified_paths = []
    for field in ("defconfig", "dts"):
        relative = safe_relative_path(build[field], field)
        candidate = source_dir / relative
        if not candidate.is_file():
            raise ValueError(f"configured {field} is missing: {candidate}")
        verified_paths.append(str(relative))

    patch_results = []
    for value in build.get("patches", []):
        relative = safe_relative_path(value, "patch")
        patch = repository / relative
        if not patch.is_file():
            raise ValueError(f"configured patch is missing: {patch}")
        subprocess.run(["git", "-C", str(source_dir), "apply", "--check", str(patch)], check=True)
        if apply_patches:
            subprocess.run(["git", "-C", str(source_dir), "apply", str(patch)], check=True)
        patch_results.append({"path": str(relative), "check": "passed", "applied": apply_patches})

    makefile = source_dir / "arch/arm64/boot/dts/mediatek/Makefile"
    registration = f"+= {build['dtb']}"
    if apply_patches and registration not in makefile.read_text():
        raise ValueError(f"DTB registration was not produced for {build['dtb']}")
    report_path.write_text(
        json.dumps(
            {
                "target": target_name,
                "source_dir": build["source_dir"],
                "verified_paths": verified_paths,
                "defconfig": build["defconfig"],
                "dtb": build["dtb"],
                "patches": patch_results,
                "compile_verified": False,
                "flashable": False,
            },
            indent=2,
        )
        + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default="selene")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("config/targets.json"))
    parser.add_argument("--workspace", type=pathlib.Path, default=pathlib.Path("upstream"))
    parser.add_argument("--repository", type=pathlib.Path, default=pathlib.Path("."))
    parser.add_argument("--report", type=pathlib.Path, default=pathlib.Path("target-preparation.json"))
    parser.add_argument("--apply-patches", action="store_true")
    args = parser.parse_args()
    prepare(args.config, args.target, args.workspace, args.repository, args.report, args.apply_patches)


if __name__ == "__main__":
    main()
