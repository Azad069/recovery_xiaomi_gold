# AERA Recovery Project Device Tree for Redmi Note 13 5G (gold)

The Redmi Note 13 5G (codenamed `gold`) is a mid-range smartphone from Xiaomi, released in January 2024.

- **Maintainer**: Ayus

## Device Specifications

| Feature | Specification |
| :--- | :--- |
| Chipset | MediaTek Dimensity 6080 (6 nm) |
| CPU | Octa-core (2x2.4 GHz Cortex-A76 & 6x2.0 GHz Cortex-A55) |
| GPU | Mali-G57 MC2 |
| Memory | 6 GB / 8 GB / 12 GB RAM |
| Storage | 128 GB / 256 GB UFS 2.2 |
| Battery | 5000 mAh (Li-Po) |
| Display | 6.67 inches, AMOLED, 120Hz, 1080 x 2400 pixels |

## Enabled Features

- **Native LVGL Touch-first GUI**: Responsive, smooth touch interface.
- **Integrated Root Manager**: Built-in support for KernelSU, KernelSU Next, and SukiSU.
- **Wi-Fi Connectivity**: Full Wi-Fi networking (WLAN) support in recovery.
- **PC Connection & Web Control**: Browser-based PC control and management over Wi-Fi / ADB.
- **Hardware Decryption**: Full File-Based Encryption (FBE v2) data decryption via Mitee TrustZone.
- **Fastbootd Mode**: Built-in fastbootd integration for flashing dynamic logical partitions.
- **Full Partition Management**: Support for logical partitions (EROFS/EXT4) and user data (F2FS).

## Build Instructions

### 1. Initialize AERA Manifest

```bash
repo init -u https://github.com/AERA-Recovery/android_manifest.git -b aera-16.0 --depth=1
repo sync -c --no-clone-bundle --no-tags --optimized-fetch --prune --force-sync -j$(nproc --all)
```

### 2. Clone Device Tree

Clone this repository into `device/xiaomi/gold`:

```bash
git clone <url-to-this-repo> device/xiaomi/gold
```

### 3. Compile AERA Recovery

```bash
export AERA_BUILD_DEVICE=gold
source build/envsetup.sh
lunch aera_gold-bp2a-eng
mka recoveryimage vendorbootimage -j$(nproc --all)
```

## ROM Compatibility

> [!WARNING]
> This build ships prebuilt ramdisks taken from one specific ROM.
> Tested ROM: RisingOS 9 (Android 17, kernel 6.6.143-android15-8).
> Other ROMs are untested and may bootloop or crash the display service.
> Keep your ROM's original `vendor_boot.img` before flashing.

### Flashing

    fastboot flash vendor_boot_a vendor_boot.img
    fastboot flash vendor_boot_b vendor_boot.img
    fastboot reboot

The image is not root patched. To get root, patch `vendor_boot`
from the recovery Root Manager.

If the device does not boot, flash your original `vendor_boot.img`
to both slots from fastboot.

### Building for another ROM

Replace the files in `prebuilt/stock/` with the ones from that ROM's
`vendor_boot.img`, then rebuild:

- `platform.lz4`: the unnamed vendor ramdisk (kernel modules)
- `init_boot.lz4`: the `init_boot` vendor ramdisk, without root patches


## Flashing Instructions

Since this device uses a Virtual A/B partition layout with recovery stored inside `vendor_boot`:

```bash
fastboot flash vendor_boot out/target/product/gold/vendor_boot.img
fastboot reboot recovery
```

## Credits

- Based on [xiaomi-gold-iron/aera_recovery_xiaomi_gold](https://github.com/xiaomi-gold-iron/aera_recovery_xiaomi_gold) by Ayus
