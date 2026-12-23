import platform
import socket
import subprocess
import time


SAMPLE_SHOW_IP_INT_BRIEF = [
    {"interface": "GigabitEthernet0/0", "ip": "192.168.50.1", "status": "up", "protocol": "up"},
    {"interface": "GigabitEthernet0/1", "ip": "192.168.50.65", "status": "administratively down", "protocol": "down"},
    {"interface": "Serial0/0/0", "ip": "10.0.12.1", "status": "up", "protocol": "down"},
    {"interface": "Loopback0", "ip": "1.1.1.1", "status": "up", "protocol": "up"},
]

SAMPLE_TRACERT_HOPS = [
    {"hop": 1, "ip": "192.168.50.1", "rtt_ms": 1.1},
    {"hop": 2, "ip": "10.0.12.2", "rtt_ms": 4.2},
    {"hop": 3, "ip": "10.0.12.1", "rtt_ms": 8.5},
    {"hop": 4, "ip": "10.0.12.2", "rtt_ms": 12.1},
]


def ping_host(host="127.0.0.1", count=2):
    flag = "-n" if platform.system().lower().startswith("win") else "-c"
    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            ["ping", flag, str(count), host],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {"host": host, "reachable": proc.returncode == 0, "elapsed_ms": elapsed_ms}
    except Exception as exc:
        return {"host": host, "reachable": False, "error": str(exc)}


def diagnose_interfaces(entries):
    findings = []
    for row in entries:
        st = row["status"].lower()
        pr = row["protocol"].lower()
        if "administratively down" in st:
            findings.append((row["interface"], "CRITICAL", "Interface shutdown - execute 'no shutdown'"))
        elif st == "up" and pr == "down":
            findings.append((row["interface"], "WARNING", "L1 up, L2 protocol down - check encapsulation/clock rate/keepalives"))
        elif st == "down" and pr == "down":
            findings.append((row["interface"], "CRITICAL", "Physical link failure - inspect cable or remote port"))
        else:
            findings.append((row["interface"], "OK", "Interface operational (up/up)"))
    return findings


def detect_routing_loop(hops):
    seen = set()
    for hop in hops:
        ip = hop["ip"]
        if ip in seen:
            return {"loop_detected": True, "repeating_hop_ip": ip, "detected_at_hop": hop["hop"]}
        seen.add(ip)
    return {"loop_detected": False}


def check_local_dns_and_loopback():
    hostname = socket.gethostname()
    try:
        local_ip = socket.gethostbyname(hostname)
    except OSError:
        local_ip = "127.0.0.1"
    return {"hostname": hostname, "local_ip": local_ip}


def main():
    print("=== 1. LOCAL HOST & LOOPBACK PING DIAGNOSTIC ===")
    print("Host Info:", check_local_dns_and_loopback())
    print("Loopback Ping:", ping_host("127.0.0.1", count=2))

    print("\n=== 2. CISCO IOS 'show ip interface brief' ANALYSIS ===")
    for iface, level, advice in diagnose_interfaces(SAMPLE_SHOW_IP_INT_BRIEF):
        print(f"  {iface:<20} | {level:<8} | {advice}")

    print("\n=== 3. TRACEROUTE LOOP DETECTION ===")
    loop_report = detect_routing_loop(SAMPLE_TRACERT_HOPS)
    print("  Result:", loop_report)


if __name__ == "__main__":
    main()
