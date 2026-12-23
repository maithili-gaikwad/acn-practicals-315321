import http.client
import json
import threading
import unittest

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
from server import create_server


class TestNetPulseProtocols(unittest.TestCase):
    def test_ipv4_and_ipv6_subnetting(self):
        v4 = analyze_subnet("192.168.10.0/24", 4)
        self.assertEqual(v4["version"], 4)
        self.assertEqual(v4["usable_hosts"], 254)
        self.assertEqual(len(v4["subnets"]), 4)
        self.assertEqual(v4["subnets"][0]["cidr"], "192.168.10.0/26")

        v6 = analyze_subnet("2001:db8:acad::/48", 4)
        self.assertEqual(v6["version"], 6)
        self.assertEqual(v6["subnets"][0]["cidr"], "2001:db8:acad::/50")

    def test_ospf_and_rip_routing(self):
        topo = default_topology()
        ospf = {r["destination"]: r for r in compute_ospf_routes(topo, "R1")}
        self.assertEqual(ospf["R3"]["cost"], 15)
        self.assertEqual(ospf["R3"]["path"], ["R1", "R2", "R3"])
        self.assertEqual(ospf["R5"]["cost"], 27)

        rip = compute_rip_routes(topo, "R1")
        rip_map = {r["destination"]: r for r in rip["routes"]}
        self.assertEqual(rip_map["R3"]["hops"], 1)
        self.assertEqual(rip_map["R5"]["hops"], 2)

    def test_icmpv4_packet_and_checksum(self):
        pkt = build_and_parse_icmpv4(8, 0, 500, 3, "PingTest")
        self.assertEqual(pkt["type"], 8)
        self.assertEqual(pkt["type_name"], "Echo Request")
        self.assertTrue(pkt["checksum_valid"])
        self.assertEqual(pkt["total_bytes"], 16)

    def test_live_tcp_and_udp_benchmark(self):
        res = run_transport_benchmark(packet_count=10, payload_size=256)
        self.assertEqual(res["tcp"]["delivered"], 10)
        self.assertEqual(res["udp"]["delivered"], 10)
        self.assertEqual(res["tcp"]["loss_percent"], 0.0)

    def test_dns_sdn_and_rtp(self):
        dns = resolve_dns_query("portal.studentlab.local", "A")
        self.assertTrue(dns["found"])
        self.assertEqual(dns["value"], "192.168.10.10")

        blocked = simulate_sdn_packet("10.0.0.1", "10.0.0.2", 23)
        self.assertEqual(blocked["matched_rule"]["action"], "DROP")

        rtp = analyze_rtp_stream(total_packets=20, drop_sequences=[5, 12])
        self.assertEqual(rtp["received_packets"], 18)
        self.assertEqual(rtp["lost_packets"], 2)


class TestNetPulseHTTPServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, path, payload):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request(
                "POST",
                path,
                body=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    def test_api_endpoints(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request("GET", "/api/health")
            resp = conn.getresponse()
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read().decode("utf-8"))["status"], "ok")
        finally:
            conn.close()

        status, sub = self.post("/api/subnet", {"cidr": "10.0.0.0/24", "subnets": 2})
        self.assertEqual(status, 200)
        self.assertEqual(len(sub["subnets"]), 2)

        status, rt = self.post("/api/routing", {"source": "R1"})
        self.assertEqual(status, 200)
        self.assertEqual(len(rt["ospf"]), 5)

        status, icmp = self.post("/api/icmp", {"type": 8, "payload": "Hello"})
        self.assertEqual(status, 200)
        self.assertTrue(icmp["checksum_valid"])

        status, dns = self.post("/api/dns", {"domain": "mail.studentlab.local", "record_type": "MX"})
        self.assertEqual(status, 200)
        self.assertTrue(dns["found"])


if __name__ == "__main__":
    unittest.main()
