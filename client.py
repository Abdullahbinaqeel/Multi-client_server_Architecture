# client.py - the program a person uses to chat.
#
# Start the server first, then run:  python client.py
# On another laptop, this is the only Python file you need.
import socket
import sys
import threading

PORT = 5050


# ---------- Part A: Show incoming messages (runs in its own thread) ----------
def show_messages(sock):
    try:
        for line in sock.makefile("r", encoding="utf-8"):
            print(line, end="")
    except OSError:
        pass
    print("Disconnected.")


# ---------- Part B: Connect and send ----------
name = input("Your name: ")
# The server window shows its address, for example 192.168.1.5
host = input("Server address (press Enter if it is on this computer): ").strip()
try:
    sock = socket.create_connection((host or "127.0.0.1", PORT), timeout=10)
except OSError:
    sys.exit("Cannot reach the server. Is it running? Same Wi-Fi? Right address?")
sock.settimeout(None)   # connected, so now wait for messages as long as needed
print("Type a message and press Enter. Type quit to leave.")

# One thread listens, while the main program below reads the keyboard.
threading.Thread(target=show_messages, args=(sock,), daemon=True).start()
while True:
    text = input()
    if text == "quit":
        break
    sock.sendall(f"{name}: {text}\n".encode("utf-8"))   # sockets only send bytes
sock.close()
