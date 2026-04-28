import subprocess
import time
import os
import shutil
from datetime import datetime

import config

def run_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

# =========================
# WIFI CONNECTION
# =========================
def connect_wifi():
    print(f"[*] Connecting to {config.WIFI_SSID}")

    run_command("sudo pkill wpa_supplicant")
    run_command("sudo systemctl restart NetworkManager")

    time.sleep(5)

    run_command(
        f"sudo nmcli device wifi connect {config.WIFI_SSID} password {config.WIFI_PASSWORD}"
    )

# =========================
# MTU CONTROL (for TCP sweep)
# =========================
def set_mtu(mtu):
    iface = config.WIFI_INTERFACE
    print(f"[*] Setting MTU {mtu} on {iface}")
    run_command(f"sudo ip link set dev {iface} mtu {mtu}")
    time.sleep(1)

# =========================
# CAPTURE
# =========================
def start_capture(tmp_pcap):
    return subprocess.Popen(f"sudo tshark -i {config.WIFI_INTERFACE} -w {tmp_pcap}", shell=True)

def stop_capture(proc, tmp_pcap, final_pcap):
    proc.terminate()
    proc.wait()
    shutil.move(tmp_pcap, final_pcap)

# =========================
# TEST RUNNER
# =========================
def run_test(name, cmd, mtu=None):
    print(f"\n[+] Running test: {name}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    test_dir = os.path.join(config.BASE_RESULTS_DIR, name)
    os.makedirs(test_dir, exist_ok=True)

    tmp_pcap = f"/tmp/{name}_{ts}.pcap"
    final_pcap = os.path.join(test_dir, f"{name}_{ts}.pcap")
    log_file = os.path.join(test_dir, f"{name}_{ts}.log")

    # Apply MTU if present (TCP sweep only)
    if mtu:
        set_mtu(mtu)

    cap = start_capture(tmp_pcap)
    time.sleep(2)

    proc = subprocess.Popen(f"{cmd} > {log_file}", shell=True)
    proc.wait()

    stop_capture(cap, tmp_pcap, final_pcap)

    print(f"[+] Saved: {final_pcap}")

# =========================
# MAIN
# =========================
def main():
    connect_wifi()

    for test in config.TESTS:
        run_test(
            test["name"],
            test["cmd"],
            mtu=test.get("mtu")  # only TCP tests have this
        )

if __name__ == "__main__":
    main()