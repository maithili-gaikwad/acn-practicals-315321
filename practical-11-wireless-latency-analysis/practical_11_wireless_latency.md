# Practical 11: Wireless Latency, Packet Loss & Network Bottleneck Analysis

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO5 — Work with various Wireless Networking Technologies
- **LLO 11.1:** Measure latency and connectivity of wireless network

## 1. Aim
1. Measure hop-by-hop latency (RTT), jitter, and packet loss over time on a wireless network using PingPlotter / continuous ICMP probes.
2. Analyze captured packets using Wireshark diagnostic filters to pinpoint wireless and transport-layer performance bottlenecks.

---

## 2. Part A: Multi-Hop Latency & Packet Loss Analysis (PingPlotter Methodology)

| Hop | Node / Role | IP Address | Min RTT (ms) | Avg RTT (ms) | Max RTT (ms) | Jitter (ms) | Packet Loss (%) | Bottleneck Assessment |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | Wireless AP / Gateway | `192.168.1.1` | 1.8 | 4.6 | 14.2 | 2.9 | 0.0% | Healthy Wi-Fi hop (mild RF contention spike) |
| 2 | Campus Core Router | `10.10.0.1` | 4.0 | 6.8 | 12.1 | 1.6 | 0.0% | Clean wired backbone |
| 3 | ISP Access Concentrator | `103.42.10.1` | 18.5 | 48.2 | 124.0 | 24.5 | **8.0%** | **Congestion bottleneck (high jitter & loss)** |
| 4 | Target Cloud Server | `93.184.216.34` | 24.0 | 55.4 | 132.5 | 25.1 | **8.0%** | Loss inherited from Hop 3 |

Key Diagnostic Rule: Loss occurring at Hop 3 that persists identically through Hop 4 confirms a real forwarding bottleneck at Hop 3 rather than ICMP rate limiting on an intermediate router.

---

## 3. Part B: Wireshark Bottleneck Detection Filters

| Bottleneck Symptom | Wireshark Display Filter | Root Cause Indicated |
| :--- | :--- | :--- |
| TCP Retransmissions | `tcp.analysis.retransmission` | Packet drops on congested wireless/ISP hop |
| Duplicate ACKs | `tcp.analysis.duplicate_ack` | Out-of-order delivery or missing segment triggering Fast Retransmit |
| Receiver Buffer Full | `tcp.analysis.zero_window` | Receiving application too slow to drain TCP socket buffer |
| Wi-Fi Layer-2 Retries | `wlan.fc.retry == 1` | Weak RSSI, co-channel interference, or hidden node collisions |
| High DNS Setup Delay | `dns.time > 0.1` | Slow recursive DNS server delaying initial web page load |

---

## 4. Programmatic Latency & Bottleneck Analyzer
Run `latency_bottleneck_analyzer.py` to compute live loopback RTT/jitter statistics, evaluate multi-hop PingPlotter traces for bottleneck isolation, and classify Wireshark packet anomalies:

```bash
python latency_bottleneck_analyzer.py
```

## 5. Conclusion
Correlating time-series hop latency/loss charts with Wireshark TCP and 802.11 retry filters cleanly distinguishes local Wi-Fi interference, ISP link congestion, and endpoint receiver buffer exhaustion.
