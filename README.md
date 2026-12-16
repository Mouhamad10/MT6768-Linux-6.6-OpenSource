# MT6768-Linux-6.6-OpenSource
Independent multi-device MT6768-family Linux 6.6.144 GKI bring-up workspace.

## Priority and status

| Target | Priority | Verified now | Still required |
|---|---:|---|---|
| Redmi 10 / Prime / 2022 (`selene`) | 1 | Pinned official Xiaomi source revision and required board paths | 6.6 config/DTS port, Image/modules, boot packaging, physical boot |
| Galaxy A41 | 2 | Architecture slot only | Exact stock source/firmware pin and independent device implementation |
| Galaxy A32 4G | 3 | Architecture slot only | Exact variant/source pin and independent device implementation |

This repository does not share writable state, CI, artifacts, or credentials with the A31 Linux 6.6 project. Nothing published here is currently flashable.

## Reproducible audits

```sh
python3 -m unittest discover -s tests -v
python3 tools/audit_platform_sources.py
python3 tools/audit_device_sources.py
```

The platform lock pins the Linux 6.6 and module repositories. The device lock pins board evidence separately so a developer can reproduce exactly which legacy DTS/defconfig is being forward-ported. Auditing a donor does not mean its code has compiled against Linux 6.6.

## Simple target selection

Edit `config/targets.json`. Each target and component has an explicit `enabled: true/false`. A component can use a shared `source_lock`, or its own `url` plus full 40-character `revision`.

Selene is enabled and fully pinned. A41 and A32 are deliberately disabled placeholders: add verified URLs/revisions first, then enable them. This prevents an empty link or an unverified branch name from silently entering a build.

Selene's build gate is now enabled with the 6.6 module tree's `mgk_64_k66_defconfig` and existing `selene.dts`. CI verifies both paths and applies the repository-owned DTB registration patch. This is source preparation evidence, not yet DTB/Image compilation or boot evidence.

```sh
# Validate all true/false choices and links without downloading sources
python3 tools/fetch_target.py --validate-only

# Download and check out every enabled Selene component
python3 tools/fetch_target.py --target selene --output workspace/selene

# Fetch and verify revisions without checking out the large trees
python3 tools/fetch_target.py --target selene --output workspace/selene --no-checkout
```
