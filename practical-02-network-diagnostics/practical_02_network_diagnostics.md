# Practical 02: Network Troubleshooting Using Diagnostic Tools

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO1 — Analyze the packet structure of IPv4 and IPv6
- **LLO 2.1:** Troubleshoot network problems

## 1. Aim
Identify, diagnose, and resolve Layer 1–Layer 3 connectivity issues using `ping`, `tracert`/`traceroute`, `arp`, `ipconfig`/`ip`, and Cisco IOS `show` and `debug` commands.

---

## 2. Diagnostic Commands and Purpose

| Command | Platform | Diagnostic Purpose |
| :--- | :--- | :--- |
| `ping <host>` | Windows / Linux / IOS | Verifies Layer 3 IP reachability, packet loss, and Round-Trip Time (RTT) via ICMP Echo |
| `tracert <host>` / `traceroute <host>` | Windows / Linux | Maps hop-by-hop path and isolates routing loops or drop points using incrementing IP TTL |
| `arp -a` | Windows / Linux | Displays IP-to-MAC address resolution cache to identify ARP spoofing or L2 mismatches |
| `show ip interface brief` | Cisco IOS | Verifies interface IP addresses, Layer 1 Status, and Layer 2 Protocol (`up/up` vs `administratively down`) |
| `show ip route` | Cisco IOS | Inspects connected, static, and dynamic routing table entries and default gateway |
| `debug ip icmp` / `debug ip packet` | Cisco IOS | Prints real-time router ICMP and packet forwarding events (disable afterwards with `undebug all`) |

---

## 3. Troubleshooting Scenarios and Resolutions

### Scenario 1: Host Cannot Reach Remote Subnet (`Destination Host Unreachable`)
- **Symptoms:** `ping 192.168.50.70` from `192.168.50.10/26` returns `Reply from 192.168.50.1: Destination host unreachable`.
- **Diagnosis:**
  - `show ip interface brief` on Router `R1` shows `GigabitEthernet0/1` (`192.168.50.65`) in state `administratively down / down`.
- **Resolution:**
  ```text
  configure terminal
  interface GigabitEthernet0/1
   no shutdown
  end
  ```
- **Verification:** `show ip interface brief` transitions to `up / up`; subsequent `ping 192.168.50.70` achieves 0% packet loss.

### Scenario 2: High Latency / Routing Loop Between Two Routers
- **Symptoms:** `tracert 10.20.0.5` alternates repeatedly between `10.0.12.1` and `10.0.12.2` until `TTL expired in transit`.
- **Diagnosis:**
  - `show ip route` reveals mutually pointing static routes (`R1 -> R2` and `R2 -> R1`) for `10.20.0.0/24`.
- **Resolution:** Remove the incorrect static route on `R2` (`no ip route 10.20.0.0 255.255.255.0 10.0.12.1`) and point it to the actual next hop `10.0.23.3`.

### Scenario 3: DNS Failure vs. IP Connectivity Failure
- **Symptoms:** `ping example.com` fails with `could not find host`, while `ping 192.168.50.1` succeeds.
- **Diagnosis:** Layer 3 IP connectivity works, isolating the fault to DNS server configuration (`ipconfig /all` shows missing or unreachable DNS server).
- **Resolution:** Configure valid DNS resolver IP (`192.168.50.130` or `8.8.8.8`) and flush cache (`ipconfig /flushdns`).

---

## 4. Automated Diagnostic & Cisco Log Analyzer Script
Run the included Python troubleshooting script to execute local socket/loopback health probes and automatically diagnose sample `show` and `debug` router outputs:

```bash
python network_diagnostics.py
```

## 5. Conclusion
A structured bottom-up methodology (`show ip interface brief` → `ping` local gateway → `tracert` remote path → `show ip route` → `debug ip icmp`) rapidly isolates Layer 1–3 faults and verifies recovery.
