import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from protocols import (
    analyze_rtp_stream,
    analyze_subnet,
    build_and_parse_icmpv4,
    compute_ospf_routes,
    compute_rip_routes,
    default_topology,
    resolve_dns_query,
    run_transport_benchmark,
    simulate_sdn_packet,
)

PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")


class NetPulseHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def log_message(self, format, *args):
        return

    def send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return self.send_json(200, {"status": "ok", "service": "netpulse"})
        if parsed.path == "/api/topology":
            return self.send_json(200, {"topology": default_topology()})
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            body = self.read_json_body()
        except Exception:
            return self.send_json(400, {"error": "Invalid JSON body"})

        try:
            if parsed.path == "/api/subnet":
                data = analyze_subnet(body.get("cidr", "192.168.10.0/24"), body.get("subnets", 4))
                return self.send_json(200, data)

            if parsed.path == "/api/routing":
                source = body.get("source", "R1")
                topo = body.get("topology") or default_topology()
                if source not in topo:
                    return self.send_json(400, {"error": "Unknown source router"})
                return self.send_json(200, {
                    "source": source,
                    "ospf": compute_ospf_routes(topo, source),
                    "rip": compute_rip_routes(topo, source),
                })

            if parsed.path == "/api/icmp":
                data = build_and_parse_icmpv4(
                    icmp_type=int(body.get("type", 8)),
                    code=int(body.get("code", 0)),
                    identifier=int(body.get("identifier", 1024)),
                    sequence=int(body.get("sequence", 1)),
                    payload_text=str(body.get("payload", "ACN-315321-Ping")),
                )
                return self.send_json(200, data)

            if parsed.path == "/api/transport":
                data = run_transport_benchmark(
                    packet_count=int(body.get("packet_count", 20)),
                    payload_size=int(body.get("payload_size", 512)),
                )
                return self.send_json(200, data)

            if parsed.path == "/api/dns":
                data = resolve_dns_query(
                    domain=str(body.get("domain", "portal.studentlab.local")),
                    record_type=str(body.get("record_type", "A")),
                )
                return self.send_json(200, data)

            if parsed.path == "/api/sdn":
                data = simulate_sdn_packet(
                    src_ip=str(body.get("src_ip", "10.0.0.1")),
                    dst_ip=str(body.get("dst_ip", "10.0.0.3")),
                    dst_port=int(body.get("dst_port", 80)),
                )
                return self.send_json(200, data)

            if parsed.path == "/api/rtp":
                drops = body.get("drop_sequences", [6, 14])
                data = analyze_rtp_stream(
                    total_packets=int(body.get("total_packets", 20)),
                    drop_sequences=drops,
                )
                return self.send_json(200, data)

            return self.send_json(404, {"error": "Endpoint not found"})
        except Exception as exc:
            return self.send_json(400, {"error": str(exc)})


def create_server(host="127.0.0.1", port=8080):
    return ThreadingHTTPServer((host, port), NetPulseHandler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    server = create_server("127.0.0.1", port)
    print(f"NetPulse ACN Dashboard running at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
