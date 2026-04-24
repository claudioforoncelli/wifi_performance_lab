import subprocess
import time
import os
import shutil
from datetime import datetime

import config

def run_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def connect_wifi():
    print(f"[*] Connecting to {config.WIFI_SSID}")

    run_command("sudo pkill wpa_supplicant")
    run_command("sudo systemctl restart NetworkManager")

    time.sleep(5)

    run_command(
        f"sudo nmcli device wifi connect {config.WIFI_SSID} password {config.WIFI_PASSWORD}"
    )

def start_capture(tmp_pcap):
    return subprocess.Popen(f"sudo tshark -i {config.WIFI_INTERFACE} -w {tmp_pcap}", shell=True)

def stop_capture(proc, tmp_pcap, final_pcap):
    proc.terminate()
    proc.wait()
    shutil.move(tmp_pcap, final_pcap)

def run_test(name, cmd):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    test_dir = os.path.join(config.BASE_RESULTS_DIR, name)
    os.makedirs(test_dir, exist_ok=True)

    tmp_pcap = f"/tmp/{name}_{ts}.pcap"
    final_pcap = os.path.join(test_dir, f"{name}_{ts}.pcap")
    log_file = os.path.join(test_dir, f"{name}_{ts}.log")

    cap = start_capture(tmp_pcap)
    time.sleep(2)

    proc = subprocess.Popen(f"{cmd} > {log_file}", shell=True)
    proc.wait()

    stop_capture(cap, tmp_pcap, final_pcap)

def main():
    connect_wifi()

    for test in config.TESTS:
        run_test(test["name"], test["cmd"])

if __name__ == "__main__":
    main()