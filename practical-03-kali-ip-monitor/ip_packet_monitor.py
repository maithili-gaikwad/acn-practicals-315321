import ipaddress
import socket
import struct
import sys


PROTOCOL_NAMES = {
    1: "ICMP",
    6: "TCP",
    17: "UDP",
    58: "ICMPv6",
    89: "OSPF",
}


def decode_ipv4_header(raw_bytes):
    if len(raw_bytes) < 20:
        raise ValueError("Packet shorter than 20-byte IPv4 header")
    ver_ihl, tos, total_len, ident, flags_frag, ttl, proto, checksum, src, dst = struct.unpack(
        "!BBHHHBBH4s4s", raw_bytes[:20]
    )
    version = ver_ihl >> 4
    ihl_bytes = (ver_ihl & 0x0F) * 4
    flags = flags_frag >> 13
    frag_offset = flags_frag & 0x1FFF
    return {
        "version": version,
        "ihl_bytes": ihl_bytes,
        "tos": tos,
        "total_length": total_len,
        "identification": ident,
        "flags": flags,
        "fragment_offset": frag_offset,
        "ttl": ttl,
        "protocol": proto,
        "protocol_name": PROTOCOL_NAMES.get(proto, f"PROTO-{proto}"),
        "header_checksum": f"0x{checksum:04x}",
        "src_ip": str(ipaddress.IPv4Address(src)),
        "dst_ip": str(ipaddress.IPv4Address(dst)),
    }


def decode_ipv6_header(raw_bytes):
    if len(raw_bytes) < 40:
        raise ValueError("Packet shorter than 40-byte IPv6 header")
    v_tc_fl, payload_len, next_hdr, hop_limit, src, dst = struct.unpack(
        "!IHBB16s16s", raw_bytes[:40]
    )
    version = (v_tc_fl >> 28) & 0x0F
    traffic_class = (v_tc_fl >> 20) & 0xFF
    flow_label = v_tc_fl & 0xFFFFF
    return {
        "version": version,
        "traffic_class": traffic_class,
        "flow_label": flow_label,
        "payload_length": payload_len,
        "next_header": next_hdr,
        "protocol_name": PROTOCOL_NAMES.get(next_hdr, f"NEXT-{next_hdr}"),
        "hop_limit": hop_limit,
        "src_ip": str(ipaddress.IPv6Address(src)),
        "dst_ip": str(ipaddress.IPv6Address(dst)),
    }


def build_sample_packets():
    v4_tcp = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, 60, 0x1C46, 0x4000, 64, 6, 0xB1E6,
        socket.inet_aton("192.168.50.10"),
        socket.inet_aton("192.168.50.130"),
    )
    v4_icmp = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, 28, 0x2201, 0x0000, 64, 1, 0x3D12,
        socket.inet_aton("192.168.50.10"),
        socket.inet_aton("8.8.8.8"),
    )
    v4_udp = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, 52, 0x2202, 0x4000, 64, 17, 0x7A44,
        socket.inet_aton("192.168.50.10"),
        socket.inet_aton("192.168.50.2"),
    )
    v6_tcp = struct.pack(
        "!IHBB16s16s",
        (6 << 28) | 0x00123,
        32,
        6,
        64,
        ipaddress.IPv6Address("2001:db8:10::10").packed,
        ipaddress.IPv6Address("2001:db8:10::20").packed,
    )
    return [v4_tcp, v4_icmp, v4_udp, v6_tcp]


def decode_ip_packet(raw_ip_bytes):
    version = raw_ip_bytes[0] >> 4
    if version == 4:
        return decode_ipv4_header(raw_ip_bytes)
    if version == 6:
        return decode_ipv6_header(raw_ip_bytes)
    raise ValueError(f"Unsupported IP version: {version}")


def capture_live_kali(packet_limit=10):
    if not hasattr(socket, "AF_PACKET"):
        raise RuntimeError("AF_PACKET raw capture requires Linux (Kali Linux) with root privileges")
    sniffer = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(0x0003))
    captured = 0
    try:
        while captured < packet_limit:
            frame, _ = sniffer.recvfrom(65535)
            eth_proto = struct.unpack("!H", frame[12:14])[0]
            if eth_proto in (0x0800, 0x86DD):
                info = decode_ip_packet(frame[14:])
                captured += 1
                print(f"[{captured}] IPv{info['version']} {info['src_ip']} -> {info['dst_ip']} ({info['protocol_name']})")
    finally:
        sniffer.close()


def main():
    if "--live" in sys.argv:
        limit = 10
        if "--count" in sys.argv:
            idx = sys.argv.index("--count")
            if idx + 1 < len(sys.argv):
                limit = int(sys.argv[idx + 1])
        capture_live_kali(limit)
        return

    print("=== IP LAYER PACKET MONITOR (DECODE VERIFICATION MODE) ===")
    counts = {}
    for idx, pkt in enumerate(build_sample_packets(), start=1):
        info = decode_ip_packet(pkt)
        proto = info["protocol_name"]
        counts[proto] = counts.get(proto, 0) + 1
        if info["version"] == 4:
            print(
                f"Frame {idx} | IPv4 | {info['src_ip']:<15} -> {info['dst_ip']:<15} | "
                f"Proto: {proto:<6} | TTL: {info['ttl']:<3} | Len: {info['total_length']}B | IHL: {info['ihl_bytes']}B"
            )
        else:
            print(
                f"Frame {idx} | IPv6 | {info['src_ip']:<15} -> {info['dst_ip']:<15} | "
                f"NextHdr: {proto:<6} | HopLimit: {info['hop_limit']:<3} | Payload: {info['payload_length']}B"
            )
    print("Protocol Summary:", counts)


if __name__ == "__main__":
    main()
