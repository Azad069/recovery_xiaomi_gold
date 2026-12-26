#!/usr/bin/env python3
"""Rebuild the AERA vendor_boot around the ramdisks of the target ROM.

platform  : prebuilt/stock/platform.lz4  (ROM kernel modules + first stage fstab)
recovery  : taken from the AERA build, with lib/modules removed
init_boot : prebuilt/stock/init_boot.lz4 (ROM first stage init)

The prebuilts only match one ROM kernel. Replace them when the ROM kernel changes.
"""
import struct
import sys
from pathlib import Path

import lz4.block

MAGIC = struct.pack("<I", 0x184C2102)
CHUNK = 8 << 20
PARTITION_SIZE = 67108864


def u32(data, off):
    return struct.unpack_from("<I", data, off)[0]


def unlz4(data):
    assert data[:4] == MAGIC, "ramdisk is not legacy lz4"
    pos, out = 4, []
    while pos + 4 <= len(data):
        size = u32(data, pos)
        pos += 4
        if data[pos - 4:pos] == MAGIC:
            continue
        if size == 0 or pos + size > len(data):
            break
        out.append(lz4.block.decompress(data[pos:pos + size], uncompressed_size=CHUNK))
        pos += size
    return b"".join(out)


def lz4_legacy(data):
    out = [MAGIC]
    for i in range(0, len(data), CHUNK):
        block = lz4.block.compress(data[i:i + CHUNK], mode="high_compression",
                                   compression=12, store_size=False)
        out += [struct.pack("<I", len(block)), block]
    return b"".join(out)


def strip_modules(cpio):
    pos, out = 0, []
    while cpio[pos:pos + 6] == b"070701":
        size = int(cpio[pos + 54:pos + 62], 16)
        namesize = int(cpio[pos + 94:pos + 102], 16)
        name = cpio[pos + 110:pos + 110 + namesize - 1]
        end = (((pos + 110 + namesize + 3) & ~3) + size + 3) & ~3
        if not name.startswith(b"lib/modules/"):
            out.append(cpio[pos:end])
        if name == b"TRAILER!!!":
            break
        pos = end
    return b"".join(out)


def main(source, output):
    img = Path(source).read_bytes()
    assert img[:8] == b"VNDRBOOT" and u32(img, 8) == 4, "need a vendor_boot v4 image"
    page, rd_size = u32(img, 12), u32(img, 24)
    hdr_size, dtb_size = u32(img, 2096), u32(img, 2100)
    table_size, num, entry = u32(img, 2112), u32(img, 2116), u32(img, 2120)
    bootconfig_size = u32(img, 2124)

    def up(n):
        return (n + page - 1) // page * page

    def pad(data):
        return data + b"\0" * (up(len(data)) - len(data))

    rd_off = up(hdr_size)
    dtb_off = rd_off + up(rd_size)
    table_off = dtb_off + up(dtb_size)
    dtb = img[dtb_off:dtb_off + dtb_size]
    bootconfig = img[table_off + up(table_size):][:bootconfig_size]

    recovery = None
    for i in range(num):
        e = img[table_off + i * entry:][:entry]
        if e[12:44].rstrip(b"\0") == b"recovery":
            recovery = img[rd_off + u32(e, 4):][:u32(e, 0)]
    assert recovery, "no separate recovery ramdisk in the build"

    stock = Path(__file__).resolve().parent.parent / "prebuilt" / "stock"
    fragments = [
        (b"", 1, (stock / "platform.lz4").read_bytes()),
        (b"recovery", 2, lz4_legacy(strip_modules(unlz4(recovery)))),
        (b"init_boot", 1, (stock / "init_boot.lz4").read_bytes()),
    ]

    ramdisk, table = b"", b""
    for name, kind, data in fragments:
        table += struct.pack("<III32s", len(data), len(ramdisk), kind, name)
        table += b"\0" * (entry - 44)
        ramdisk += data

    header = bytearray(img[:rd_off])
    struct.pack_into("<I", header, 24, len(ramdisk))
    struct.pack_into("<II", header, 2112, len(table), len(fragments))
    out = bytes(header) + pad(ramdisk) + pad(dtb) + pad(table) + pad(bootconfig)
    # leave room for root patching
    assert len(out) <= PARTITION_SIZE - 69632, f"image too large: {len(out)}"
    Path(output).write_bytes(out + b"\0" * (PARTITION_SIZE - len(out)))
    print(f"repacked: {len(out)} of {PARTITION_SIZE} bytes used")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
