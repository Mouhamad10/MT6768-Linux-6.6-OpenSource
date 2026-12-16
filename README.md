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
