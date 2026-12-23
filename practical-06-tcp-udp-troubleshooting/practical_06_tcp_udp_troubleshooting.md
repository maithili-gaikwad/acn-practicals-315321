# Practical 06: TCP & UDP Connection Diagnostics and Troubleshooting

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO3 — Illustrate functions of Transport layer protocols
- **LLO 6.1:** Create and troubleshoot TCP and UDP connections

## 1. Aim
Configure, measure, and troubleshoot **TCP** and **UDP** connections using `netstat`, **Wireshark**, `iperf3`, and a live Python loopback socket benchmark (`tcp_udp_benchmark.py`).

---

## 2. TCP vs. UDP Key Differences

| Attribute | TCP (RFC 9293) | UDP (RFC 768) |
| :--- | :--- | :--- |
| Service Type | Connection-oriented, reliable byte stream | Connectionless, best-effort datagrams |
| Header Overhead | 20–60 bytes | 8 bytes (fixed) |
| Handshake | 3-Way Handshake (`SYN`, `SYN-ACK`, `ACK`) | None |
| Reliability & Ordering | Sequence numbers, ACKs, retransmissions | None (application-managed) |
| Congestion & Flow Control | Sliding window, Slow Start, AIMD, Fast Retransmit | None |
| Common Applications | HTTP/HTTPS (80/443), FTP (21), SSH (22), SMTP (25) | DNS (53), DHCP (67/68), RTP/VoIP, Video Streaming |

---

## 3. Diagnostic Tools & Commands

### `netstat` / `ss`
```bash
netstat -ano -p tcp
netstat -ano -p udp
```
Checks listening sockets (`LISTENING`), active flows (`ESTABLISHED`), and teardown states (`TIME_WAIT`, `CLOSE_WAIT` indicating unclosed sockets).

### Wireshark Filters
- TCP 3-way handshake: `tcp.flags.syn == 1`
- TCP retransmissions & bottlenecks: `tcp.analysis.retransmission || tcp.analysis.zero_window`
- UDP traffic on specific port: `udp.port == 5201`

### `iperf3` Throughput & Jitter Measurement
```bash
iperf3 -s
iperf3 -c 127.0.0.1 -t 10
iperf3 -c 127.0.0.1 -u -b 50M -t 10
```

---

## 4. Live Loopback TCP vs. UDP Benchmark Script
Run the included Python client/server benchmark to create live TCP and UDP sockets, measure the TCP 3-way handshake latency, round-trip times, jitter, throughput, and packet loss:

```bash
python tcp_udp_benchmark.py
```

## 5. Conclusion
Combining `netstat` state inspection, Wireshark packet analysis, and live TCP/UDP socket benchmarking isolates port exhaustion, connection resets (`RST`), congestion retransmissions, and UDP datagram loss.
