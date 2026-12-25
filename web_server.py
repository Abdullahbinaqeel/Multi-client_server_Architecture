# web_server.py - shows the chat as a web page, for phones and laptops.
#
# A browser cannot open a plain TCP socket like client.py does. So this program
# stands in the middle and translates:
#
#   web browser  <--- web page (HTTP) --->  web_server.py  <--- TCP --->  server.py
#
# Every browser gets its own connection to the chat server, like any other client.
# Start server.py first, then run:  python web_server.py
import socket
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from server import PORT, my_ip

WEB_PORT = 5051
PAGE = Path(__file__).with_name("chat.html")

browsers = {}   # each browser's id and its connection to the chat server


class WebHandler(BaseHTTPRequestHandler):
    # ---------- Part A: The browser asks for something ----------
    def do_GET(self):
        if self.path == "/":
            self.send_page()
        elif self.path.startswith("/listen/"):
            self.listen(self.path.removeprefix("/listen/"))
        else:
            self.send_error(404)

    def send_page(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.read_bytes())

    # ---------- Part B: Chat server -> browser ----------
    def listen(self, browser_id):
        try:
            sock = socket.create_connection(("127.0.0.1", PORT))
        except OSError:
            self.send_error(503, "Chat server is not running")
            return

        browsers[browser_id] = sock
        print(f"Browser on {self.client_address[0]} joined")
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            # This request stays open, and each new message is pushed to the page.
            for line in sock.makefile("rb"):
                self.wfile.write(b"data: " + line.strip() + b"\n\n")
        except OSError:
            pass   # the page was closed
        if browsers.get(browser_id) is sock:
            del browsers[browser_id]
        sock.close()
        print(f"Browser on {self.client_address[0]} left")

    # ---------- Part C: Browser -> chat server ----------
    def do_POST(self):
        action, browser_id = self.path.strip("/").split("/")   # e.g. /send/abc123
        length = int(self.headers.get("Content-Length", 0))
        message = self.rfile.read(length)
        sock = browsers.get(browser_id)
        if sock is None:
            self.send_error(404)
            return
        try:
            if action == "leave":
                sock.shutdown(socket.SHUT_RDWR)   # hang up, so listen() above ends
            else:
                message = b" ".join(message.splitlines())   # one message = one line
                sock.sendall(message + b"\n")
        except OSError:
            self.send_error(503, "Chat server is not running")
            return
        self.send_response(204)   # 204 = OK, nothing to send back
        self.end_headers()

    def log_message(self, *args):
        pass   # do not print every web request


# ---------- Part D: Start ----------
if __name__ == "__main__":
    ThreadingHTTPServer.allow_reuse_address = False   # do not allow two copies
    web = ThreadingHTTPServer(("0.0.0.0", WEB_PORT), WebHandler)
    link = f"http://{my_ip()}:{WEB_PORT}"
    print("Open this link on any phone or laptop on the same Wi-Fi:")
    print(f"    {link}")
    webbrowser.open(link)   # also open it on this laptop
    try:
        web.serve_forever()
    except KeyboardInterrupt:
        print("Stopped")
