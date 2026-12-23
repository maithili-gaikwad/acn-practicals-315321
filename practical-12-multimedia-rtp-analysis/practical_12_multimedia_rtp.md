# Practical 12: Multimedia Traffic Analysis (HTTP Video Streaming & RTP)

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO5 — Work with various Wireless Networking Technologies
- **LLO 12.1:** Capture and analyze traffic for multimedia applications over internet

## 1. Aim
1. Capture and analyze **HTTP Adaptive Bitrate (ABR) video streaming** traffic (HLS/DASH `206 Partial Content` media segments, throughput, and bitrate adaptation).
2. Dissect and monitor **RTP (Real-time Transport Protocol, RFC 3550)** packets over UDP, measuring sequence number gaps (packet loss), RFC 3550 interarrival jitter, and estimated VoIP/video quality (MOS).

---

## 2. Part A: HTTP Video Streaming Analysis (Wireshark)
- **Wireshark Filter:** `http.request.uri contains ".m3u8" || http.request.uri contains ".ts" || http.request.uri contains ".m4s" || http.response.code == 206`
- **Key Observations:**
  - Client fetches a manifest (`.m3u8` / `.mpd`) listing bitrate ladders (`480p`, `720p`, `1080p`).
  - Video chunks are fetched via `HTTP GET` with `Range: bytes=...` headers returning `206 Partial Content`.
  - When available throughput dips below chunk encoding bitrate, the ABR player steps down resolution to prevent rebuffering stalls.

---

## 3. Part B: RTP Header Structure (RFC 3550 — 12-Byte Fixed Header)

| Bit Offset | 0–1 | 2 | 3 | 4–7 | 8 | 9–15 | 16–31 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0–31** | `V=2` | `P` | `X` | `CC` | `M` | Payload Type (`PT`) | Sequence Number (16 bits) |
| **32–63** | Timestamp (32 bits, e.g., 90 kHz for video / 8 kHz for G.711 audio) | | | | | | |
| **64–95** | Synchronization Source Identifier (`SSRC`, 32 bits) | | | | | | |

- **Wireshark Filter:** `rtp || rtcp` (or **Telephony → RTP → Stream Analysis**)
- **RFC 3550 Interarrival Jitter Formula:**
  $$J_i = J_{i-1} + \frac{|D(i-1, i)| - J_{i-1}}{16}$$
  where $D(i-1, i) = (R_i - R_{i-1}) - (S_i - S_{i-1})$.

---

## 4. Programmatic Multimedia Stream Analyzer
Run `rtp_http_stream_analyzer.py` to:
1. Build and dissect binary 12-byte RFC 3550 RTP packets, detect dropped sequence numbers, compute interarrival jitter in milliseconds, and estimate Mean Opinion Score (MOS).
2. Analyze an HTTP adaptive streaming session (segment size, download duration, throughput, and rebuffer risk).

```bash
python rtp_http_stream_analyzer.py
```

## 5. Conclusion
HTTP adaptive streaming trades slightly higher startup buffering for reliable TCP delivery and dynamic bitrate scaling, whereas RTP over UDP minimizes latency for real-time VoIP and conferencing where sequence gaps and jitter directly determine perceived call quality.
