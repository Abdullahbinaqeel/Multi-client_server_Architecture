# benchmark.py - pretends to be 1 to 200 clients and measures the speed.
#
# It starts the server by itself, so stop any other server first.
# Run:  python benchmark.py
import csv
import socket
import subprocess
import sys
import threading
import time

# ---------- Part A: Settings ----------
HOST = "127.0.0.1"
PORT = 5050
CLIENT_COUNTS = [1, 10, 50, 100, 200]
TOTAL_MESSAGES = 2000   # shared between all clients in each test


# ---------- Part B: Connect one fake client ----------
def connect():
    sock = socket.create_connection((HOST, PORT), timeout=60)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    reader = sock.makefile("rb")
    reader.readline()   # wait for the welcome message
    return sock, reader


# ---------- Part C: What each fake client does ----------
def fake_client(number, sock, reader, my_count, total, start_line, latencies):
    my_message = f"client {number}: hello everyone\n".encode()
    start_line.wait()   # all clients start together
    sent_at = time.perf_counter()
    sock.sendall(my_message)
    sent = 1
    for _ in range(total):   # everyone receives every message
        line = reader.readline()
        if line == my_message:   # my own message came back
            latencies.append(time.perf_counter() - sent_at)
            if sent < my_count:
                sent_at = time.perf_counter()
                sock.sendall(my_message)
                sent += 1


# ---------- Parts D and E: Run one test with n clients ----------
def run_test(n):
    my_count = TOTAL_MESSAGES // n   # messages each client sends
    total = my_count * n
    latencies = []
    start_line = threading.Barrier(n + 1)   # n clients + this main thread
    connections = [connect() for _ in range(n)]

    threads = []
    for number, (sock, reader) in enumerate(connections):
        t = threading.Thread(target=fake_client, args=(
            number, sock, reader, my_count, total, start_line, latencies))
        t.start()
        threads.append(t)

    start_line.wait()   # GO!
    began = time.perf_counter()
    for t in threads:
        t.join()
    seconds = time.perf_counter() - began

    for sock, reader in connections:
        reader.close()
        sock.close()

    average_ms = sum(latencies) / len(latencies) * 1000   # seconds -> ms
    throughput = total / seconds
    return round(average_ms, 2), round(throughput)


# ---------- Part F: Test both versions and save ----------
if __name__ == "__main__":
    rows = []
    for mode in ["threads", "pool"]:
        server = subprocess.Popen([sys.executable, "server.py", mode],
                                  stdout=subprocess.DEVNULL)   # hide "joined" lines
        time.sleep(1)   # give the server a moment to start
        if server.poll() is not None:
            sys.exit("Server did not start. Close any other server first.")

        for n in CLIENT_COUNTS:
            latency, throughput = run_test(n)
            print(mode, n, "clients:", latency, "ms,", throughput, "messages/s")
            rows.append([mode, n, latency, throughput])

        server.terminate()
        server.wait()

    with open("results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["mode", "clients", "latency_ms", "messages_per_second"])
        writer.writerows(rows)
    print("Saved results.csv")
