import ftplib
import io
import os
import socket
import tempfile
import threading


USERS = {
    "student": "acn315321",
    "anonymous": "",
}


class SimpleFTPServer:
    def __init__(self, root_dir):
        self.root_dir = root_dir
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.sock.listen(5)
        self.running = True

    def start(self):
        thread = threading.Thread(target=self.accept_loop, daemon=True)
        thread.start()
        return thread

    def accept_loop(self):
        self.sock.settimeout(0.5)
        while self.running:
            try:
                conn, _ = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self.handle_client, args=(conn,), daemon=True).start()

    def stop(self):
        self.running = False
        self.sock.close()

    def handle_client(self, conn):
        reader = conn.makefile("r", encoding="utf-8", newline="\r\n")
        current_user = None
        authenticated = False
        pasv_sock = None

        def send(msg):
            conn.sendall((msg + "\r\n").encode("utf-8"))

        send("220 ACN Lab FTP Server Ready")
        try:
            for line in reader:
                parts = line.strip().split(" ", 1)
                cmd = parts[0].upper()
                arg = parts[1].strip() if len(parts) > 1 else ""

                if cmd == "USER":
                    current_user = arg
                    send("331 User name okay, need password")
                elif cmd == "PASS":
                    if current_user in USERS and (current_user == "anonymous" or USERS[current_user] == arg):
                        authenticated = True
                        send("230 User logged in")
                    else:
                        send("530 Login incorrect")
                elif cmd == "SYST":
                    send("215 UNIX Type: L8")
                elif cmd == "PWD":
                    send('257 "/" is current directory')
                elif cmd == "TYPE":
                    send("200 Type set")
                elif cmd == "PASV":
                    if pasv_sock:
                        pasv_sock.close()
                    pasv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    pasv_sock.bind(("127.0.0.1", 0))
                    pasv_sock.listen(1)
                    p = pasv_sock.getsockname()[1]
                    send(f"227 Entering Passive Mode (127,0,0,1,{p >> 8},{p & 0xFF}).")
                elif cmd == "LIST":
                    if not authenticated or not pasv_sock:
                        send("530 Not logged in or PASV missing")
                        continue
                    send("150 Opening ASCII data connection for file list")
                    data_conn, _ = pasv_sock.accept()
                    listing = "\r\n".join(sorted(os.listdir(self.root_dir))) + "\r\n"
                    data_conn.sendall(listing.encode("utf-8"))
                    data_conn.close()
                    pasv_sock.close()
                    pasv_sock = None
                    send("226 Transfer complete")
                elif cmd == "STOR":
                    if not authenticated or not pasv_sock:
                        send("530 Not logged in or PASV missing")
                        continue
                    target = os.path.join(self.root_dir, os.path.basename(arg))
                    send(f"150 Opening binary data connection for {arg}")
                    data_conn, _ = pasv_sock.accept()
                    with open(target, "wb") as fh:
                        while True:
                            chunk = data_conn.recv(4096)
                            if not chunk:
                                break
                            fh.write(chunk)
                    data_conn.close()
                    pasv_sock.close()
                    pasv_sock = None
                    send("226 Transfer complete")
                elif cmd == "RETR":
                    if not authenticated or not pasv_sock:
                        send("530 Not logged in or PASV missing")
                        continue
                    target = os.path.join(self.root_dir, os.path.basename(arg))
                    if not os.path.isfile(target):
                        send("550 File not found")
                        continue
                    send(f"150 Opening binary data connection for {arg}")
                    data_conn, _ = pasv_sock.accept()
                    with open(target, "rb") as fh:
                        data_conn.sendall(fh.read())
                    data_conn.close()
                    pasv_sock.close()
                    pasv_sock = None
                    send("226 Transfer complete")
                elif cmd == "QUIT":
                    send("221 Goodbye")
                    break
                else:
                    send("502 Command not implemented")
        finally:
            if pasv_sock:
                pasv_sock.close()
            reader.close()
            conn.close()


def main():
    with tempfile.TemporaryDirectory() as tmpdir:
        server = SimpleFTPServer(tmpdir)
        server.start()
        try:
            print(f"=== RFC 959 FTP SERVER & FTPLIB TEST (127.0.0.1:{server.port}) ===")
            ftp = ftplib.FTP()
            ftp.connect("127.0.0.1", server.port, timeout=5)
            print("Welcome :", ftp.getwelcome())
            print("Login   :", ftp.login("student", "acn315321"))
            sample_payload = b"Advance Computer Network (315321) - FTP Transfer Verification\n"
            print("STOR    :", ftp.storbinary("STOR lab_notes.txt", io.BytesIO(sample_payload)))

            files = []
            ftp.retrlines("LIST", files.append)
            print("LIST    :", files)

            downloaded = io.BytesIO()
            print("RETR    :", ftp.retrbinary("RETR lab_notes.txt", downloaded.write))
            matched = downloaded.getvalue() == sample_payload
            print("Integrity Match:", matched)
            ftp.quit()
        finally:
            server.stop()


if __name__ == "__main__":
    main()
