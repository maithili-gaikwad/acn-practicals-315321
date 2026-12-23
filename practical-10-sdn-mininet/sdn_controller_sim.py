class OpenFlowController:
    def __init__(self):
        self.blocked_ports = {23}
        self.host_ports = {
            "10.0.0.1": "eth1 (S2->h1)",
            "10.0.0.2": "eth2 (S2->h2)",
            "10.0.0.3": "eth3 (S3->h3)",
            "10.0.0.4": "eth4 (S3->h4)",
        }

    def handle_packet_in(self, switch, packet):
        if packet["dst_port"] in self.blocked_ports:
            rule = {
                "priority": 200,
                "match": {"dst_port": packet["dst_port"]},
                "action": "DROP",
                "hits": 0,
            }
            switch.install_flow(rule)
            return "FLOW_MOD -> DROP (Security Policy)"
        out_port = self.host_ports.get(packet["dst_ip"], "FLOOD")
        rule = {
            "priority": 100,
            "match": {"dst_ip": packet["dst_ip"], "dst_port": packet["dst_port"]},
            "action": f"OUTPUT:{out_port}",
            "hits": 0,
        }
        switch.install_flow(rule)
        return f"FLOW_MOD -> OUTPUT:{out_port}"


class OpenFlowSwitch:
    def __init__(self, dpid, controller):
        self.dpid = dpid
        self.controller = controller
        self.flows = [{"priority": 0, "match": {}, "action": "CONTROLLER", "hits": 0}]

    def install_flow(self, rule):
        self.flows.append(rule)
        self.flows.sort(key=lambda r: r["priority"], reverse=True)

    def matches(self, rule_match, packet):
        for k, v in rule_match.items():
            if packet.get(k) != v:
                return False
        return True

    def process_packet(self, packet):
        for rule in self.flows:
            if self.matches(rule["match"], packet):
                rule["hits"] += 1
                if rule["action"] == "CONTROLLER":
                    decision = self.controller.handle_packet_in(self, packet)
                    return ("TABLE_MISS -> PACKET_IN", decision)
                return ("FLOW_HIT (Data Plane)", rule["action"])
        return ("DROP", "No matching rule")


def main():
    ctrl = OpenFlowController()
    sw = OpenFlowSwitch("0000000000000001", ctrl)

    packets = [
        {"src_ip": "10.0.0.1", "dst_ip": "10.0.0.3", "dst_port": 80},
        {"src_ip": "10.0.0.1", "dst_ip": "10.0.0.3", "dst_port": 80},
        {"src_ip": "10.0.0.2", "dst_ip": "10.0.0.4", "dst_port": 23},
        {"src_ip": "10.0.0.1", "dst_ip": "10.0.0.4", "dst_port": 23},
        {"src_ip": "10.0.0.3", "dst_ip": "10.0.0.2", "dst_port": 443},
        {"src_ip": "10.0.0.3", "dst_ip": "10.0.0.2", "dst_port": 443},
    ]

    print("=== OPENFLOW 1.3 SDN CONTROLLER & SWITCH SIMULATION ===")
    for idx, pkt in enumerate(packets, start=1):
        stage, action = sw.process_packet(pkt)
        print(
            f"Pkt {idx}: {pkt['src_ip']} -> {pkt['dst_ip']}:{pkt['dst_port']:<3} | "
            f"{stage:<24} | {action}"
        )

    print("\n=== INSTALLED OPENFLOW TABLE ON S1 ===")
    for r in sw.flows:
        print(f"  Priority: {r['priority']:<3} | Match: {str(r['match']):<42} | Action: {r['action']:<22} | Hits: {r['hits']}")


if __name__ == "__main__":
    main()
