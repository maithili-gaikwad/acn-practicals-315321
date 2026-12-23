import struct


ICMP_DESCRIPTIONS = {
    (8, 0): "Echo Request (Ping)",
    (0, 0): "Echo Reply (Pong)",
    (3, 0): "Destination Network Unreachable",
    (3, 1): "Destination Host Unreachable",
    (3, 3): "Destination Port Unreachable",
    (11, 0): "Time Exceeded (TTL Expired in Transit)",
}


def compute_checksum(data):
    if len(data) % 2 == 1:
        data += b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) + data[i + 1]
        total += word
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def build_icmpv4(icmp_type, code, identifier, sequence, payload):
    header_zero = struct.pack("!BBHHH", icmp_type, code, 0, identifier, sequence)
    checksum = compute_checksum(header_zero + payload)
    return struct.pack("!BBHHH", icmp_type, code, checksum, identifier, sequence) + payload


def parse_icmpv4(packet):
    icmp_type, code, checksum, identifier, sequence = struct.unpack("!BBHHH", packet[:8])
    payload = packet[8:]
    valid = compute_checksum(packet) == 0
    return {
        "type": icmp_type,
        "code": code,
        "checksum": f"0x{checksum:04x}",
        "valid": valid,
        "identifier": identifier,
        "sequence": sequence,
        "payload_len": len(payload),
        "description": ICMP_DESCRIPTIONS.get((icmp_type, code), "Unknown ICMPv4"),
    }


def main():
    samples = [
        (8, 0, 1024, 1, b"ACN-Echo-Req-01"),
        (0, 0, 1024, 1, b"ACN-Echo-Req-01"),
        (3, 1, 0, 0, b"OrigIPHeader+8B"),
        (3, 3, 0, 0, b"ClosedUDPPort53"),
        (11, 0, 0, 0, b"TracerouteTTL00"),
    ]
    print("=== ICMPv4 CAPTURED PACKET DISSECTION TABLE ===")
    print(f"{'No':<3} | {'Type':<4} | {'Code':<4} | {'ID':<5} | {'Seq':<3} | {'Checksum':<8} | {'Valid':<5} | Description")
    print("-" * 82)
    for idx, (t, c, ident, seq, payload) in enumerate(samples, start=1):
        raw = build_icmpv4(t, c, ident, seq, payload)
        parsed = parse_icmpv4(raw)
        print(
            f"{idx:<3} | {parsed['type']:<4} | {parsed['code']:<4} | {parsed['identifier']:<5} | "
            f"{parsed['sequence']:<3} | {parsed['checksum']:<8} | {str(parsed['valid']):<5} | {parsed['description']}"
        )


if __name__ == "__main__":
    main()
