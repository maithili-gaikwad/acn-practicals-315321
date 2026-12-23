# NetPulse — Network Protocol Simulator, Packet Analyzer & Diagnostics Dashboard

Interactive Python + Web dashboard developed for **Advance Computer Network (Course Code: 315321)**, MSBTE Semester 5 (K Scheme).

## Capabilities
- **Unit I (Network Layer):** IPv4 and IPv6 CIDR subnetting, host range calculation, and class/mask analysis
- **Unit II (Routing & ICMP):** OSPF (Dijkstra shortest-path) vs. RIPv2 (Bellman-Ford hop-count) routing table comparison and RFC 1071 ICMPv4 packet crafting/checksum verification
- **Unit III (Transport Layer):** Live loopback TCP and UDP socket latency, jitter, and 3-way handshake benchmark
- **Unit IV (Application Layer):** Step-by-step DNS zone resolution tracer (`A`, `AAAA`, `CNAME`, `MX`, `NS`)
- **Unit V (SDN & Multimedia):** OpenFlow 1.3 priority flow-table packet evaluator and RFC 3550 RTP jitter/loss/MOS stream analyzer

## Run Locally (Zero External Dependencies)

```bash
cd microproject-network-monitor-analyzer
python server.py
```

Open `http://127.0.0.1:8080` in your browser.

## Run Automated Tests

```bash
python -m unittest test_netpulse.py -v
```
