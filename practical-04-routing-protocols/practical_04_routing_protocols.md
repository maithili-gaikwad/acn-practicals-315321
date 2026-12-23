# Practical 04: Configuration of Static and Dynamic Routing Protocols

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO2 — Configure Static and Dynamic Routing Protocols Using Simulators
- **LLO 4.1:** Implement Routing Protocols

## 1. Aim
Configure and compare **Static Routing**, **RIPv2 (Distance Vector)**, **OSPFv2 (Link State)**, and **BGPv4 (Path Vector)** on a multi-router topology using Cisco Packet Tracer / GNS3 CLI configurations and verify route computation programmatically with `routing_simulator.py`.

---

## 2. Network Topology

```mermaid
flowchart LR
    LAN1["LAN 1<br/>192.168.1.0/24"] --- R1["Router R1<br/>AS 65001"]
    R1 -->|"10.0.12.0/30 (Cost 10)"| R2["Router R2<br/>AS 65001"]
    R1 -->|"10.0.13.0/30 (Cost 25)"| R3["Router R3<br/>AS 65002"]
    R2 -->|"10.0.23.0/30 (Cost 5)"| R3
    R2 --- LAN2["LAN 2<br/>192.168.2.0/24"]
    R3 --- LAN3["LAN 3<br/>192.168.3.0/24"]
```

---

## 3. Protocol Comparison

| Feature | Static Routing | RIPv2 | OSPFv2 | BGPv4 |
| :--- | :--- | :--- | :--- | :--- |
| Domain | Intra-domain | Intra-domain (IGP) | Intra-domain (IGP) | Inter-domain (EGP) |
| Algorithm | Manual | Bellman-Ford (Distance Vector) | Dijkstra SPF (Link State) | Path Vector (AS_PATH) |
| Metric | Administrative only | Hop Count (max 15) | Cost ($10^8 / \text{Bandwidth}$) | Policy / AS Path / Local Pref |
| Admin Distance | 1 | 120 | 110 | 20 (eBGP) / 200 (iBGP) |
| Transport / Update | None | UDP 520 (Multicast `224.0.0.9`) | IP Proto 89 (`224.0.0.5`) | TCP 179 (Unicast) |

---

## 4. Router Configuration Summary
Complete Cisco IOS router commands for Static, RIPv2, OSPFv2, and eBGP are stored in [cisco_routing_configs.txt](cisco_routing_configs.txt).

### Why OSPF Chooses `R1 -> R2 -> R3` While RIPv2 Chooses `R1 -> R3`
- **RIPv2 (Hop Count):** Direct link `R1 -> R3` is **1 hop**, whereas `R1 -> R2 -> R3` is **2 hops**. RIPv2 selects the slower direct link.
- **OSPFv2 (Link Cost):** Direct link `R1 -> R3` has cost **25**, whereas `R1 -> R2 -> R3` has total cost `10 + 5 = 15`. OSPF selects the higher-bandwidth path via `R2`.

## 5. Programmatic Verification
Run the routing protocol simulator to compute and compare RIPv2 and OSPF routing tables across all routers:

```bash
python routing_simulator.py
```

## 6. Conclusion
Static routes suit tiny stub networks, RIPv2 simplifies small topologies with hop-count metrics, OSPF provides fast convergence and bandwidth-aware shortest paths inside an autonomous system, and BGPv4 manages inter-AS policy routing across the Internet.
