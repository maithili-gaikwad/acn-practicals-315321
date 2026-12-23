import ipaddress
import math
import socket
import struct
import threading
import time


def analyze_subnet(cidr_str, required_subnets=1):
    network = ipaddress.ip_network(cidr_str.strip(), strict=False)
    result = {
        "input": cidr_str.strip(),
        "version": network.version,
        "network_address": str(network.network_address),
        "prefix_length": network.prefixlen,
        "netmask": str(network.netmask),
        "total_addresses": network.num_addresses,
        "is_private": network.is_private,
    }
    if network.version == 4:
        result["broadcast_address"] = str(network.broadcast_address)
        result["hostmask"] = str(network.hostmask)
        hosts = list(network.hosts()) if network.num_addresses <= 65536 else None
        usable = max(0, network.num_addresses - 2) if network.prefixlen < 31 else network.num_addresses
        result["usable_hosts"] = usable
        if hosts:
            result["first_usable"] = str(hosts[0])
            result["last_usable"] = str(hosts[-1])
        else:
            result["first_usable"] = str(network.network_address + 1) if usable else str(network.network_address)
            result["last_usable"] = str(network.broadcast_address - 1) if usable else str(network.broadcast_address)
        first_octet = int(str(network.network_address).split(".")[0])
        if first_octet < 128:
            result["ip_class"] = "A"
        elif first_octet < 192:
            result["ip_class"] = "B"
        elif first_octet < 224:
            result["ip_class"] = "C"
        elif first_octet < 240:
            result["ip_class"] = "D"
        else:
            result["ip_class"] = "E"
    else:
        result["compressed"] = network.compressed
        result["exploded"] = network.exploded
        result["usable_hosts"] = network.num_addresses

    count = max(1, int(required_subnets))
    extra_bits = 0 if count <= 1 else math.ceil(math.log2(count))
    new_prefix = network.prefixlen + extra_bits
    max_prefix = 32 if network.version == 4 else 128
    subnets = []
    if new_prefix <= max_prefix:
        for idx, sub in enumerate(network.subnets(new_prefix=new_prefix)):
            if idx >= 16:
                break
            entry = {
                "subnet_id": idx + 1,
                "cidr": str(sub),
                "network": str(sub.network_address),
                "netmask": str(sub.netmask),
                "addresses": sub.num_addresses,
            }
            if network.version == 4:
                entry["broadcast"] = str(sub.broadcast_address)
                entry["usable"] = max(0, sub.num_addresses - 2) if sub.prefixlen < 31 else sub.num_addresses
            subnets.append(entry)
    result["subnets"] = subnets
    return result


def compute_ospf_routes(graph, source):
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    unvisited = set(graph.keys())

    while unvisited:
        current = min(unvisited, key=lambda n: dist[n])
        if dist[current] == float("inf"):
            break
        unvisited.remove(current)
        for neighbor, cost in graph[current].items():
            alt = dist[current] + cost
            if alt < dist[neighbor]:
                dist[neighbor] = alt
                prev[neighbor] = current

    table = []
    for dest in sorted(graph.keys()):
        if dest == source:
            table.append({"destination": dest, "next_hop": "DIRECT", "cost": 0, "path": [source]})
            continue
        path = []
        cursor = dest
        while cursor is not None:
            path.append(cursor)
            cursor = prev[cursor]
        path.reverse()
        if not path or path[0] != source:
            table.append({"destination": dest, "next_hop": "UNREACHABLE", "cost": None, "path": []})
        else:
            table.append({
                "destination": dest,
                "next_hop": path[1] if len(path) > 1 else dest,
                "cost": dist[dest],
                "path": path,
            })
    return table


def compute_rip_routes(graph, source):
    nodes = list(graph.keys())
    tables = {n: {d: (0 if d == n else 16, None if d != n else n) for d in nodes} for n in nodes}
    for n in nodes:
        for nb in graph[n]:
            tables[n][nb] = (1, nb)

    rounds = 0
    for _ in range(len(nodes)):
        changed = False
        rounds += 1
        for u in nodes:
            for nb in graph[u]:
                for dest in nodes:
                    nb_hops, _ = tables[nb][dest]
                    candidate = min(16, nb_hops + 1)
                    if candidate < tables[u][dest][0]:
                        tables[u][dest] = (candidate, nb)
                        changed = True
        if not changed:
            break

    rows = []
    for dest in sorted(nodes):
        hops, next_hop = tables[source][dest]
        rows.append({
            "destination": dest,
            "next_hop": "DIRECT" if dest == source else (next_hop or "UNREACHABLE"),
            "hops": hops,
            "reachable": hops < 16,
        })
    return {"convergence_rounds": rounds, "routes": rows}


def default_topology():
    return {
        "R1": {"R2": 10, "R3": 25},
        "R2": {"R1": 10, "R3": 5, "R4": 15},
        "R3": {"R1": 25, "R2": 5, "R4": 8, "R5": 12},
        "R4": {"R2": 15, "R3": 8, "R5": 4},
        "R5": {"R3": 12, "R4": 4},
    }


def rfc1071_checksum(data):
    if len(data) % 2 == 1:
        data += b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) + data[i + 1]
        total += word
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def build_and_parse_icmpv4(icmp_type=8, code=0, identifier=1234, sequence=1, payload_text="NetPulse-ICMP"):
    payload = payload_text.encode("utf-8")
    header_no_cs = struct.pack("!BBHHH", icmp_type, code, 0, identifier, sequence)
    checksum = rfc1071_checksum(header_no_cs + payload)
    packet = struct.pack("!BBHHH", icmp_type, code, checksum, identifier, sequence) + payload

    p_type, p_code, p_cs, p_id, p_seq = struct.unpack("!BBHHH", packet[:8])
    verify_sum = rfc1071_checksum(packet)
    type_names = {
        0: "Echo Reply",
        3: "Destination Unreachable",
        5: "Redirect",
        8: "Echo Request",
        11: "Time Exceeded",
    }
    return {
        "type": p_type,
        "type_name": type_names.get(p_type, "Other"),
        "code": p_code,
        "checksum_hex": f"0x{p_cs:04x}",
        "checksum_valid": verify_sum == 0,
        "identifier": p_id,
        "sequence": p_seq,
        "payload_bytes": len(payload),
        "total_bytes": len(packet),
        "raw_hex": packet.hex(),
    }


def run_transport_benchmark(packet_count=20, payload_size=512):
    count = max(1, min(100, int(packet_count)))
    size = max(16, min(4096, int(payload_size)))
    payload = b"N" * size

    tcp_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_server.bind(("127.0.0.1", 0))
    tcp_port = tcp_server.getsockname()[1]
    tcp_server.listen(1)

    def serve_tcp():
        conn, _ = tcp_server.accept()
        with conn:
            for _ in range(count):
                received = b""
                while len(received) < size:
                    chunk = conn.recv(size - len(received))
                    if not chunk:
                        break
                    received += chunk
                conn.sendall(received)
        tcp_server.close()

    t_tcp = threading.Thread(target=serve_tcp, daemon=True)
    t_tcp.start()

    tcp_rtts = []
    t0 = time.perf_counter()
    with socket.create_connection(("127.0.0.1", tcp_port), timeout=5) as cli:
        handshake_ms = (time.perf_counter() - t0) * 1000.0
        for _ in range(count):
            s0 = time.perf_counter()
            cli.sendall(payload)
            echoed = b""
            while len(echoed) < size:
                chunk = cli.recv(size - len(echoed))
                if not chunk:
                    break
                echoed += chunk
            tcp_rtts.append((time.perf_counter() - s0) * 1000.0)
    t_tcp.join(timeout=2)

    udp_server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_server.bind(("127.0.0.1", 0))
    udp_port = udp_server.getsockname()[1]
    udp_server.settimeout(3)

    def serve_udp():
        try:
            for _ in range(count):
                data, addr = udp_server.recvfrom(size + 64)
                udp_server.sendto(data, addr)
        except OSError:
            pass
        finally:
            udp_server.close()

    t_udp = threading.Thread(target=serve_udp, daemon=True)
    t_udp.start()

    udp_rtts = []
    udp_lost = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ucli:
        ucli.settimeout(1.0)
        for _ in range(count):
            s0 = time.perf_counter()
            ucli.sendto(payload, ("127.0.0.1", udp_port))
            try:
                ucli.recvfrom(size + 64)
                udp_rtts.append((time.perf_counter() - s0) * 1000.0)
            except socket.timeout:
                udp_lost += 1
    t_udp.join(timeout=2)

    def stats(values):
        if not values:
            return {"avg_ms": 0.0, "min_ms": 0.0, "max_ms": 0.0, "jitter_ms": 0.0}
        diffs = [abs(values[i] - values[i - 1]) for i in range(1, len(values))]
        return {
            "avg_ms": round(sum(values) / len(values), 3),
            "min_ms": round(min(values), 3),
            "max_ms": round(max(values), 3),
            "jitter_ms": round(sum(diffs) / len(diffs), 3) if diffs else 0.0,
        }

    return {
        "packet_count": count,
        "payload_bytes": size,
        "tcp": {
            "handshake_ms": round(handshake_ms, 3),
            "delivered": len(tcp_rtts),
            "loss_percent": 0.0,
            **stats(tcp_rtts),
        },
        "udp": {
            "delivered": len(udp_rtts),
            "lost": udp_lost,
            "loss_percent": round((udp_lost / count) * 100.0, 2),
            **stats(udp_rtts),
        },
    }


DNS_ZONE = {
    "portal.studentlab.local": {"A": "192.168.10.10", "AAAA": "2001:db8:10::10", "TTL": 300},
    "dns.studentlab.local": {"A": "192.168.10.2", "NS": "dns.studentlab.local", "TTL": 600},
    "ftp.studentlab.local": {"A": "192.168.10.20", "CNAME": "files.studentlab.local", "TTL": 300},
    "mail.studentlab.local": {"A": "192.168.10.25", "MX": "10 mail.studentlab.local", "TTL": 300},
    "sdn.studentlab.local": {"A": "10.0.0.100", "TTL": 120},
}


def resolve_dns_query(domain, record_type="A"):
    q = domain.strip().lower().rstrip(".")
    rtype = record_type.strip().upper()
    steps = [
        {"stage": "1. Local Resolver Cache", "detail": f"Lookup {q} ({rtype}) in stub cache -> MISS"},
        {"stage": "2. Root Server (.)", "detail": "Referred to .local authoritative lab zone"},
        {"stage": "3. Authoritative Server (dns.studentlab.local)", "detail": f"Querying zone db.studentlab.local for {q}"},
    ]
    entry = DNS_ZONE.get(q)
    if entry and rtype in entry:
        steps.append({"stage": "4. Resolution Result", "detail": f"ANSWER: {q} {entry['TTL']} IN {rtype} {entry[rtype]}"})
        return {"found": True, "domain": q, "type": rtype, "value": entry[rtype], "ttl": entry["TTL"], "steps": steps}
    steps.append({"stage": "4. Resolution Result", "detail": "NXDOMAIN / Record Not Found"})
    return {"found": False, "domain": q, "type": rtype, "value": None, "ttl": 0, "steps": steps}


def simulate_sdn_packet(src_ip, dst_ip, dst_port):
    flow_table = [
        {"priority": 200, "match": {"dst_port": 23}, "action": "DROP", "reason": "Security policy blocks Telnet (port 23)"},
        {"priority": 150, "match": {"dst_ip": "10.0.0.1"}, "action": "OUTPUT:port1", "reason": "Forward to Host H1 on Switch S1"},
        {"priority": 150, "match": {"dst_ip": "10.0.0.2"}, "action": "OUTPUT:port2", "reason": "Forward to Host H2 on Switch S1"},
        {"priority": 120, "match": {"dst_ip": "10.0.0.3"}, "action": "OUTPUT:port3 (S2)", "reason": "Forward across trunk to Switch S2 -> H3"},
        {"priority": 100, "match": {"dst_port": 80}, "action": "OUTPUT:port4 (HTTP-Proxy)", "reason": "Steer HTTP traffic through inspection port"},
        {"priority": 0, "match": {}, "action": "CONTROLLER (PACKET_IN)", "reason": "Table-miss sent to OpenFlow 1.3 controller"},
    ]
    port = int(dst_port)
    for rule in sorted(flow_table, key=lambda r: r["priority"], reverse=True):
        m = rule["match"]
        if "dst_port" in m and m["dst_port"] != port:
            continue
        if "dst_ip" in m and m["dst_ip"] != dst_ip.strip():
            continue
        return {
            "packet": {"src_ip": src_ip.strip(), "dst_ip": dst_ip.strip(), "dst_port": port},
            "matched_rule": rule,
            "flow_table": flow_table,
        }
    return {"packet": {"src_ip": src_ip, "dst_ip": dst_ip, "dst_port": port}, "matched_rule": flow_table[-1], "flow_table": flow_table}


def analyze_rtp_stream(total_packets=20, drop_sequences=None):
    drops = set(drop_sequences or [6, 14])
    ssrc = 0x1A2B3C4D
    clock_rate = 90000
    frame_step = 3000
    packets = []
    arrival_ms = 0.0
    prev_transit = None
    jitter = 0.0
    received_seqs = []

    for i in range(1, max(2, int(total_packets)) + 1):
        timestamp = i * frame_step
        v_p_x_cc = (2 << 6)
        m_pt = 96
        header = struct.pack("!BBHII", v_p_x_cc, m_pt, i, timestamp, ssrc)
        network_jitter_ms = (i % 5) * 1.4
        arrival_ms += 33.33 + network_jitter_ms
        if i in drops:
            continue
        received_seqs.append(i)
        arrival_ts = arrival_ms * (clock_rate / 1000.0)
        transit = arrival_ts - timestamp
        if prev_transit is not None:
            d = abs(transit - prev_transit)
            jitter += (d - jitter) / 16.0
        prev_transit = transit
        packets.append({
            "seq": i,
            "timestamp": timestamp,
            "payload_type": 96,
            "ssrc": f"0x{ssrc:08x}",
            "header_hex": header.hex(),
            "arrival_ms": round(arrival_ms, 2),
        })

    expected = max(received_seqs) - min(received_seqs) + 1 if received_seqs else 0
    lost = max(0, expected - len(received_seqs))
    jitter_ms = round((jitter / clock_rate) * 1000.0, 3)
    return {
        "ssrc": f"0x{ssrc:08x}",
        "clock_rate_hz": clock_rate,
        "sent_packets": int(total_packets),
        "received_packets": len(received_seqs),
        "lost_packets": lost,
        "packet_loss_percent": round((lost / max(1, int(total_packets))) * 100.0, 2),
        "interarrival_jitter_ms": jitter_ms,
        "mos_estimate": round(max(1.0, min(4.5, 4.4 - (lost * 0.15) - (jitter_ms * 0.02))), 2),
        "sample_packets": packets[:8],
    }
