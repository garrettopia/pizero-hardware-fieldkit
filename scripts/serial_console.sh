#!/bin/bash
# UART Serial Console Helper for Pi Zero Field Kit
# Connects to /dev/serial0 (GPIO 14 TX, GPIO 15 RX)

BAUD="${1:-115200}"
PORT="/dev/serial0"

echo "=== Pi Zero UART Serial Console ==="
echo "Target Baud Rate: ${BAUD}"
echo "Hardware Port:   ${PORT}"
echo "Wiring Reminder:"
echo "  Pi Pin 06 (GND)       <-> Target GND"
echo "  Pi Pin 08 (GPIO14 TX) <-> Target RX"
echo "  Pi Pin 10 (GPIO15 RX) <-> Target TX"
echo ""
echo "Press Ctrl+A then Ctrl+X to exit picocom."
echo "----------------------------------------"

picocom -b "${BAUD}" "${PORT}"
