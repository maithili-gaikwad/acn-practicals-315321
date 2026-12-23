import struct


def build_rtp_packet(seq, timestamp, ssrc, payload_type=96, marker=0, payload=b"MEDIAFRAME"):
    byte0 = (2 << 6)
    byte1 = ((marker & 1) << 7) | (payload_type & 0x7F)
    header = struct.pack("!BBHII", byte0, byte1, seq & 0xFFFF, timestamp & 0xFFFFFFFF, ssrc & 0xFFFFFFFF)
    return header + payload


def parse_rtp_packet(raw):
    byte0, byte1, seq, timestamp, ssrc = struct.unpack("!BBHII", raw[:12])
    return {
        "version": (byte0 >> 6) & 0x03,
        "padding": (byte0 >> 5) & 0x01,
        "extension": (byte0 >> 4) & 0x01,
        "csrc_count": byte0 & 0x0F,
        "marker": (byte1 >> 7) & 0x01,
        "payload_type": byte1 & 0x7F,
        "sequence": seq,
        "timestamp": timestamp,
        "ssrc": f"0x{ssrc:08x}",
        "payload_bytes": len(raw) - 12,
    }


def analyze_rtp_session():
    ssrc = 0x41434E31
    clock_rate = 90000
    step = 3000
    dropped = {7, 15}
    arrival_ms = 0.0
    prev_transit = None
    jitter = 0.0
    received = []

    for seq in range(1, 21):
        ts = seq * step
        raw = build_rtp_packet(seq, ts, ssrc, payload_type=96, marker=1 if seq % 5 == 0 else 0)
        arrival_ms += 33.33 + ((seq % 4) * 1.8)
        if seq in dropped:
            continue
        parsed = parse_rtp_packet(raw)
        arrival_ts = arrival_ms * (clock_rate / 1000.0)
        transit = arrival_ts - ts
        if prev_transit is not None:
            diff = abs(transit - prev_transit)
            jitter += (diff - jitter) / 16.0
        prev_transit = transit
        received.append(parsed)

    seqs = [p["sequence"] for p in received]
    missing = [s for s in range(min(seqs), max(seqs) + 1) if s not in set(seqs)]
    jitter_ms = round((jitter / clock_rate) * 1000.0, 3)
    loss_pct = round((len(missing) / 20) * 100.0, 2)
    mos = round(max(1.0, min(4.5, 4.4 - loss_pct * 0.06 - jitter_ms * 0.02)), 2)

    print("=== PART B: RFC 3550 RTP STREAM ANALYSIS ===")
    print(f"  SSRC: 0x{ssrc:08x} | Payload Type: 96 (Dynamic H.264/Video) | Clock: {clock_rate} Hz")
    print(f"  Sent: 20 | Received: {len(received)} | Missing Seqs: {missing} | Loss: {loss_pct}%")
    print(f"  Interarrival Jitter: {jitter_ms} ms | Estimated MOS: {mos}/5.0")


def analyze_http_video_stream():
    segments = [
        {"seg": "seg_001.m4s", "quality": "1080p", "duration_s": 4.0, "bytes": 2400000, "download_s": 1.6},
        {"seg": "seg_002.m4s", "quality": "1080p", "duration_s": 4.0, "bytes": 2450000, "download_s": 2.1},
        {"seg": "seg_003.m4s", "quality": "1080p", "duration_s": 4.0, "bytes": 2500000, "download_s": 4.6},
        {"seg": "seg_004.m4s", "quality": "720p", "duration_s": 4.0, "bytes": 1250000, "download_s": 2.2},
        {"seg": "seg_005.m4s", "quality": "720p", "duration_s": 4.0, "bytes": 1220000, "download_s": 1.8},
    ]
    print("=== PART A: HTTP ADAPTIVE VIDEO STREAMING (DASH/HLS) ANALYSIS ===")
    print(f"{'Segment':<12} | {'Profile':<6} | {'Size(MB)':<8} | {'DL(s)':<5} | {'Throughput':<12} | Status")
    print("-" * 72)
    for s in segments:
        mb = s["bytes"] / (1024 * 1024)
        mbps = (s["bytes"] * 8) / (s["download_s"] * 1_000_000)
        status = "REBUFFER RISK -> STEP DOWN" if s["download_s"] > s["duration_s"] else "SMOOTH PLAYBACK"
        print(f"{s['seg']:<12} | {s['quality']:<6} | {mb:<8.2f} | {s['download_s']:<5.1f} | {mbps:<7.2f} Mbps | {status}")


def main():
    analyze_http_video_stream()
    print()
    analyze_rtp_session()


if __name__ == "__main__":
    main()
