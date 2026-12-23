import gzip
import http.client
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


ETAG_VALUE = '"acn-315321-v1"'
HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>HTTP DevTools Traffic Lab</title></head>
<body>
  <h1>ACN 315321 - HTTP DevTools Inspection Lab</h1>
  <button onclick="fetch('/api/data')">Fetch 200 JSON</button>
  <button onclick="fetch('/api/cached')">Fetch Cached Resource</button>
  <button onclick="fetch('/api/compressed')">Fetch Gzip Payload</button>
  <button onclick="fetch('/api/missing')">Trigger 404 Error</button>
</body>
</html>"""


class TrafficLabHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_bytes(self, status, body, content_type, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Lab-Protocol", "HTTP/1.1")
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.send_bytes(200, HTML_PAGE.encode("utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/data":
            payload = json.dumps({"course": "ACN-315321", "protocol": "HTTP/1.1", "ok": True}).encode("utf-8")
            self.send_bytes(200, payload, "application/json")
        elif self.path == "/api/cached":
            if self.headers.get("If-None-Match") == ETAG_VALUE:
                self.send_bytes(304, b"", "application/json", {"ETag": ETAG_VALUE, "Cache-Control": "public, max-age=60"})
                return
            payload = json.dumps({"resource": "subnet-table", "version": 1}).encode("utf-8")
            self.send_bytes(200, payload, "application/json", {"ETag": ETAG_VALUE, "Cache-Control": "public, max-age=60"})
        elif self.path == "/api/compressed":
            raw = json.dumps({"entries": [{"id": i, "status": "active", "node": f"host-{i}"} for i in range(40)]}).encode("utf-8")
            compressed = gzip.compress(raw)
            self.send_bytes(
                200,
                compressed,
                "application/json",
                {"Content-Encoding": "gzip", "X-Uncompressed-Bytes": str(len(raw))},
            )
        else:
            payload = json.dumps({"error": "Resource not found", "path": self.path}).encode("utf-8")
            self.send_bytes(404, payload, "application/json")


def probe(port, path, headers=None):
    t0 = time.perf_counter()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request("GET", path, headers=headers or {})
        resp = conn.getresponse()
        body = resp.read()
        ttfb_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return resp.status, dict(resp.getheaders()), len(body), ttfb_ms
    finally:
        conn.close()


def run_probe_suite():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), TrafficLabHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        print(f"=== HTTP TRAFFIC INSPECTION RESULTS (http://127.0.0.1:{port}) ===")
        tests = [
            ("GET /api/data", "/api/data", {}),
            ("GET /api/cached (1st)", "/api/cached", {}),
            ("GET /api/cached (ETag)", "/api/cached", {"If-None-Match": ETAG_VALUE}),
            ("GET /api/compressed", "/api/compressed", {"Accept-Encoding": "gzip"}),
            ("GET /api/missing", "/api/missing", {}),
        ]
        for label, path, hdrs in tests:
            status, resp_hdrs, size, ms = probe(port, path, hdrs)
            extra = ""
            if "Content-Encoding" in resp_hdrs:
                orig = int(resp_hdrs.get("X-Uncompressed-Bytes", size))
                ratio = round((1 - size / max(1, orig)) * 100.0, 1)
                extra = f" | gzip saved {ratio}% ({orig}B -> {size}B)"
            elif "ETag" in resp_hdrs:
                extra = f" | ETag={resp_hdrs['ETag']}"
            print(f"  {label:<24} | Status: {status} | Bytes: {size:<4} | Time: {ms:<5} ms{extra}")
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    if "--serve" in sys.argv:
        server = ThreadingHTTPServer(("127.0.0.1", 8090), TrafficLabHandler)
        print("HTTP DevTools Lab listening at http://127.0.0.1:8090")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.server_close()
    else:
        run_probe_suite()
