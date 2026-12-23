import statistics


HOP_TRACES = [
    {"hop": 1, "name": "Wireless Gateway", "ip": "192.168.1.1", "rtts": [1.8, 2.3, 4.1, 14.2, 3.5, 2.7, 3.6], "sent": 7},
    {"hop": 2, "name": "Campus Core", "ip": "10.10.0.1", "rtts": [4.0, 5.2, 6.1, 12.1, 6.4, 7.0, 6.8], "sent": 7},
    {"hop": 3, "name": "ISP Edge Router", "ip": "103.42.10.1", "rtts": [18.5, 42.0, 124.0, 35.1, 62.4, 49.0], "sent": 7},
    {"hop": 4, "name": "Target Server", "ip": "93.184.216.34", "rtts": [24.0, 48.2, 132.5, 41.3, 69.8, 56.1], "sent": 7},
]

CAPTURED_EVENTS = [
    {"frame": 102, "protocol": "TCP", "flag": "tcp.analysis.retransmission", "rtt_ms": 124.0},
    {"frame": 108, "protocol": "TCP", "flag": "tcp.analysis.duplicate_ack", "rtt_ms": 48.2},
    {"frame": 115, "protocol": "TCP", "flag": "tcp.analysis.retransmission", "rtt_ms": 132.5},
    {"frame": 129, "protocol": "TCP", "flag": "tcp.analysis.zero_window", "rtt_ms": 12.0},
    {"frame": 141, "protocol": "802.11", "flag": "wlan.fc.retry", "rtt_ms": 14.2},
    {"frame": 144, "protocol": "802.11", "flag": "wlan.fc.retry", "rtt_ms": 13.8},
]


def analyze_hops(traces):
    print("=== MULTI-HOP LATENCY, JITTER & PACKET LOSS ANALYSIS ===")
    print(f"{'Hop':<3} | {'Node':<17} | {'Min':<6} | {'Avg':<6} | {'Max':<6} | {'Jitter':<6} | {'Loss%':<6} | Status")
    print("-" * 86)
    for row in traces:
        rtts = row["rtts"]
        lost = row["sent"] - len(rtts)
        loss_pct = round((lost / row["sent"]) * 100.0, 1)
        diffs = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
        jitter = round(sum(diffs) / len(diffs), 2) if diffs else 0.0
        avg_rtt = round(statistics.mean(rtts), 2)
        status = "BOTTLENECK" if (loss_pct >= 5.0 or jitter >= 20.0) else "OK"
        print(
            f"{row['hop']:<3} | {row['name']:<17} | {min(rtts):<6.1f} | {avg_rtt:<6.1f} | "
            f"{max(rtts):<6.1f} | {jitter:<6.1f} | {loss_pct:<6.1f} | {status}"
        )


def analyze_bottlenecks(events):
    print("\n=== PACKET-LEVEL BOTTLENECK SUMMARY ===")
    counts = {}
    for ev in events:
        counts[ev["flag"]] = counts.get(ev["flag"], 0) + 1
    recommendations = {
        "tcp.analysis.retransmission": "Packet loss on wireless/ISP hop; check signal strength and link congestion",
        "tcp.analysis.duplicate_ack": "Out-of-order packets detected; inspect multi-path routing or drops",
        "tcp.analysis.zero_window": "Receiver socket buffer exhausted; optimize application read loop",
        "wlan.fc.retry": "Wi-Fi L2 retransmissions; switch to less crowded 5 GHz channel",
    }
    for flag, cnt in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {flag:<30} | Count: {cnt:<2} | Advice: {recommendations.get(flag, 'Inspect trace')}")


def main():
    analyze_hops(HOP_TRACES)
    analyze_bottlenecks(CAPTURED_EVENTS)


if __name__ == "__main__":
    main()
