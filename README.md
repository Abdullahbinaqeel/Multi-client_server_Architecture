# Multi-client Chat Server (Project 43)

A chat room in Python. Clients connect to one server, and every message is sent
to everyone. The server has two versions, **without** and **with** a thread pool,
and we compare their speed with 1, 10, 50, 100 and 200 clients.

## How to run

**First time only:** double-click `install.bat`. It installs everything the project
needs (Python and matplotlib). It needs the internet.

Then, on Windows, double-click:

| File | What it does |
|---|---|
| `run_server.bat` | **Start here.** Starts the server and opens the chat web page |
| `run_chat.bat` | Same, and also opens two terminal chat windows |
| `run_client.bat` | Any laptop: opens one terminal chat window |
| `run_test.bat` | Runs the speed test (about 1 minute) and draws the graphs |

Close the server windows before you run the speed test.

**For a step-by-step guide with screenshots, open `How_It_Works.pdf`.**

**To prepare for the viva, open `Viva_Guide.pdf`.**

**To use other laptops and phones, and to present the project, see `DEMO.md`.**

Or type the commands in a terminal opened in this folder:

```
python -m pip install -r requirements.txt   (only once, needed for the graphs)

python server.py                   (version 1, without a pool)
python server.py pool              (version 2, with a pool)
python client.py                   (in a new terminal, one per person)
python web_server.py               (in a new terminal, the web page)

python benchmark.py                (makes results.csv)
python plot.py                     (makes latency.png and throughput.png)
```

Type `quit` to leave the chat. Stop the server with Ctrl + C or close its window.

## The files

| File | Job |
|---|---|
| `server.py` | The hub. Contains both versions |
| `client.py` | Chat in the terminal |
| `web_server.py`, `chat.html` | The frontend: chat in a browser, on a phone or laptop |
| `benchmark.py` | Pretends to be up to 200 clients and measures the speed |
| `plot.py` | Draws the two graphs from `results.csv` |
| `install.bat`, `requirements.txt` | Installs what the project needs, and the list of packages |
| `REPORT.md` | The results and what they mean |

## How it works

```
Ali --- "Hi" ---> SERVER ---> Ali, Sara and Omar all get "Hi"
```

- **Version 1, without a pool:** each client gets its own thread, which waits for
  that client's messages. 200 clients = 200 threads.
- **Version 2, with a pool:** one main thread watches all clients using a
  *selector*. When a message arrives, it gives it to one of 10 workers.
  200 clients = still 10 workers.
- Both use the same `broadcast()` function, so the comparison is fair.

## What is different from the project guide

The guide's chat works on one computer only. I changed these things:

- `server.py`: `HOST` is `0.0.0.0` (accept clients from the network) instead of
  `127.0.0.1`. It also prints its address and who joins or leaves.
- `client.py`: asks for the server address, so it works from another laptop.
- `web_server.py` and `chat.html` (the web page) are new.

## Questions a teacher may ask

**What is the difference between `127.0.0.1` and `0.0.0.0`?** `127.0.0.1` accepts only
this computer. `0.0.0.0` also accepts other devices on the network.

**Why TCP and not UDP?** TCP delivers everything, in order. A chat must not lose messages.

**Why do we need locks?** Many threads use the `clients` list at once.
`clients_lock` protects the list. Each client's `send_lock` stops two messages
from being mixed together.

**Why does each message end with `\n`?** TCP is a stream of bytes and does not know
where a message ends. The new line marks the end.

**Why does the client use two threads?** One listens for messages while the other
waits for the keyboard. With one thread, you would see nothing new while typing.

**Why not give each pool worker one client?** 10 workers would be stuck with the
first 10 clients, and client 11 would have to wait. So a worker handles one
message and is then free again.

**What is a weakness of the pool version?** If one person sends two messages very
fast, two workers may send them in the wrong order.

**What are latency and throughput?** Latency is the time for one message to go to
the server and come back. Throughput is how many messages are handled per second.

## If something goes wrong

| You see | What to do |
|---|---|
| "Only one usage of each socket address" or "Server did not start" | Another server is running. Close it |
| `ConnectionRefusedError` | Start the server first |
| `python` is not recognized | Run `install.bat`, or install Python and tick "Add to PATH" |
| No module named 'matplotlib' | Run `install.bat` |
