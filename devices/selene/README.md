# Redmi 10 2022 (selene)

Primary community target: MediaTek Helio G88, ARM64, Linux 6.6 GKI. This target is intentionally independent from the Samsung A31 preflight repository.

The board evidence is pinned in `sources/devices.lock.json` to Xiaomi's official `selene-r-oss-update` revision. CI verifies the exact commit and the existence of the Selene DTS, defconfig, camera include, DWS and CCCI board file without redistributing donor binaries.

## Developer handoff order

1. Start with the pinned 6.6 module tree's `mgk_64_k66_defconfig`; compare its resulting config with GKI before producing a final Selene fragment.
2. Port only the providers needed by `selene.dts`: clocks, pinctrl/GPIO, interrupt controller, PMIC/regulators, reserved memory and eMMC.
3. Compile the Selene DTB/DTBO and a full `Image`, then validate module symbols and load order.
4. Derive packaging parameters from an identified Redmi 10 2022 stock boot image; never reuse Samsung packaging.
5. Record physical boot evidence before changing status from `not flashable`.

Acceptance: independent defconfig, DTB/DTBO compilation, full kernel and module link, board-specific boot packaging, physical validation. Current status: official source identity and required paths are CI-audited; no 6.6 board build or boot is verified yet, so it is not flashable.

The 6.6 module tree already contains `selene.dts` but did not register `selene.dtb` in its Mediatek Makefile. The repository-owned patch under `patches/selene/` adds only that missing build registration; CI checks and applies it against the exact pinned module revision.

An independently supplied prebuilt reference confirms that the intended architecture is GKI 6.6 plus MediaTek device/connectivity modules, a header-v2 boot image with no `vendor_boot`, first-stage ramdisk modules and a DT-table payload. It is used as compatibility evidence only; no binary is redistributed and this repository still requires its own reproducible compile and hardware test.
