# Redmi 10 2022 (selene)

Primary community target: MediaTek Helio G88, ARM64, Linux 6.6 GKI. Confirm exact board revision and stock firmware before selecting DTS.

Use pinned platform and dev/selene connectivity sources in sources/platform.lock.json. Inventory native DTS, clocks, pinctrl, PMIC, storage, display, touch, GPU, modem, audio and connectivity. Record source paths and revisions; do not substitute Samsung board data.

Acceptance: independent defconfig, DTB/DTBO compilation, full kernel and module link, board-specific boot packaging, physical validation. Current status: unverified; not flashable.
