import http.server, os, sys, time
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        p = os.path.join(sys.argv[1], "app-debug.apk")
        n = os.path.getsize(p)
        self.send_response(200); self.send_header("Content-Length", str(n)); self.send_header("Content-Type", "application/vnd.android.package-archive"); self.end_headers()
        with open(p, "rb") as f:
            while True:
                b = f.read(262144)
                if not b: break
                try: self.wfile.write(b)
                except Exception: return
                time.sleep(0.05)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
