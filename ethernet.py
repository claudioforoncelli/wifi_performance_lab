import subprocess
import time
import os
import shutil
from datetime import datetime

import config

def run_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def make_test_dir(name):
    path = os.path.join(config.ETH_RESULTS_DIR, name)
    os.makedirs(path, exist_ok=True)
    os.chmod(path, 0o755)
    return path

# =========================
# NETWORK SETUP
# =========================
def setup_ethernet():
    iface = config.ETH_INTERFACE

    print(f"[*] Configuring {iface} with {config.CLIENT_IP}{config.NETMASK}")

    run_command(f"sudo ip addr flush dev {iface}")
    run_command(f"sudo ip addr add {config.CLIENT_IP}{config.NETMASK} dev {iface}")
    run_command(f"sudo ip link set {iface} up")

    time.sleep(2)

    result = run_command(f"ping -c 2 -W 2 {config.SERVER_IP}")
    if result.returncode != 0:
        raise RuntimeError(f"Server {config.SERVER_IP} unreachable")

# =========================
# MTU CONTROL (for TCP sweep)
# =========================
def set_mtu(mtu):
    iface = config.ETH_INTERFACE
    print(f"[*] Setting MTU {mtu} on {iface}")
    run_command(f"sudo ip link set dev {iface} mtu {mtu}")
    time.sleep(1)

# =========================
# CAPTURE
# =========================
def start_capture(tmp_pcap):
    return subprocess.Popen(f"sudo tshark -i {config.ETH_INTERFACE} -w {tmp_pcap}", shell=True)

def stop_capture(proc, tmp_pcap, final_pcap):
    proc.terminate()
    proc.wait()
    shutil.move(tmp_pcap, final_pcap)

# =========================
# IPERF
# =========================
def run_iperf(cmd, output_file):
    return subprocess.Popen(f"{cmd} > {output_file}", shell=True)

# =========================
# TEST RUNNER
# =========================
def run_test(name, cmd, mtu=None):
    print(f"\n[+] Running test: {name}")

    ts = timestamp()
    test_dir = make_test_dir(name)

    tmp_pcap = f"/tmp/{name}_{ts}.pcap"
    final_pcap = os.path.join(test_dir, f"{name}_{ts}.pcap")
    log_file = os.path.join(test_dir, f"{name}_{ts}.log")

    # Apply MTU if specified (only relevant for TCP tests)
    if mtu:
        set_mtu(mtu)

    cap = start_capture(tmp_pcap)
    time.sleep(2)

    proc = run_iperf(cmd, log_file)
    proc.wait()

    stop_capture(cap, tmp_pcap, final_pcap)

    print(f"[+] Saved: {final_pcap}")

# =========================
# MAIN
# =========================
def main():
    os.makedirs(config.ETH_RESULTS_DIR, exist_ok=True)

    setup_ethernet()

    for test in config.TESTS:
        run_test(
            test["name"],
            test["cmd"],
            mtu=test.get("mtu")  # only present for TCP sweep
        )

if __name__ == "__main__":
    main()