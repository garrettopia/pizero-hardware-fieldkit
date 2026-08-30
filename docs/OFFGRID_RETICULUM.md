# Off-Grid Mesh Operations & Reticulum Network Stack

The Pi Zero Field Kit includes support for the **Reticulum Network Stack (RNS)**, enabling off-grid, encrypted, peer-to-peer communications and packet radio networking.

---

## 1. Overview
Reticulum is a cryptography-based networking stack designed to build local, regional, and global communications networks without central authority, telecommunications infrastructure, or internet access.

* **Binary Path**: `/usr/local/bin/rnsd`, `/usr/local/bin/rnstatus`
* **Configuration Directory**: `/home/garrettopia/.reticulum/` (writable in RAM overlay)

---

## 2. Checking Reticulum Status

To query the local Reticulum routing table, interfaces, and announcements:

```bash
rnstatus
```

To run the daemon in the foreground for debugging:
```bash
rnsd -v
```

---

## 3. Supported Physical Interfaces on Pi Zero
1. **TCP / AutoInterface (Local Network / Tailscale)**:
   * Reticulum auto-discovers peers on the local subnet or over Tailscale mesh.
2. **Serial / Packet Radio / LoRa**:
   * Connect an external LoRa transceiver (e.g. SX1262, SX1276) or serial packet radio via `/dev/serial0` (GPIO 14/15) or USB serial.
   * Configure RNS interface in `~/.reticulum/config`:
     ```text
     [[Serial Interface]]
       type = SerialInterface
       enabled = yes
       port = /dev/serial0
       speed = 115200
       databits = 8
       parity = none
       stopbits = 1
     ```

---

## 4. Nomadnet & LXMF
* **LXMF (Lightweight Extensible Message Format)**: Encrypted messaging protocol over Reticulum.
* **Nomadnet**: Text-based messaging, file propagation, and off-grid bulletin board browsing across mesh links.
