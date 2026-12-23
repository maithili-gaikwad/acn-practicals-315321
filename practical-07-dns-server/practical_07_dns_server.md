# Practical 07: Configuration and Testing of Domain Name Server (DNS)

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO4 — Implement Application layer protocols on a network
- **LLO 7.1:** Setup Domain Name Server (DNS)

## 1. Aim
Configure an authoritative Domain Name Server (DNS) for the local lab domain `studentlab.local` using **BIND9** zone files (`named.conf.local`, `db.studentlab.local`) and implement a runnable RFC 1035 UDP DNS server (`dns_server.py`) that responds to real binary DNS queries.

---

## 2. DNS Resolution Architecture

```mermaid
sequenceDiagram
    participant Client as Stub Resolver (PC)
    participant Local as Recursive Resolver
    participant Root as Root Server (.)
    participant TLD as TLD Server (.local)
    participant Auth as Authoritative DNS (studentlab.local)

    Client->>Local: Query A portal.studentlab.local
    Local->>Root: Where is studentlab.local?
    Root-->>Local: Referral to TLD Server
    Local->>TLD: Where is portal.studentlab.local?
    TLD-->>Local: Referral to dns.studentlab.local (192.168.10.2)
    Local->>Auth: Query A portal.studentlab.local
    Auth-->>Local: ANSWER 192.168.10.10 (TTL 300)
    Local-->>Client: 192.168.10.10
```

---

## 3. BIND9 Configuration Steps (Linux)
1. Install BIND9: `sudo apt install bind9 bind9utils dnsutils`
2. Add the zone definition from [named.conf.local](named.conf.local) into `/etc/bind/named.conf.local`.
3. Copy [db.studentlab.local](db.studentlab.local) to `/etc/bind/db.studentlab.local`.
4. Validate syntax and restart service:
   ```bash
   sudo named-checkconf
   sudo named-checkzone studentlab.local /etc/bind/db.studentlab.local
   sudo systemctl restart bind9
   ```
5. Verify resolution:
   ```bash
   dig @127.0.0.1 portal.studentlab.local A
   nslookup ftp.studentlab.local 127.0.0.1
   ```

---

## 4. Executable RFC 1035 UDP DNS Server & Test
Run `dns_server.py` to spin up a real local UDP DNS server, send binary RFC 1035 DNS queries (`A` records and an `NXDOMAIN` query), and verify decoded replies:

```bash
python dns_server.py
```

## 5. Conclusion
Authoritative DNS configuration cleanly maps human-readable FQDNs to IPv4/IPv6 addresses, mail exchangers, and aliases over UDP port 53 using the RFC 1035 wire format.
