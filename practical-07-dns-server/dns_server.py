import socket
import struct
import threading


ZONE_A_RECORDS = {
    "dns.studentlab.local": "192.168.10.2",
    "portal.studentlab.local": "192.168.10.10",
    "ftp.studentlab.local": "192.168.10.20",
    "mail.studentlab.local": "192.168.10.25",
}


def encode_qname(domain):
    parts = domain.strip(".").split(".")
    return b"".join(bytes([len(p)]) + p.encode("ascii") for p in parts) + b"\x00"


def decode_qname(data, offset):
    labels = []
    while True:
        length = data[offset]
        offset += 1
        if length == 0:
            break
        labels.append(data[offset : offset + length].decode("ascii"))
        offset += length
    return ".".join(labels), offset


def build_dns_query(tx_id, domain):
    header = struct.pack("!HHHHHH", tx_id, 0x0100, 1, 0, 0, 0)
    question = encode_qname(domain) + struct.pack("!HH", 1, 1)
    return header + question


def build_dns_response(request):
    tx_id, _, qdcount, _, _, _ = struct.unpack("!HHHHHH", request[:12])
    domain, q_end = decode_qname(request, 12)
    qtype, qclass = struct.unpack("!HH", request[q_end : q_end + 4])
    question = request[12 : q_end + 4]
    ip_str = ZONE_A_RECORDS.get(domain.lower())

    if qtype == 1 and qclass == 1 and ip_str:
        flags = 0x8580
        header = struct.pack("!HHHHHH", tx_id, flags, qdcount, 1, 0, 0)
        answer = struct.pack("!HHHLH", 0xC00C, 1, 1, 300, 4) + socket.inet_aton(ip_str)
        return header + question + answer

    flags = 0x8583
    header = struct.pack("!HHHHHH", tx_id, flags, qdcount, 0, 0, 0)
    return header + question


def parse_dns_response(response):
    tx_id, flags, _, ancount, _, _ = struct.unpack("!HHHHHH", response[:12])
    rcode = flags & 0x000F
    domain, q_end = decode_qname(response, 12)
    answer_ip = None
    if ancount > 0:
        ans_start = q_end + 4
        rdata = response[ans_start + 12 : ans_start + 16]
        answer_ip = socket.inet_ntoa(rdata)
    return {"tx_id": tx_id, "domain": domain, "rcode": rcode, "ancount": ancount, "ip": answer_ip}


def run_self_test():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.settimeout(3.0)
    queries = ["portal.studentlab.local", "ftp.studentlab.local", "unknown.studentlab.local"]

    def serve():
        try:
            for _ in range(len(queries)):
                data, addr = sock.recvfrom(512)
                sock.sendto(build_dns_response(data), addr)
        finally:
            sock.close()

    t = threading.Thread(target=serve, daemon=True)
    t.start()

    print(f"=== RFC 1035 LOCAL UDP DNS SERVER TEST (127.0.0.1:{port}) ===")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cli:
        cli.settimeout(2.0)
        for idx, domain in enumerate(queries, start=1):
            pkt = build_dns_query(0x1000 + idx, domain)
            cli.sendto(pkt, ("127.0.0.1", port))
            resp, _ = cli.recvfrom(512)
            parsed = parse_dns_response(resp)
            status = "NOERROR" if parsed["rcode"] == 0 else "NXDOMAIN"
            print(f"  Query: {domain:<26} | Status: {status:<8} | Answer A: {parsed['ip']}")
    t.join(timeout=2)


if __name__ == "__main__":
    run_self_test()
