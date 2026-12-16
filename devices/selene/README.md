# Redmi 10 2022 (selene)

Primary community target: MediaTek Helio G88, ARM64, Linux 6.6 GKI. This target is intentionally independent from the Samsung A31 preflight repository.

The board evidence is pinned in `sources/devices.lock.json` to Xiaomi's official `selene-r-oss-update` revision. CI verifies the exact commit and the existence of the Selene DTS, defconfig, camera include, DWS and CCCI board file without redistributing donor binaries.

## Developer handoff order

1. Compare `selene_defconfig` with the pinned Linux 6.6 GKI/platform config and produce a minimal config fragment.
2. Port only the providers needed by `selene.dts`: clocks, pinctrl/GPIO, interrupt controller, PMIC/regulators, reserved memory and eMMC.
3. Compile the Selene DTB/DTBO and a full `Image`, then validate module symbols and load order.
4. Derive packaging parameters from an identified Redmi 10 2022 stock boot image; never reuse Samsung packaging.
5. Record physical boot evidence before changing status from `not flashable`.

Acceptance: independent defconfig, DTB/DTBO compilation, full kernel and module link, board-specific boot packaging, physical validation. Current status: official source identity and required paths are CI-audited; no 6.6 board build or boot is verified yet, so it is not flashable.
