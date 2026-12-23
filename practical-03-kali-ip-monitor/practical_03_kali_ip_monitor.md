# Practical 03: Network Communication Script on Kali Linux (IP Layer Monitor)

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO1 — Analyze the packet structure of IPv4 and IPv6
- **LLO 3.1:** Develop and run a network communication script to monitor network communication at IP layer

## 1. Aim
Develop and execute a Python IP-layer packet monitoring script on **Kali Linux** that captures raw Ethernet/IP frames via `AF_PACKET` sockets, unpacks **IPv4 (20-byte header)** and **IPv6 (40-byte header)** fields, and logs protocol distribution and endpoints.

---

## 2. IPv4 vs. IPv6 Header Field Structure

| Attribute | IPv4 Header | IPv6 Header |
| :--- | :--- | :--- |
| Header Size | 20–60 bytes (variable via IHL) | 40 bytes (fixed base header) |
| Version Field | 4 bits (`0x4`) | 4 bits (`0x6`) |
| Address Length | 32 bits (`4 bytes`) | 128 bits (`16 bytes`) |
| Hop Control | TTL (8 bits) | Hop Limit (8 bits) |
| Upper Protocol Field | Protocol (`1=ICMP`, `6=TCP`, `17=UDP`) | Next Header (`6=TCP`, `17=UDP`, `58=ICMPv6`) |
| Header Checksum | Present (16 bits, recomputed per hop) | Removed (handled by L2/L4) |

---

## 3. Execution on Kali Linux

### Live Capture Mode (requires root privileges on Kali Linux)
```bash
chmod +x run_kali_monitor.sh
sudo bash run_kali_monitor.sh --live --count 10
```

### Verification / Sample Packet Decode Mode (Cross-Platform)
Decodes real raw binary IPv4 (TCP, UDP, ICMP) and IPv6 (TCP) packet headers without requiring raw-socket root permissions:

```bash
python ip_packet_monitor.py
```

---

## 4. Decoded Sample Output Summary

| Frame | Version | Source IP | Destination IP | Protocol / Next Header | TTL / Hop Limit | Total / Payload Len |
| :---: | :---: | :--- | :--- | :--- | :---: | :---: |
| 1 | IPv4 | `192.168.50.10` | `192.168.50.130` | `TCP (6)` | 64 | 60 bytes |
| 2 | IPv4 | `192.168.50.10` | `8.8.8.8` | `ICMP (1)` | 64 | 28 bytes |
| 3 | IPv4 | `192.168.50.10` | `192.168.50.2` | `UDP (17)` | 64 | 52 bytes |
| 4 | IPv6 | `2001:db8:10::10` | `2001:db8:10::20` | `TCP (6)` | 64 | 32 bytes payload |

## 5. Conclusion
The Kali Linux IP-layer monitor parses raw binary headers at the network layer, verifying IPv4 header fields (Version, IHL, Total Length, Identification, Flags/Offset, TTL, Protocol, Checksum) alongside IPv6 fixed-header fields (Version, Traffic Class, Flow Label, Payload Length, Next Header, Hop Limit).
