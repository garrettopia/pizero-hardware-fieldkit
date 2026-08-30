#!/bin/bash
# Pi Zero Field Kit Automated Hardware & Network Boot Manager
# Located on /boot/firmware/fieldkit_boot.sh

# 1. Mount RAM overlays for /var and /etc if not present
if ! mount | grep -q " /var "; then
    mkdir -p /dev/shm/var_upper /dev/shm/var_work
    mount -t overlay overlay -o lowerdir=/var,upperdir=/dev/shm/var_upper,workdir=/dev/shm/var_work /var
fi
if ! mount | grep -q " /etc "; then
    mkdir -p /dev/shm/etc_upper /dev/shm/etc_work
    mount -t overlay overlay -o lowerdir=/etc,upperdir=/dev/shm/etc_upper,workdir=/dev/shm/etc_work /etc
fi

# 2. Restore NetworkManager Wi-Fi connections
if [ -d /boot/firmware/system-connections ]; then
    mkdir -p /etc/NetworkManager/system-connections
    cp -f /boot/firmware/system-connections/* /etc/NetworkManager/system-connections/ 2>/dev/null || true
    chmod 600 /etc/NetworkManager/system-connections/* 2>/dev/null || true
    systemctl restart NetworkManager 2>/dev/null || true
fi

# 3. Restore Tailscale state
mkdir -p /var/lib/tailscale /run/tailscale
if [ -f /boot/firmware/tailscale/tailscaled.state ]; then
    cp -f /boot/firmware/tailscale/tailscaled.state /var/lib/tailscale/tailscaled.state
    chmod 600 /var/lib/tailscale/tailscaled.state
fi

# 4. NTP Clock Step Watcher -> Restarts Tailscale once real time is established
(
    # Check if clock is in the past (before August 2026)
    if [ "$(date +%s)" -lt 1756000000 ]; then
        for i in $(seq 1 45); do
            sleep 2
            if [ "$(date +%s)" -ge 1756000000 ]; then
                break
            fi
        done
    fi
    systemctl restart tailscaled 2>/dev/null || true
) &

# 5. Tailscale state persistence sync loop (in RAM -> /boot/firmware)
(
    while true; do
        sleep 60
        if [ -f /var/lib/tailscale/tailscaled.state ]; then
            if ! cmp -s /var/lib/tailscale/tailscaled.state /boot/firmware/tailscale/tailscaled.state 2>/dev/null; then
                mkdir -p /boot/firmware/tailscale
                cp -f /var/lib/tailscale/tailscaled.state /boot/firmware/tailscale/tailscaled.state 2>/dev/null
                sync 2>/dev/null
            fi
        fi
    done
) &

exit 0
