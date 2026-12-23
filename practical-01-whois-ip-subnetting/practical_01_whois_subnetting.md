# Practical 01: WHOIS IP Allocation Lookup & Subnet Configuration

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO1 — Analyze the packet structure of IPv4 and IPv6
- **LLO 1.1:** Describe each component of output of WHOIS command
- **LLO 1.2:** Configure a network by assigning IP addresses and subnet masks

## 1. Aim
1. Identify IP address allocations, Autonomous System Numbers (ASN), and Internet Service Provider (ISP) ownership using `whois`.
2. Design and configure IPv4 subnets and assign IP addresses, subnet masks, and default gateways across student lab network devices.

---

## 2. Part A: WHOIS Output Component Analysis

Command executed on Linux / Windows Sysinternals:
```bash
whois 8.8.8.8
whois 14.139.120.1
```

### Key WHOIS Output Components

| Field | Example Value | Description |
| :--- | :--- | :--- |
| `NetRange` / `inetnum` | `8.8.8.0 - 8.8.8.255` | Contiguous start and end IPv4 block assigned to the organization |
| `CIDR` | `8.8.8.0/24` | Classless Inter-Domain Routing prefix representing the allocation |
| `NetName` | `GOGL` / `ERNET-IN` | Short registered identifier for the network block |
| `OrgName` / `descr` | `Google LLC` / `ERNET India` | ISP or institution owning the IP allocation |
| `OriginAS` / `origin` | `AS15169` / `AS18229` | BGP Autonomous System Number announcing this prefix |
| `Country` | `US` / `IN` | Country code registered with the Regional Internet Registry (ARIN / APNIC) |
| `RegDate` / `Updated` | `2014-03-14` | Initial allocation date and latest modification timestamp |
| `OrgAbuseEmail` | `network-abuse@google.com` | Contact point for routing or security abuse reports |

---

## 3. Part B: Student Network Subnetting Plan (`192.168.50.0/24`)

Requirement: Divide `192.168.50.0/24` into **4 equal subnets** for Computer Lab 1, Computer Lab 2, Server Room, and Faculty Wi-Fi.
- Borrowed host bits: $\lceil \log_2(4) \rceil = 2$ bits
- New Prefix: `/24 + 2 = /26`
- New Subnet Mask: `255.255.255.192`
- Block Size: $256 - 192 = 64$ addresses per subnet ($62$ usable hosts per subnet)

### Subnet Allocation Table

| Subnet | Department | Network ID | Subnet Mask | Usable Host Range | Broadcast IP | Default Gateway |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Computer Lab 1 | `192.168.50.0/26` | `255.255.255.192` | `192.168.50.1 – 192.168.50.62` | `192.168.50.63` | `192.168.50.1` |
| 2 | Computer Lab 2 | `192.168.50.64/26` | `255.255.255.192` | `192.168.50.65 – 192.168.50.126` | `192.168.50.127` | `192.168.50.65` |
| 3 | Server Room | `192.168.50.128/26` | `255.255.255.192` | `192.168.50.129 – 192.168.50.190` | `192.168.50.191` | `192.168.50.129` |
| 4 | Faculty Wi-Fi | `192.168.50.192/26` | `255.255.255.192` | `192.168.50.193 – 192.168.50.254` | `192.168.50.255` | `192.168.50.193` |

### Device IP Configuration Commands

**Cisco Router Interfaces:**
```text
enable
configure terminal
interface GigabitEthernet0/0
 ip address 192.168.50.1 255.255.255.192
 no shutdown
interface GigabitEthernet0/1
 ip address 192.168.50.65 255.255.255.192
 no shutdown
```

**Linux Host (`ip` utility):**
```bash
sudo ip addr add 192.168.50.10/26 dev eth0
sudo ip route add default via 192.168.50.1
```

**Windows Host (`netsh`):**
```powershell
netsh interface ip set address name="Ethernet" static 192.168.50.10 255.255.255.192 192.168.50.1
```

## 4. Programmatic Verification
Run the included WHOIS parser and CIDR subnet planner:

```bash
python whois_subnet_tool.py
```

## 5. Conclusion
WHOIS identifies authoritative IP ownership, RIR registration, and BGP origin ASNs, while CIDR subnetting partitions a single `/24` block cleanly into isolated broadcast domains with deterministic gateway and host assignments.
