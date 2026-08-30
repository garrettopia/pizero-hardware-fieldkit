#!/bin/bash
# Flashrom Dual-Dump & Verify Utility for Pi Zero Field Kit
# Connects to SPI0 (/dev/spidev0.0)

set -e

CHIP_SPEED="${1:-2000}"
OUT_NAME="${2:-flash_dump}"
DUMP1="/tmp/${OUT_NAME}_1.bin"
DUMP2="/tmp/${OUT_NAME}_2.bin"

echo "=== Pi Zero SPI Flash Tool ==="
echo "[*] Probing SPI Flash Chip on /dev/spidev0.0 at ${CHIP_SPEED} kHz..."
sudo flashrom -p linux_spi:dev=/dev/spidev0.0,spispeed=${CHIP_SPEED}

echo ""
echo "[*] Reading Flash Chip (Pass 1 of 2)..."
sudo flashrom -p linux_spi:dev=/dev/spidev0.0,spispeed=${CHIP_SPEED} -r "${DUMP1}"

echo ""
echo "[*] Reading Flash Chip (Pass 2 of 2)..."
sudo flashrom -p linux_spi:dev=/dev/spidev0.0,spispeed=${CHIP_SPEED} -r "${DUMP2}"

echo ""
echo "[*] Comparing dumps with cmp..."
if cmp -s "${DUMP1}" "${DUMP2}"; then
    SIZE=$(stat -c%s "${DUMP1}")
    MD5=$(md5sum "${DUMP1}" | awk '{print $1}')
    SHA256=$(sha256sum "${DUMP1}" | awk '{print $1}')
    echo "🎉 SUCCESS: Both dumps match byte-for-byte cleanly!"
    echo "    Size:   ${SIZE} bytes"
    echo "    MD5:    ${MD5}"
    echo "    SHA256: ${SHA256}"
    echo "    Saved:  ${DUMP1}"
else
    echo "❌ ERROR: Dumps do not match! Check Dupont connections, shorten wiring, or reduce spispeed."
    exit 1
fi
