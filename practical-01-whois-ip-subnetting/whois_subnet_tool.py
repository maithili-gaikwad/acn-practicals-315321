import ipaddress
import math
import socket
import sys


SAMPLE_WHOIS_RECORDS = {
    "8.8.8.8": "\n".join([
        "NetRange:       8.8.8.0 - 8.8.8.255",
        "CIDR:           8.8.8.0/24",
        "NetName:        GOGL",
        "OrgName:        Google LLC",
        "OriginAS:       AS15169",
        "Country:        US",
        "RegDate:        2014-03-14",
        "OrgAbuseEmail:  network-abuse@google.com",
    ]),
    "14.139.120.1": "\n".join([
        "inetnum:        14.139.0.0 - 14.139.255.255",
        "CIDR:           14.139.0.0/16",
        "netname:        NKN-CORE-IN",
        "descr:          National Knowledge Network (NKN) Student Campus Backbone",
        "origin:         AS55824",
        "country:        IN",
        "abuse-mailbox:  abuse@nkn.in",
    ]),
}


def query_whois_live(target, server="whois.arin.net", timeout=3.0):
    chunks = []
    with socket.create_connection((server, 43), timeout=timeout) as sock:
        sock.sendall((target + "\r\n").encode("ascii"))
        while True:
            data = sock.recv(4096)
            if not data:
                break
            chunks.append(data.decode("utf-8", errors="replace"))
    return "".join(chunks)


def parse_whois_fields(raw_text):
    fields = {}
    for line in raw_text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        k = key.strip()
        v = value.strip()
        if k and v and k not in fields:
            fields[k] = v
    return fields


def plan_subnets(base_cidr, department_names):
    net = ipaddress.ip_network(base_cidr, strict=False)
    needed = len(department_names)
    bits = 0 if needed <= 1 else math.ceil(math.log2(needed))
    subnets = list(net.subnets(new_prefix=net.prefixlen + bits))
    rows = []
    for idx, dept in enumerate(department_names):
        sub = subnets[idx]
        hosts = list(sub.hosts())
        rows.append({
            "department": dept,
            "cidr": str(sub),
            "netmask": str(sub.netmask),
            "gateway": str(hosts[0]),
            "first_host": str(hosts[1]),
            "last_host": str(hosts[-1]),
            "broadcast": str(sub.broadcast_address),
            "usable_hosts": len(hosts),
        })
    return rows


def main():
    live_mode = "--live" in sys.argv
    print("=== PART A: WHOIS IP ALLOCATION ANALYSIS ===")
    for ip_addr, fallback_text in SAMPLE_WHOIS_RECORDS.items():
        raw = fallback_text
        source = "local-sample"
        if live_mode:
            try:
                raw = query_whois_live(ip_addr)
                source = "whois.arin.net:43"
            except OSError:
                source = "local-sample (offline fallback)"
        parsed = parse_whois_fields(raw)
        print(f"\nTarget IP: {ip_addr} [{source}]")
        for k, v in parsed.items():
            print(f"  {k:<16}: {v}")

    print("\n=== PART B: STUDENT NETWORK SUBNET PLAN (192.168.50.0/24) ===")
    departments = ["Computer Lab 1", "Computer Lab 2", "Server Room", "Faculty Wi-Fi"]
    plan = plan_subnets("192.168.50.0/24", departments)
    for row in plan:
        print(
            f"{row['department']:<16} | {row['cidr']:<18} | Mask: {row['netmask']} | "
            f"GW: {row['gateway']:<15} | Hosts: {row['first_host']} - {row['last_host']} | "
            f"Bcast: {row['broadcast']}"
        )


if __name__ == "__main__":
    main()
