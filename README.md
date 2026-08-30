# 🧰 Raspberry Pi Zero Hardware Modding & Debugging Field Kit

An agile, power-safe, pocket-sized hardware debugging bridge and field toolkit built on the **Raspberry Pi Zero W**. 

Designed for embedded device reverse engineering, router & IoT debricking, SPI flash dumping/programming, UART serial console inspection, I2C bus diagnostics, and off-grid mesh communications.

---

## ⚡ Highlights & Key Features

* **🛡️ Bulletproof Power Safety**: Physical MicroSD card is mounted **read-only (`ro`)** with runtime writes handled in RAM via **OverlayFS**. You can pull the plug or yank the USB cable at any time with **zero risk of corruption**.
* **🌐 Persistent Tailscale Anywhere**: Automatically connects to your private Tailscale mesh network (`100.x.y.z`). Device keys and node identities are synced non-volatually across reboots.
* **📶 Dual Wireless & Wired Networking**:
  * **USB OTG Gadget**: Direct link to your host computer via USB (`10.55.0.2` &harr; `10.55.0.1`).
  * **Phone Wi-Fi Hotspot**: Auto-connects to your mobile hotspot in the field.
  * **Phone USB Tethering**: Automatic background DHCP client (`dhclient`) obtains an IP and routes out over your smartphone's mobile data.
* **⏱️ Instant Sub-Second SSH**: Eliminates reverse DNS lookup latency (`UseDNS no`) for sub-second terminal logins.
* **🔌 Hardware Reverse Engineering Toolset**:
  * **Hardware UART (`/dev/serial0`)**: Live console inspection via `picocom` or remote TCP bridging via `ser2net` on port `7000`.
  * **Hardware SPI (`/dev/spidev0.0`)**: In-circuit SPI EEPROM/BIOS reading and flashing with `flashrom` (Winbond, Macronix, etc.).
  * **Hardware I2C (`/dev/i2c-1`)**: Bus scanning and register inspection with `i2c-tools`.
* **📡 Off-Grid & Mesh Ready**: Pre-configured with the **Reticulum Network Stack (`rnsd`, `rnstatus`)** for encrypted, off-grid packet radio and mesh operations.

---

## 📌 40-Pin Header Cheat Sheet

```text
               +3.3V Power  (01) [02]  +5.0V Power
     I2C1 SDA (GPIO 02 / 3) (03) [04]  +5.0V Power
     I2C1 SCL (GPIO 03 / 5) (05) [06]  GND               <-- Common Ground
          GPIO 04 (Pin 07)  (07) [08]  GPIO 14 (UART TX)  <-- Target RX
                    GND     (09) [10]  GPIO 15 (UART RX)  <-- Target TX
          GPIO 17 (Pin 11)  (11) [12]  GPIO 18 (PWM0)
          GPIO 27 (Pin 13)  (13) [14]  GND
          GPIO 22 (Pin 15)  (15) [16]  GPIO 23
               +3.3V Power  (17) [18]  GPIO 24
    SPI0 MOSI (GPIO 10 / 19)(19) [20]  GND
    SPI0 MISO (GPIO 09 / 21)(21) [22]  GPIO 25
    SPI0 SCLK (GPIO 11 / 23)(23) [24]  GPIO 08 (SPI0 CE0) <-- SPI CS# (Pin 1)
                    GND     (25) [26]  GPIO 07 (SPI0 CE1)
```

See [docs/PINOUT.md](docs/PINOUT.md) for full wiring tables and SOIC-8 clip pinouts.

---

## 🚀 Quick Usage in the Field

### 1. Connecting via Phone (Mobile Hotspot)
1. Turn on your phone's **Wi-Fi Hotspot** (enable **Maximize Compatibility / 2.4 GHz** on Pixel/modern Android phones).
2. Power the Pi Zero from any portable power bank, battery pack, or phone reverse-charge port.
3. Open an SSH terminal on your phone (e.g., **Termius**, **JuiceSSH**, **ConnectBot**) and connect over Tailscale:
   ```bash
   ssh garrettopia@<your-tailscale-ip>
   ```

### 2. UART Serial Console (Routers, ESP32, U-Boot)
Wire GND &harr; GND, Pi Pin 08 (TX) &harr; Target RX, Pi Pin 10 (RX) &harr; Target TX.

```bash
# Attach directly on the Pi Zero:
picocom -b 115200 /dev/serial0

# Or connect remotely over the network via ser2net:
socat - TCP:10.55.0.2:7000
# Or netcat:
nc 10.55.0.2 7000
```

### 3. Dumping SPI Flash Chips (BIOS / EEPROM Debricking)
Wire a SOIC-8 test clip to SPI0 (`/dev/spidev0.0`) and run the dual-dump verification script:

```bash
scripts/flashrom_dump.sh 2000 router_backup
```
*Dumps the chip twice and runs `cmp` to guarantee a 100% byte-perfect dump before you make any changes.*

### 4. I2C Bus Scanning
```bash
scripts/i2c_probe.sh 1
```

### 5. Off-Grid Reticulum Status
```bash
rnstatus
```

---

## 🛠️ Automated Provisioning & Architecture

To prepare a fresh MicroSD card with this complete setup:

```bash
# Clone the repository
git clone https://github.com/garrettopia/pizero-hardware-fieldkit.git
cd pizero-hardware-fieldkit

# Run the automated provisioner on your target MicroSD card
sudo python3 scripts/provision_fieldkit.py /dev/sdX
```

### System Architecture
* **[docs/PINOUT.md](docs/PINOUT.md)**: Hardware pinout and wiring diagrams for SOIC-8, UART, and I2C.
* **[docs/PERSISTENCE_AND_NETWORKING.md](docs/PERSISTENCE_AND_NETWORKING.md)**: Details on RAM OverlayFS, Tailscale non-volatile sync, and dual-networking.
* **[docs/OFFGRID_RETICULUM.md](docs/OFFGRID_RETICULUM.md)**: Reticulum mesh daemon setup and packet radio configuration.

---

## 📄 License
Released under the [MIT License](LICENSE).
