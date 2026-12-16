# Independent MT6768 platform

Target: Linux 6.6 GKI; exact patch level must be verified against the pinned source.

Board targets: Xiaomi (board identity pending), Samsung A31, A41, A32 4G. Each requires its own DTS, defconfig, hardware evidence and boot validation. No cross-device boot image reuse.

The original A31 repository is read-only to this project. No automatic synchronization, shared writable checkout, cross-repository CI dispatch or shared credentials. Preserve upstream licensing and audit redistribution before importing sources.

Status: planning only; no flashable artifacts.
