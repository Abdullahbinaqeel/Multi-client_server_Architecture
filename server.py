# server.py - the hub. Every message it receives is sent to all clients.
#
# Run version 1 (one thread per client):  python server.py
# Run version 2 (thread pool):            python server.py pool
import selectors
import socket
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

# ---------- Part A: Settings ----------
HOST = "0.0.0.0"     # accept clients from this computer AND the same Wi-Fi
PORT = 5050          # the "door number" clients knock on
POOL_SIZE = 10       # how many workers the thread pool has

clients = {}                      # each connected client and its send lock
clients_lock = threading.Lock()   # protects the clients list


# ---------- Part B: Someone joins or leaves ----------
def add_client(conn, address):
    # TCP_NODELAY = send small messages right away, do not wait
    conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    with clients_lock:
        clients[conn] = threading.Lock()
        print(f"{address[0]} joined. Online now: {len(clients)}")
        try:
            conn.sendall(b"Welcome to the chat!\n")
        except OSError:
            pass   # left already, the reading code will notice and remove it


def remove_client(conn):
    with clients_lock:
        clients.pop(conn, None)
        print(f"Someone left. Online now: {len(clients)}")
    conn.close()


# ---------- Part C: Send a message to everyone ----------
def broadcast(message):
    with clients_lock:                   # copy the list quickly, then unlock it
        everyone = list(clients.items())
    for conn, send_lock in everyone:
        try:
            with send_lock:              # one thread at a time writes to a client
                conn.sendall(message)
        except OSError:
            pass   # this client has just left, skip it


# ---------- Part D: Version 1, WITHOUT a thread pool ----------
def handle_client(conn, address):
    # This function runs in its own thread, one thread for each client.
    add_client(conn, address)
    try:
        for line in conn.makefile("rb"):   # waits here for the next message
            broadcast(line)
    except OSError:
        pass
    remove_client(conn)


def run_with_threads(server):
    while True:
        conn, address = server.accept()    # waits here for a new client
        t = threading.Thread(target=handle_client, args=(conn, address), daemon=True)
        t.start()


# ---------- Parts E and F: Version 2, WITH a thread pool ----------
def run_with_pool(server):
    pool = ThreadPoolExecutor(max_workers=POOL_SIZE)   # the team of 10 workers
    watcher = selectors.DefaultSelector()              # watches all sockets at once
    watcher.register(server, selectors.EVENT_READ)
    unfinished = {}   # half-received text for each client

    while True:
        for key, events in watcher.select():   # who has something for us?
            conn = key.fileobj

            if conn is server:   # someone new is connecting
                new_conn, address = server.accept()
                add_client(new_conn, address)
                unfinished[new_conn] = b""
                watcher.register(new_conn, selectors.EVENT_READ)
                continue

            try:
                data = conn.recv(4096)
            except OSError:
                data = b""

            if not data:   # empty data means the client left
                watcher.unregister(conn)
                del unfinished[conn]
                remove_client(conn)
                continue

            # A message is complete when it ends with \n.
            # Keep the last, incomplete piece until the rest arrives.
            unfinished[conn] += data
            *lines, unfinished[conn] = unfinished[conn].split(b"\n")
            for line in lines:
                pool.submit(broadcast, line + b"\n")   # a free worker sends it


# ---------- Part G: Start the server ----------
def my_ip():
    # Finds this computer's address on the Wi-Fi. connect() on a UDP socket
    # sends nothing, it only makes Windows choose the right network.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except OSError:   # no internet, so ask by computer name instead
            return socket.gethostbyname(socket.gethostname())


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "threads"
    server = socket.create_server((HOST, PORT), backlog=200)
    print(f"Server is running on port {PORT}, mode: {mode}")
    print(f"Server address for other laptops: {my_ip()}")
    try:
        if mode == "pool":
            run_with_pool(server)
        else:
            run_with_threads(server)
    except KeyboardInterrupt:
        print("Server stopped")
