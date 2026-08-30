# Persistence, Networking, and Power Safety Architecture

The Pi Zero Field Kit uses a hybrid storage and boot architecture designed specifically for embedded hardware work, sudden power cuts, and mobile field operations.

---

## 1. Filesystem Safety: RAM OverlayFS + Read-Only SD

* **The Problem**: Raspberry Pi MicroSD cards frequently corrupt when power is disconnected abruptly in the field (e.g. pulling a USB cable or running a battery flat).
* **The Solution**: 
  * The physical ext4 partition (`/`) is mounted read-only (`ro`).
  * Runtime directories that need write access (`/home/garrettopia`, `/root`, `/var`, `/etc`) have **RAM OverlayFS** mounts layered on top (`upperdir=/dev/shm/*_upper`).
  * Temporary files live on a 64MB `tmpfs` RAM disk (`/tmp`).
  * **Result**: Power can be cut at any moment with **zero risk of filesystem corruption**.

---

## 2. Persistent State Synchronization

Because RAM overlays vanish when power is removed, critical state must persist across reboots without requiring a fully writable SD card:

1. **FAT32 Boot Partition (`/boot/firmware`)**:
   * Mounted read-write (`rw`).
   * Used as the non-volatile persistent storage for configurations, network keys, and scripts.
2. **Tailscale State**:
   * Authentication keys live at `/boot/firmware/tailscale/tailscaled.state`.
   * On boot, [`fieldkit_boot.sh`](../config/fieldkit_boot.sh) restores the key into `/var/lib/tailscale/tailscaled.state` in the RAM overlay.
   * A background sync loop detects whenever Tailscale generates new keys and safely copies them back to flash.
3. **Wi-Fi Profiles**:
   * NetworkManager connection profiles are stored in `/boot/firmware/system-connections/`.
   * Restored to `/etc/NetworkManager/system-connections/` on boot.

---

## 3. Dual-Networking Architecture

The field kit supports three network paths with automatic priority:

1. **USB OTG Gadget Link (`10.55.0.2` <-> `10.55.0.1`)**:
   * When connected to a host computer over USB, the Pi Zero appears as a CDC/RNDIS Ethernet gadget.
   * Statically assigned `10.55.0.2/24` with default gateway `10.55.0.1`.
2. **Phone USB Tethering (Auto-DHCP)**:
   * When connected to a smartphone over USB with USB/Ethernet tethering enabled.
   * A background DHCP client (`dhclient usb0`) requests an IP lease from the phone.
3. **Phone Mobile Hotspot (2.4 GHz Wi-Fi)**:
   * Connects wirelessly to your mobile hotspot (requires **Maximize Compatibility / 2.4 GHz** enabled on modern Android/Pixel phones).
   * Pulls an IP via DHCP on `wlan0`.
4. **Tailscale Mesh VPN**:
   * Operates over whatever active internet connection is available (Wi-Fi hotspot, USB tethering, or server OTG NAT).
   * Accessible anywhere in the world at its Tailscale IP (`100.x.y.z`).
