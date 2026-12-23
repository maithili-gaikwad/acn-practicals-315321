# Practical 09: Monitoring and Debugging HTTP Traffic Using Browser Developer Tools

- **Course:** Advance Computer Network (315321)
- **Course Outcome:** CO4 — Implement Application layer protocols on a network
- **LLO 9.1:** Inspect and debug HTTP traffic

## 1. Aim
Inspect, profile, and debug HTTP/1.1 transactions—including request/response headers, status codes (`200`, `304`, `404`), ETag conditional caching, `gzip` compression, and waterfall timing (DNS, TCP Connect, TTFB, Content Download)—using **Browser Developer Tools (Network Tab)** and a local HTTP traffic lab server (`http_traffic_lab.py`).

---

## 2. Browser Developer Tools Inspection Procedure
1. Start the local HTTP traffic lab server:
   ```bash
   python http_traffic_lab.py --serve
   ```
2. Open Chrome / Edge / Firefox Developer Tools (`F12` → **Network** tab) and enable **Preserve log**.
3. Visit `http://127.0.0.1:8090` and click each test endpoint button.
4. Inspect the following tabs for each request:
   - **Headers:** Method (`GET`), Status Code, `Cache-Control`, `ETag`, `Content-Encoding`, `Content-Type`
   - **Preview / Response:** JSON / HTML body returned
   - **Timing (Waterfall):** Queueing, Stalled, DNS Lookup, Initial Connection (TCP), Waiting (TTFB), Content Download

---

## 3. Observed HTTP Transactions Table

| Endpoint | Method | Status Code | Key Response Header | Purpose / DevTools Observation |
| :--- | :---: | :---: | :--- | :--- |
| `/` | `GET` | `200 OK` | `Content-Type: text/html` | Loads interactive HTTP inspection page |
| `/api/data` | `GET` | `200 OK` | `X-Lab-Protocol: HTTP/1.1` | Standard JSON API response with custom timing header |
| `/api/cached` (1st request) | `GET` | `200 OK` | `ETag: "acn-v1"`, `Cache-Control: public, max-age=60` | Full body returned with entity tag |
| `/api/cached` (2nd request with `If-None-Match`) | `GET` | `304 Not Modified` | `ETag: "acn-v1"` | Zero-body cache revalidation saving bandwidth |
| `/api/compressed` | `GET` | `200 OK` | `Content-Encoding: gzip` | Demonstrates payload size reduction via gzip |
| `/api/missing` | `GET` | `404 Not Found` | `Content-Type: application/json` | Demonstrates client-error debugging in Network tab |

---

## 4. Automated HTTP Probe Verification
Run `http_traffic_lab.py` directly (without `--serve`) to automatically spin up the server, issue all HTTP requests, measure TTFB, verify `304 Not Modified` ETag caching, and calculate gzip compression savings:

```bash
python http_traffic_lab.py
```

## 5. Conclusion
Browser Developer Tools expose every stage of the HTTP request/response lifecycle, making it straightforward to verify cache hit rates (`304`), compression efficiency (`gzip`), status errors (`4xx`/`5xx`), and server TTFB latency.
