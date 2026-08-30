# Raspberry Pi Zero 40-Pin GPIO Header Reference

## 40-Pin Header Layout (Top View)

```text
               +3.3V Power  (01) [02]  +5.0V Power
     I2C1 SDA (GPIO 02 / 3) (03) [04]  +5.0V Power
     I2C1 SCL (GPIO 03 / 5) (05) [06]  GND               <-- Common Ground
          GPIO 04 (Pin 07)  (07) [08]  GPIO 14 (UART TX)  <-- Hardware Serial TX
                    GND     (09) [10]  GPIO 15 (UART RX)  <-- Hardware Serial RX
          GPIO 17 (Pin 11)  (11) [12]  GPIO 18 (PWM0)
          GPIO 27 (Pin 13)  (13) [14]  GND
          GPIO 22 (Pin 15)  (15) [16]  GPIO 23
               +3.3V Power  (17) [18]  GPIO 24
    SPI0 MOSI (GPIO 10 / 19)(19) [20]  GND
    SPI0 MISO (GPIO 09 / 21)(21) [22]  GPIO 25
    SPI0 SCLK (GPIO 11 / 23)(23) [24]  GPIO 08 (SPI0 CE0) <-- SPI Chip Select 0
                    GND     (25) [26]  GPIO 07 (SPI0 CE1)
          ID_SD (I2C EEPROM)(27) [28]  ID_SC (I2C EEPROM)
          GPIO 05 (Pin 29)  (29) [30]  GND
          GPIO 06 (Pin 31)  (31) [32]  GPIO 12 (PWM0)
          GPIO 13 (PWM1)    (33) [34]  GND
          GPIO 19 (MISO1)   (35) [36]  GPIO 16
          GPIO 26 (Pin 37)  (37) [38]  GPIO 20 (MOSI1)
                    GND     (39) [40]  GPIO 21 (SCLK1)
```

---

## 1. Serial / UART Console (Routers, ESP32, U-Boot)

Target wiring for 3.3V TTL Serial:

| Pi Zero Pin | Function | Target Device Pin |
| :--- | :--- | :--- |
| **Pin 06** | GND | Target Ground |
| **Pin 08** | GPIO 14 (TX) | Target RX |
| **Pin 10** | GPIO 15 (RX) | Target TX |

* **Connect**: `picocom -b 115200 /dev/serial0`
* **Remote ser2net**: `socat - TCP:10.55.0.2:7000` (or `TCP:<your-tailscale-ip>:7000`)
* **Baud rates**:
  * `115200`: ESP32, Modern Routers, U-Boot, Raspberry Pi
  * `57600`: Older routers, specialized modems
  * `9600`: GPS modules, basic microcontrollers

---

## 2. SPI Flash Dumping & Programming (flashrom)

Standard SOIC-8 / DIP-8 EEPROM Pinout (e.g. Winbond 25Q32, 25Q64, 25Q128):

```text
               +---v---+
      (CS#) 1 -|       |- 8  (VCC / 3.3V)
     (MISO) 2 -|       |- 7  (HOLD#)
     (WP#)  3 -|       |- 6  (SCLK)
      (GND) 4 -|       |- 5  (MOSI)
               +-------+
```

| Pi Zero Pin | Function | SOIC-8 Pin | Description |
| :--- | :--- | :--- | :--- |
| **Pin 01** | +3.3V Power | Pin 8 (VCC) | Only if target board is completely unpowered |
| **Pin 06** | GND | Pin 4 (GND) | Common ground |
| **Pin 19** | GPIO 10 (SPI0 MOSI) | Pin 5 (SI/MOSI) | Serial Input |
| **Pin 21** | GPIO 09 (SPI0 MISO) | Pin 2 (SO/MISO) | Serial Output |
| **Pin 23** | GPIO 11 (SPI0 SCLK) | Pin 6 (CLK) | Clock |
| **Pin 24** | GPIO 08 (SPI0 CE0) | Pin 1 (CS#) | Chip Select (Active Low) |

* **Probe Chip**: `sudo flashrom -p linux_spi:dev=/dev/spidev0.0,spispeed=2000`
* **Dump & Diff**: `scripts/flashrom_dump.sh`

---

## 3. I2C Bus Diagnostics

| Pi Zero Pin | Function | Target Device Pin |
| :--- | :--- | :--- |
| **Pin 01** | +3.3V Power | Target VCC (3.3V) |
| **Pin 06** | GND | Target GND |
| **Pin 03** | GPIO 02 (I2C1 SDA) | Target SDA |
| **Pin 05** | GPIO 03 (I2C1 SCL) | Target SCL |

* **Scan Bus**: `sudo i2cdetect -y 1`
