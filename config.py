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
ETH_INTERFACE   = "eth0"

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
UDP_BANDWIDTH  = "100M"

# =========================
# TEST DEFINITIONS
# =========================
TESTS = [
    {"name": "tcp_base", "cmd": f"iperf3 -c {SERVER_IP} -t {IPERF_DURATION} -i {IPERF_INTERVAL}"},
    {"name": "tcp_reverse", "cmd": f"iperf3 -c {SERVER_IP} -R -t {IPERF_DURATION} -i {IPERF_INTERVAL}"},
    {"name": "tcp_parallel", "cmd": f"iperf3 -c {SERVER_IP} -P 4 -t {IPERF_DURATION} -i {IPERF_INTERVAL}"},
    {"name": "tcp_reverse_parallel", "cmd": f"iperf3 -c {SERVER_IP} -R -P 4 -t {IPERF_DURATION} -i {IPERF_INTERVAL}"},

    *[
        {
            "name": f"udp_L_{size}",
            "cmd": f"iperf3 -c {SERVER_IP} -u -b {UDP_BANDWIDTH} -l {size} -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
        }
        for size in [100, 300, 600, 1000, 1472]
    ],
    *[
        {
            "name": f"udp_R_L_{size}",
            "cmd": f"iperf3 -c {SERVER_IP} -u -b {UDP_BANDWIDTH} -l {size} -R -t {IPERF_DURATION} -i {IPERF_INTERVAL}"
        }
        for size in [100, 300, 600, 1000, 1472]
    ]
]