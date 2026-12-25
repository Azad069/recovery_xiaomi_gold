#!/usr/bin/env bash
# Shrink statically-linked recovery tools safely using AERA's UPX binary.
ramdisk="$1"
stage="$2"

[ "$stage" = "--first-call" ] || exit 0
[ -d "$ramdisk" ] || exit 0

upx_bin="vendor/recovery/tools/upx"
if [ -x "$upx_bin" ] && [ -f "$ramdisk/system/bin/7za" ]; then
    chmod 0755 "$ramdisk/system/bin/7za"
    "$upx_bin" --lzma "$ramdisk/system/bin/7za" || true
fi
# Trim large unused CJK fonts to leave free space in vendor_boot for KSU/SukiSU LKM patching
rm -f "$ramdisk/twres/fonts/wqy-microhei.ttf" \
      "$ramdisk/twres/fonts/NotoSansCJKjp-Regular.ttf" \
      "$ramdisk/twres/fonts/NotoSansKR-Regular.otf" \
      "$ramdisk/twres/fonts/NotoSansSC-Regular.otf" \
      "$ramdisk/twres/fonts/NotoSansTC-Regular.otf" 2>/dev/null || true
