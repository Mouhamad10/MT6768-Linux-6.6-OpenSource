#!/usr/bin/env python3
"""Materialize enabled source components for one configured device target."""

import argparse
import json
import pathlib
import re
import subprocess


SHA_PATTERN = re.compile(r"[0-9a-f]{40}")
NAME_PATTERN = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")


def load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text())


def platform_index(platform_lock: dict) -> dict[str, dict]:
    if platform_lock.get("schema") != 1:
        raise ValueError("unsupported platform source schema")
    return {entry["name"]: entry for entry in platform_lock.get("sources", [])}


def resolve_component(name: str, component: dict, sources: dict[str, dict]) -> dict | None:
    if not isinstance(component.get("enabled"), bool):
        raise ValueError(f"component {name!r} needs boolean enabled")
    if not component["enabled"]:
        return None

    lock_name = component.get("source_lock")
    has_direct = bool(component.get("url") or component.get("revision"))
    if lock_name and has_direct:
        raise ValueError(f"component {name!r} cannot mix source_lock and direct source")
    if lock_name:
        if lock_name not in sources:
            raise ValueError(f"component {name!r} references unknown source lock {lock_name!r}")
        source = sources[lock_name]
    else:
        source = {"name": name, "url": component.get("url"), "revision": component.get("revision")}
    if not isinstance(source.get("url"), str) or not source["url"].startswith("https://"):
        raise ValueError(f"enabled component {name!r} needs an HTTPS URL")
    if SHA_PATTERN.fullmatch(source.get("revision", "")) is None:
        raise ValueError(f"enabled component {name!r} needs a full 40-character revision")
    return {"name": name, "url": source["url"], "revision": source["revision"]}


def resolve_target(config: dict, target_name: str, sources: dict[str, dict]) -> tuple[dict, list[dict]]:
    if config.get("schema") != 1:
        raise ValueError("unsupported target configuration schema")
    targets = config.get("targets", {})
    if target_name not in targets:
        raise ValueError(f"unknown target {target_name!r}; choose from: {', '.join(sorted(targets))}")
    target = targets[target_name]
    if not isinstance(target.get("enabled"), bool):
        raise ValueError(f"target {target_name!r} needs boolean enabled")
    if not target["enabled"]:
        raise ValueError(f"target {target_name!r} is disabled; set enabled to true after pinning its sources")
    resolved = []
    for name, component in target.get("components", {}).items():
        if NAME_PATTERN.fullmatch(name) is None:
            raise ValueError(f"invalid component name: {name!r}")
        source = resolve_component(name, component, sources)
        if source is not None:
            resolved.append(source)
    if not resolved:
        raise ValueError(f"target {target_name!r} has no enabled source components")
    return target, resolved


def validate_all(config: dict, sources: dict[str, dict]) -> None:
    if config.get("schema") != 1:
        raise ValueError("unsupported target configuration schema")
    for target_name, target in config.get("targets", {}).items():
        if not isinstance(target.get("enabled"), bool):
            raise ValueError(f"target {target_name!r} needs boolean enabled")
        for name, component in target.get("components", {}).items():
            resolve_component(name, component, sources)


def materialize(target_name: str, resolved: list[dict], output: pathlib.Path, checkout: bool) -> None:
    output.mkdir(parents=True, exist_ok=False)
    report = []
    for source in resolved:
        destination = output / source["name"]
        subprocess.run(["git", "init", str(destination)], check=True)
        subprocess.run(
            ["git", "-C", str(destination), "fetch", "--depth=1", source["url"], source["revision"]],
            check=True,
        )
        actual = subprocess.check_output(
            ["git", "-C", str(destination), "rev-parse", "FETCH_HEAD"], text=True
        ).strip()
        if actual != source["revision"]:
            raise ValueError(f"revision mismatch for {source['name']}: {actual}")
        if checkout:
            subprocess.run(["git", "-C", str(destination), "checkout", "--detach", "FETCH_HEAD"], check=True)
        report.append({**source, "resolved_revision": actual, "checked_out": checkout})
    (output / "resolved-sources.json").write_text(
        json.dumps({"target": target_name, "sources": report}, indent=2) + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default="selene")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("config/targets.json"))
    parser.add_argument("--platform-lock", type=pathlib.Path, default=pathlib.Path("sources/platform.lock.json"))
    parser.add_argument("--output", type=pathlib.Path, default=pathlib.Path("workspace"))
    parser.add_argument("--no-checkout", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    config = load_json(args.config)
    sources = platform_index(load_json(args.platform_lock))
    if args.validate_only:
        validate_all(config, sources)
        print("Target configuration is valid")
        return
    _, resolved = resolve_target(config, args.target, sources)
    materialize(args.target, resolved, args.output, not args.no_checkout)


if __name__ == "__main__":
    main()
