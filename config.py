# =========================
# NETWORK CONFIGURATION
# =========================
WIFI_SSID       = "LABNET"
WIFI_PASSWORD   = "12345678"

SERVER_IP       = "10.42.0.1"
CLIENT_IP       = "10.42.0.2"
NETMASK         = "/24"

# Interfaces
WIFI_INTERFACE  = "wlo1"
ETH_INTERFACE   = "enxa0a3f0c99636"

# =========================
# PATHS
# =========================
BASE_RESULTS_DIR = "results"
ETH_RESULTS_DIR  = "results/ethernet"

# =========================
# IPERF CONFIG
# =========================
IPERF_DURATION = 30
IPERF_INTERVAL = 1
UDP_BANDWIDTH  = "0"

# =========================
# PAYLOAD SWEEP PARAMETERS
# =========================
PAYLOAD_SIZES = [100, 300, 600, 1000, 1472]

# =========================
# TCP TEST GENERATOR (via MTU)
# =========================
def tcp_tests():
    tests = []

    for size in PAYLOAD_SIZES:
        mtu = size + 40  # IP(20) + TCP(20)

        tests.append({
            "name": f"tcp_L_{size}",
            "mtu": mtu,
            "cmd": f"iperf3 -c {SERVER_IP} -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
        })

        tests.append({
            "name": f"tcp_R_L_{size}",
            "mtu": mtu,
            "cmd": f"iperf3 -c {SERVER_IP} -R -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
        })

    return tests

# =========================
# UDP TEST GENERATOR
# =========================
def udp_tests():
    return [
        {
            "name": f"udp_L_{size}",
            "cmd": f"iperf3 -c {SERVER_IP} -u -b {UDP_BANDWIDTH} -l {size} -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
        }
        for size in PAYLOAD_SIZES
    ]

def udp_reverse_tests():
    return [
        {
            "name": f"udp_R_L_{size}",
            "cmd": f"iperf3 -c {SERVER_IP} -u -b {UDP_BANDWIDTH} -l {size} -R -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
        }
        for size in PAYLOAD_SIZES
    ]

# =========================
# TEST DEFINITIONS
# =========================
TESTS = [
    # TCP payload sweep (core requirement)
    *tcp_tests(),

    # Additional TCP scenarios (fixed MTU)
    {
        "name": "tcp_parallel",
        "cmd": f"iperf3 -c {SERVER_IP} -P 4 -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
    },
    {
        "name": "tcp_reverse_parallel",
        "cmd": f"iperf3 -c {SERVER_IP} -R -P 4 -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
    },

    # UDP payload sweep (already correct)
    *udp_tests(),
    *udp_reverse_tests(),
]