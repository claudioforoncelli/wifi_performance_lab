import subprocess
import time
import sys
import argparse
import os

import config

def run(cmd, check=False):
    result = subprocess.run(cmd, shell=True)
    if check and result.returncode != 0:
        sys.exit(1)

def setup_wifi():
    print(f"[*] Starting hotspot {config.WIFI_SSID}")

    run("sudo nmcli connection delete hotspot 2>/dev/null || true")

    run(
        f"sudo nmcli device wifi hotspot "
        f"ifname {config.WIFI_INTERFACE} "
        f"ssid {config.WIFI_SSID} "
        f"password {config.WIFI_PASSWORD}",
        check=True
    )

    time.sleep(3)

def setup_ethernet():
    iface = config.ETH_INTERFACE

    print(f"[*] Configuring {iface} ({config.SERVER_IP})")

    run(f"sudo ip addr flush dev {iface}")
    run(f"sudo ip addr add {config.SERVER_IP}{config.NETMASK} dev {iface}", check=True)
    run(f"sudo ip link set {iface} up", check=True)

def start_iperf():
    subprocess.run("iperf3 -s", shell=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-w", "--wifi", action="store_true")
    parser.add_argument("-e", "--ethernet", action="store_true")
    args = parser.parse_args()

    if os.geteuid() != 0:
        sys.exit("Run as root")

    if args.wifi:
        setup_wifi()
    elif args.ethernet:
        setup_ethernet()
    else:
        sys.exit("Select mode")

    start_iperf()

if __name__ == "__main__":
    main()