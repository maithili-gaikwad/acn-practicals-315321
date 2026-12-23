# Practical 10: Designing a Simple Software-Defined Network (SDN) Using Mininet

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO5 — Work with various Wireless Networking Technologies
- **LLO 10.1:** Implement SDN using Mininet

## 1. Aim
Design and simulate a three-switch, six-host **Software-Defined Network (SDN)** topology using **Mininet** and OpenFlow 1.3, separating the centralized Control Plane from the Open vSwitch (OVS) Data Plane, and verify flow-table matching and policy enforcement with `sdn_controller_sim.py`.

---

## 2. SDN Three-Plane Architecture & Topology

```mermaid
flowchart TD
    subgraph AppPlane["Application Plane"]
        A1["Routing App"]
        A2["Firewall Policy App"]
        A3["Traffic Monitor"]
    end

    subgraph CtrlPlane["Control Plane (Northbound / Southbound OpenFlow 1.3)"]
        C0["Remote SDN Controller<br/>127.0.0.1:6653 (Ryu / Floodlight)"]
    end

    subgraph DataPlane["Data Plane (Mininet Open vSwitch)"]
        S1["Switch S1 (Core)"]
        S2["Switch S2 (Edge A)"]
        S3["Switch S3 (Edge B)"]
        H1["h1 (10.0.0.1)"]
        H2["h2 (10.0.0.2)"]
        H3["h3 (10.0.0.3)"]
        H4["h4 (10.0.0.4)"]
    end

    A1 & A2 & A3 -->|"REST / Northbound API"| C0
    C0 -->|"OpenFlow 1.3 (TCP 6653)"| S1 & S2 & S3
    S1 --- S2
    S1 --- S3
    S2 --- H1 & H2
    S3 --- H3 & H4
```

---

## 3. Mininet Execution Commands (Ubuntu / Mininet VM)

```bash
sudo python3 sdn_mininet_topo.py
```

Inside the Mininet CLI:
```text
mininet> nodes
mininet> net
mininet> pingall
mininet> dpctl dump-flows -O OpenFlow13
mininet> iperf h1 h4
mininet> exit
```

---

## 4. Cross-Platform OpenFlow 1.3 Control & Data Plane Simulator
Run `sdn_controller_sim.py` on Windows or Linux to simulate OpenFlow `PACKET_IN` controller learning, `FLOW_MOD` rule installation, policy-based firewall `DROP` (blocking Telnet port 23), and subsequent fast-path data-plane forwarding:

```bash
python sdn_controller_sim.py
```

## 5. Conclusion
Decoupling the SDN Control Plane from forwarding switches enables centralized programmability, instant network-wide security policy enforcement, and rapid prototyping in Mininet without physical hardware reconfiguration.
