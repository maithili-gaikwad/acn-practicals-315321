# Practical 08: Configuration and Testing of File Transfer Protocol (FTP)

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO4 — Implement Application layer protocols on a network
- **LLO 8.1:** Configure and Test File Transfer Protocol (FTP)

## 1. Aim
Configure an FTP server (`vsftpd`) supporting authenticated and anonymous access in Passive Mode (`PASV`), understand FTP's dual-channel architecture (Control Channel TCP 21 and Data Channel), and test `LIST`, `STOR` (upload), and `RETR` (download) using a working Python RFC 959 FTP server (`ftp_server.py`) and `ftplib`.

---

## 2. FTP Dual-Channel Architecture

```mermaid
sequenceDiagram
    participant Client as FTP Client (ftplib)
    participant Ctrl as FTP Control Socket (Port 21)
    participant Data as FTP Passive Data Socket (Ephemeral Port)

    Ctrl-->>Client: 220 QuickFTP Service Ready
    Client->>Ctrl: USER student
    Ctrl-->>Client: 331 Password required
    Client->>Ctrl: PASS acn315321
    Ctrl-->>Client: 230 User logged in
    Client->>Ctrl: PASV
    Ctrl-->>Client: 227 Entering Passive Mode (127,0,0,1,p1,p2)
    Client->>Ctrl: STOR lab_notes.txt
    Ctrl-->>Client: 150 Opening data connection
    Client->>Data: Stream file bytes
    Data-->>Client: Close data socket
    Ctrl-->>Client: 226 Transfer complete
    Client->>Ctrl: QUIT
    Ctrl-->>Client: 221 Goodbye
```

---

## 3. Linux `vsftpd` Setup Steps
1. Install package: `sudo apt install vsftpd`
2. Apply [vsftpd.conf](vsftpd.conf) to `/etc/vsftpd.conf`.
3. Restart and enable service: `sudo systemctl restart vsftpd && sudo systemctl status vsftpd`.
4. Test via CLI client (`ftp 127.0.0.1`) or FileZilla using Passive Mode.

---

## 4. Executable RFC 959 FTP Server & `ftplib` Verification
Run `ftp_server.py` to launch a live local FTP server, connect with Python's standard `ftplib.FTP`, upload a file (`STOR`), list the directory (`LIST`), download the file back (`RETR`), and verify byte-for-byte integrity:

```bash
python ftp_server.py
```

## 5. Conclusion
FTP separates out-of-band control commands from transient data connections; Passive Mode (`PASV`) ensures reliable transfers behind client firewalls and NAT gateways.
