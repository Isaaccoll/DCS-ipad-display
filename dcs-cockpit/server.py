import json, socket, sys, threading, time
import capture
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path

ROOT = Path(__file__).parent / "static"
state = {"name": "", "args": {}, "t": 0.0}

def listen():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 7790))
    while True:
        try:
            parts = s.recv(65535).decode().split(";")
            args = dict(p.split("=", 1) for p in parts[1:])
            state.update(name=parts[0][5:], args={k: float(v) for k, v in args.items()}, t=time.time())
        except (OSError, ValueError) as e:
            print("bad packet:", e)

MPD = json.loads((ROOT / "mpd.json").read_text())
out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def grab(side):
    x, y, w, h = json.loads((ROOT.parent / "mfd_screen.json").read_text())[side]
    return capture.grab(x, y, w, h)

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        key = self.path.removeprefix("/press/")
        # the custom header stops other websites from pressing buttons through your browser
        if self.headers.get("X-Cockpit") != "1" or key not in MPD:
            return self.send_error(403)
        out.sendto("{},{},{}".format(*MPD[key]).encode(), ("127.0.0.1", 7791))
        self.send_response(204)
        self.end_headers()
    def do_GET(self):
        if self.path.startswith(("/mfd/L.png", "/mfd/R.png")):
            try:
                img = grab(self.path[5])
            except Exception as e:
                print("MPD capture failed:", repr(e))
                return self.send_error(503)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(img)))
            self.end_headers()
            return self.wfile.write(img)
        if self.path != "/state":
            return super().do_GET()
        body = json.dumps({"name": state["name"], "args": state["args"],
                           "live": time.time() - state["t"] < 2}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()

if __name__ == "__main__":
    ThreadingHTTPServer.allow_reuse_address = False  # fail loudly if an old server is running
    web = ThreadingHTTPServer(("0.0.0.0", 8080), partial(Handler, directory=str(ROOT)))
    print("Cockpit server v3, no extra packages. Python:", sys.executable)
    threading.Thread(target=listen, daemon=True).start()
    print(f"On the iPad open  http://{lan_ip()}:8080")
    web.serve_forever()
