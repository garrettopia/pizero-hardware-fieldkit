#!/bin/bash
# I2C Bus Diagnostics & Scanner for Pi Zero Field Kit
# Connects to I2C-1 (GPIO 2 SDA, GPIO 3 SCL)

BUS="${1:-1}"

echo "=== Pi Zero I2C Bus Probe ==="
echo "Scanning I2C Bus ${BUS}..."
echo "Wiring Reminder:"
echo "  Pi Pin 01 (3.3V)     <-> Target VCC (if powering target)"
echo "  Pi Pin 06 (GND)      <-> Target GND"
echo "  Pi Pin 03 (GPIO2/SDA)<-> Target SDA"
echo "  Pi Pin 05 (GPIO3/SCL)<-> Target SCL"
echo "----------------------------------------"

sudo i2cdetect -y "${BUS}"
