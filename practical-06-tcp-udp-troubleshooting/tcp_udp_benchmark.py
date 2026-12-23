import socket
import threading
import time


def benchmark_tcp(packets=40, size=1024):
    payload = b"T" * size
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    port = srv.getsockname()[1]
    srv.listen(1)

    def handle():
        conn, _ = srv.accept()
        with conn:
            for _ in range(packets):
                buf = b""
                while len(buf) < size:
                    chunk = conn.recv(size - len(buf))
                    if not chunk:
                        break
                    buf += chunk
                conn.sendall(buf)
        srv.close()

    t = threading.Thread(target=handle, daemon=True)
    t.start()

    t_conn = time.perf_counter()
    rtts = []
    with socket.create_connection(("127.0.0.1", port), timeout=5) as cli:
        handshake_ms = (time.perf_counter() - t_conn) * 1000.0
        t_start = time.perf_counter()
        for _ in range(packets):
            s0 = time.perf_counter()
            cli.sendall(payload)
            rec = b""
            while len(rec) < size:
                chunk = cli.recv(size - len(rec))
                if not chunk:
                    break
                rec += chunk
            rtts.append((time.perf_counter() - s0) * 1000.0)
        elapsed_s = max(time.perf_counter() - t_start, 1e-6)
    t.join(timeout=2)

    total_bits = packets * size * 2 * 8
    mbps = (total_bits / elapsed_s) / 1_000_000.0
    diffs = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
    return {
        "protocol": "TCP",
        "handshake_ms": round(handshake_ms, 3),
        "delivered": len(rtts),
        "loss_pct": 0.0,
        "avg_rtt_ms": round(sum(rtts) / len(rtts), 3),
        "jitter_ms": round(sum(diffs) / len(diffs), 3) if diffs else 0.0,
        "throughput_mbps": round(mbps, 2),
    }


def benchmark_udp(packets=40, size=1024):
    payload = b"U" * size
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("127.0.0.1", 0))
    port = srv.getsockname()[1]
    srv.settimeout(3.0)

    def handle():
        try:
            for _ in range(packets):
                data, addr = srv.recvfrom(size + 64)
                srv.sendto(data, addr)
        except OSError:
            pass
        finally:
            srv.close()

    t = threading.Thread(target=handle, daemon=True)
    t.start()

    rtts = []
    lost = 0
    t_start = time.perf_counter()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cli:
        cli.settimeout(1.0)
        for _ in range(packets):
            s0 = time.perf_counter()
            cli.sendto(payload, ("127.0.0.1", port))
            try:
                cli.recvfrom(size + 64)
                rtts.append((time.perf_counter() - s0) * 1000.0)
            except socket.timeout:
                lost += 1
    elapsed_s = max(time.perf_counter() - t_start, 1e-6)
    t.join(timeout=2)

    total_bits = len(rtts) * size * 2 * 8
    mbps = (total_bits / elapsed_s) / 1_000_000.0
    diffs = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
    return {
        "protocol": "UDP",
        "handshake_ms": 0.0,
        "delivered": len(rtts),
        "loss_pct": round((lost / packets) * 100.0, 2),
        "avg_rtt_ms": round(sum(rtts) / len(rtts), 3) if rtts else 0.0,
        "jitter_ms": round(sum(diffs) / len(diffs), 3) if diffs else 0.0,
        "throughput_mbps": round(mbps, 2),
    }


def main():
    print("=== LIVE LOOPBACK TCP vs UDP TRANSPORT BENCHMARK ===")
    for result in (benchmark_tcp(), benchmark_udp()):
        print(
            f"{result['protocol']:<4} | Handshake: {result['handshake_ms']:<6} ms | "
            f"Delivered: {result['delivered']}/40 | Loss: {result['loss_pct']}% | "
            f"Avg RTT: {result['avg_rtt_ms']} ms | Jitter: {result['jitter_ms']} ms | "
            f"Throughput: {result['throughput_mbps']} Mbps"
        )


if __name__ == "__main__":
    main()
