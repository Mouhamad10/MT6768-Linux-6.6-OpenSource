# Independent MT6768 platform

Target: Linux 6.6 GKI; exact patch level must be verified against the pinned source.

Board targets: Xiaomi Redmi 10 2022 (`selene`) first, then Samsung A41 and A32 4G. A31 remains a separate project. Each target requires its own DTS, defconfig, hardware evidence and boot validation. No cross-device boot image reuse.

Shared 6.6 platform code may be reused only after its provider ABI is validated. Device directories own board DTS/config fragments and packaging metadata. Legacy board sources are evidence inputs, not drop-in Linux 6.6 trees.

The original A31 repository is read-only to this project. No automatic synchronization, shared writable checkout, cross-repository CI dispatch or shared credentials. Preserve upstream licensing and audit redistribution before importing sources.

Status: platform pins and Selene's official board-source pin are audited; no full device build or flashable artifact exists yet.
