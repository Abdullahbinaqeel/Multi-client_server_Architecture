# How to show the project

## What runs where

| Device | What it needs | What to do |
|---|---|---|
| **Main laptop** | Python and this whole folder | Double-click `run_server.bat` |
| **Another laptop, in the terminal** | Python, `client.py` and `run_client.bat` | Double-click `run_client.bat`, then type the server address |
| **Phone or any other laptop** | Only a browser | Open the link shown in the "Web Page" window |

All devices must be on the **same Wi-Fi**. Internet access is not needed.
With only one laptop, `run_chat.bat` also opens two terminal chat windows.

## Before the demo

1. Connect the laptop and phones to the same Wi-Fi. University Wi-Fi often stops
   devices from reaching each other. If so, turn on a **phone hotspot** and connect
   everything to it.
2. If Windows Firewall asks about Python, click **Allow**.
3. Try it once with the real devices.

## The demo (about 5 minutes)

1. **Start.** Run `run_server.bat`. The chat page opens in the browser. Say: "This laptop is the server, the hub."
2. **Join.** Join from a laptop and a phone. Point at the server window:
   `joined. Online now: 2`.
3. **Chat.** Send a message from the phone. It appears on every device.
   Say: "One message came in, and the server sent a copy to everyone."
4. **Leave.** Tap Leave on the phone. The server says `Someone left` and the
   others keep chatting. Say: "One client leaving does not crash the server."
5. **Thread pool.** Close both server windows, run `run_server.bat` again and type 2.
   Say: "The chat looks the same, but now 10 workers share all the messages."
6. **Speed.** Open `latency.png` and `throughput.png` and explain `REPORT.md`.

## How the devices connect

```
Laptop client.py ------------- TCP ------------------> server.py (port 5050)
                                                          ^
Any browser ----- HTTP ---> web_server.py ----- TCP ------+
                            (port 5051)
```

A browser cannot open a plain TCP socket, so `web_server.py` translates. For
`server.py`, a browser is a normal client. It shows browsers as `127.0.0.1`, because their
connection comes from `web_server.py` on the same laptop.

## If a device cannot connect

| Problem | What to do |
|---|---|
| The page does not load | Same Wi-Fi? Mobile data off? Typed `http://` and `:5051`? |
| "Cannot reach the server" | Check the address in the "Chat Server" window |
| Everything is right, but still nothing | The Wi-Fi blocks devices. Use a phone hotspot |
| It worked yesterday, not today | The address can change. Read it again from the window |

The chat has no password, so anyone on the same Wi-Fi can join. Close the server
windows after the demo.
