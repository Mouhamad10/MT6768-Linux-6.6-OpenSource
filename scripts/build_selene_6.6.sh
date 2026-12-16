#!/usr/bin/env bash
# Reproducible source build driver for the pinned Selene Linux 6.6 trees.
# This script deliberately does not package, sign or flash boot images.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORKSPACE=${WORKSPACE:-$ROOT/workspace/selene}
KDIR=${KDIR:-$WORKSPACE/kernel}
MDIR=${MDIR:-$WORKSPACE/modules}
CDIR=${CDIR:-$WORKSPACE/connectivity}
OUT=${OUT:-$ROOT/out/selene-6.6}
KOUT=$OUT/obj
JOBS=${JOBS:-$(nproc)}

for dir in "$KDIR" "$MDIR" "$CDIR"; do
  test -d "$dir" || { echo "missing source directory: $dir" >&2; exit 1; }
done
if test -n "${CLANG_BIN:-}"; then
  test -x "$CLANG_BIN/clang" || { echo "CLANG_BIN has no clang executable" >&2; exit 1; }
  export PATH="$CLANG_BIN:$PATH"
fi
command -v clang >/dev/null
command -v make >/dev/null
command -v python3 >/dev/null

DEVICE_MODULES_REL_DIR=$(realpath --relative-to "$KDIR" "$MDIR")
export DEVICE_MODULES_REL_DIR
export KCONFIG_EXT_PREFIX=$DEVICE_MODULES_REL_DIR/
export KBUILD_BUILD_USER=${KBUILD_BUILD_USER:-mt6768-opensource}
export KBUILD_BUILD_HOST=${KBUILD_BUILD_HOST:-reproducible}

DEVICE_MODULES_PATH='$(srctree)/'$DEVICE_MODULES_REL_DIR
MAKE_ARGS=(
  -C "$KDIR" O="$KOUT" ARCH=arm64 LLVM=1 LLVM_IAS=1
  CROSS_COMPILE=aarch64-linux-gnu-
  KCONFIG_EXT_PREFIX="$KCONFIG_EXT_PREFIX"
  HOSTCFLAGS="-DOPENSSL_NO_ENGINE -DOPENSSL_IS_BORINGSSL"
  DEVICE_MODULES_REL_DIR="$DEVICE_MODULES_REL_DIR"
  DEVICE_MODULES_PATH="$DEVICE_MODULES_PATH"
  GKI_DEVICE_MODULES_PATH="$DEVICE_MODULES_PATH"
  DEVCIE_MODULES_INCLUDE="-I$DEVICE_MODULES_PATH/include"
  GKI_DEVCIE_MODULES_INCLUDE="-I$DEVICE_MODULES_PATH/include"
  -j"$JOBS"
)

FRAGMENTS=(
  "$KDIR/arch/arm64/configs/gki_defconfig"
  "$MDIR/arch/arm64/configs/mgk_64_k66_defconfig"
  "$MDIR/kernel/configs/mt6768_overlay.config"
  "$MDIR/kernel/configs/vendor/xiaomi.config"
  "$MDIR/kernel/configs/vendor/selene.config"
)
for fragment in "${FRAGMENTS[@]}"; do
  test -s "$fragment" || { echo "missing config fragment: $fragment" >&2; exit 1; }
done

configure() {
  mkdir -p "$KOUT"
  (cd "$KDIR" && ARCH=arm64 LLVM=1 scripts/kconfig/merge_config.sh -m -O "$KOUT" "${FRAGMENTS[@]}")
  make "${MAKE_ARGS[@]}" olddefconfig
  cp "$KOUT/.config" "$OUT/selene.config"
}

build_kernel() { make "${MAKE_ARGS[@]}" Image Image.gz modules; }
build_modules() { make "${MAKE_ARGS[@]}" M="$DEVICE_MODULES_REL_DIR" modules; }
build_dtbs() {
  make "${MAKE_ARGS[@]}" dtstree="$DEVICE_MODULES_REL_DIR/arch/arm64/boot/dts" \
    mediatek/mt6768.dtb mediatek/selene.dtb
}

case ${1:-all} in
  config) configure ;;
  kernel) build_kernel ;;
  modules) build_modules ;;
  dtbs) build_dtbs ;;
  all) configure; build_kernel; build_modules; build_dtbs ;;
  *) echo "usage: $0 [config|kernel|modules|dtbs|all]" >&2; exit 2 ;;
esac
