#!/usr/bin/env python3
"""
Pi Zero Hardware Field Kit - Automated Provisioner
Prepares a clean Raspberry Pi OS Bookworm Lite MicroSD card with:
- Direct boot and DWC2 OTG gadget networking
- Safe read-only root with RAM overlays (protects against power cuts)
- Persistent Tailscale authentication state synchronization
- Dual-networking (Host OTG link + Android phone DHCP tethering)
- Hardware debugging buses (UART on GPIO 14/15, SPI on GPIO 9-11, I2C on GPIO 2/3)
- Sub-second SSH with UseDNS=no
"""

import os, sys, subprocess, shutil

FORBIDDEN_DEVICES = {"sda", "nvme0n1", "sr0"}

def sudo_exec(cmd):
    p = subprocess.run(["sudo"] + cmd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def detect_sd():
    res = subprocess.run(["lsblk", "-d", "-o", "NAME,SIZE,TYPE,TRAN,MODEL"], capture_output=True, text=True)
    for line in res.stdout.strip().splitlines()[1:]:
        parts = line.split()
        if not parts:
            continue
        dev_name = parts[0]
        if dev_name in FORBIDDEN_DEVICES:
            continue
        if len(parts) >= 4 and parts[2] == "disk" and parts[3] == "usb":
            if parts[1] != "0B" and os.path.exists(f"/dev/{dev_name}1"):
                return dev_name
    return None

def main():
    dev = sys.argv[1] if len(sys.argv) > 1 else detect_sd()
    if not dev:
        print("[-] No MicroSD card detected. Please insert card or specify device (e.g. sde).")
        sys.exit(1)
    if dev in FORBIDDEN_DEVICES:
        print(f"[!] Refusing to touch system drive /dev/{dev}!")
        sys.exit(1)

    print(f"[+] Target MicroSD card: /dev/{dev}")
    part1 = f"/dev/{dev}1"
    part2 = f"/dev/{dev}2"

    boot_mount = "/tmp/kit_boot"
    root_mount = "/tmp/kit_root"
    for d in [boot_mount, root_mount]:
        sudo_exec(["mkdir", "-p", d])
        sudo_exec(["umount", "-f", d])

    print(f"[*] Mounting {part1} and {part2}...")
    c1, _, e1 = sudo_exec(["mount", part1, boot_mount])
    c2, _, e2 = sudo_exec(["mount", part2, root_mount])
    if c1 != 0 or c2 != 0:
        print(f"[-] Failed to mount card: {e1} {e2}")
        sys.exit(1)

    # 1. Clean config.txt
    print("[*] Configuring boot/config.txt...")
    cfg_path = f"{boot_mount}/config.txt"
    sudo_exec(["sed", "-i", "/initramfs/d", cfg_path])
    sudo_exec(["sed", "-i", "/auto_initramfs/d", cfg_path])
    sudo_exec(["sed", "-i", "/dtoverlay=mmc/d", cfg_path])
    sudo_exec(["sed", "-i", "/dtparam=sd_overclock/d", cfg_path])
    _, cfg, _ = sudo_exec(["cat", cfg_path])
    additions = []
    if "enable_uart=1" not in cfg:
        additions.append("enable_uart=1")
    if "dtoverlay=dwc2,dr_mode=peripheral" not in cfg:
        additions.append("dtoverlay=dwc2,dr_mode=peripheral")
    if "dtparam=spi=on" not in cfg:
        additions.append("dtparam=spi=on")
    if "dtparam=i2c_arm=on" not in cfg:
        additions.append("dtparam=i2c_arm=on")
    if additions:
        sudo_exec(["sh", "-c", f"echo '\n# === Hardware Field Kit ===\n" + "\n".join(additions) + f"' >> {cfg_path}"])

    # 2. Direct cmdline.txt
    print("[*] Writing direct boot cmdline.txt...")
    clean_cmd = "console=serial0,115200 console=tty1 root=PARTUUID=411b2d8d-02 rootfstype=ext4 fsck.repair=yes rootwait modules-load=dwc2,g_ether cfg80211.ieee80211_regdom=US\n"
    with open("/tmp/cmdline_tmp", "w") as f:
        f.write(clean_cmd)
    sudo_exec(["cp", "/tmp/cmdline_tmp", f"{boot_mount}/cmdline.txt"])

    # 3. SSH Fast Logins (UseDNS no)
    print("[*] Configuring sub-second SSH...")
    ssh_conf_d = f"{root_mount}/etc/ssh/sshd_config.d"
    sudo_exec(["mkdir", "-p", ssh_conf_d])
    with open("/tmp/fast_ssh", "w") as f:
        f.write("UseDNS no\nGSSAPIAuthentication no\n")
    sudo_exec(["cp", "/tmp/fast_ssh", f"{ssh_conf_d}/00-fast.conf"])

    # 4. Clean /etc/hosts
    print("[*] Setting up /etc/hosts...")
    hosts = "127.0.0.1\tlocalhost\n::1\t\tlocalhost ip6-localhost ip6-loopback\n127.0.1.1\tpizero\n10.55.0.1\thost\n10.55.0.2\tpizero\n"
    with open("/tmp/hosts_tmp", "w") as f:
        f.write(hosts)
    sudo_exec(["cp", "/tmp/hosts_tmp", f"{root_mount}/etc/hosts"])

    # 5. Deploy Field Kit Boot Manager (rc.local & fieldkit_boot.sh)
    print("[*] Deploying automated boot hooks and RAM overlays...")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    rc_local_src = os.path.join(script_dir, "..", "config", "rc.local")
    boot_sh_src = os.path.join(script_dir, "..", "config", "fieldkit_boot.sh")

    if os.path.exists(rc_local_src):
        sudo_exec(["cp", rc_local_src, f"{root_mount}/etc/rc.local"])
        sudo_exec(["chmod", "755", f"{root_mount}/etc/rc.local"])
        sudo_exec(["cp", rc_local_src, f"{boot_mount}/rc.local"])
    if os.path.exists(boot_sh_src):
        sudo_exec(["cp", boot_sh_src, f"{boot_mount}/fieldkit_boot.sh"])
        sudo_exec(["chmod", "+x", f"{boot_mount}/fieldkit_boot.sh"])

    # 6. Flush buffers and unmount
    print("[*] Syncing and unmounting...")
    sudo_exec(["sync"])
    sudo_exec(["umount", boot_mount, root_mount])
    sudo_exec(["blockdev", "--flushbufs", f"/dev/{dev}"])
    sudo_exec(["sync"])

    print("\n🎉 Raspberry Pi Zero Field Kit MicroSD card is ready!")

if __name__ == "__main__":
    main()
