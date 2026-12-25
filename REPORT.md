# Results

Each test sends 2000 messages in total, shared between the clients.
Computer: Windows, 2 CPU cores (4 logical), Python 3.11. Bold = the better one.

| Clients | Latency without pool (ms) | Latency with pool (ms) | Messages/s without pool | Messages/s with pool |
|---:|---:|---:|---:|---:|
| 1 | **0.10** | 0.19 | **9,593** | 5,312 |
| 10 | **3.67** | 3.71 | **2,517** | 2,342 |
| 50 | **75.44** | 81.43 | 584 | **590** |
| 100 | **276.03** | 314.19 | **333** | 307 |
| 200 | **1059.22** | 1295.52 | **169** | 146 |

![Latency](latency.png)
![Throughput](throughput.png)

## What I found

I made a chat server using Python sockets and tested it with 1, 10, 50, 100 and
200 clients. With 200 clients, the average latency was 1059.22 ms without a thread
pool and 1295.52 ms with one. The throughput was 169 messages per second without a
pool and 146 with one. With many clients, the version without a pool was slightly
faster in this run, but the two were close, because both versions do the same main
work: with 200 clients, 2000 messages become 400,000 sends. One limit of my test is
that the server and all the clients ran on the same computer, so they shared its CPU.

## What the results mean

- **With 1 client, no pool was clearly faster.** In the pool version, the main
  thread must pass each message to a worker, and that extra step takes time.
- **With many clients, there was no clear winner.** I ran the test three times, and
  the winner at 200 clients changed:

  | Run | Messages/s without pool | Messages/s with pool |
  |---|---:|---:|
  | 1 | 121 | **147** |
  | 2 | **159** | 147 |
  | 3 (the table above) | **169** | 146 |

- **The pool used far fewer threads.** With 200 clients, the server process had 204
  threads without a pool and 13 with one (this includes a few extra threads besides
  the clients' threads or workers). Both used about 21 seconds of CPU time. So here
  the pool saved threads, not time.
- **Both versions slow down as clients increase**, because every message goes to
  everyone.
- **Results depend on the computer.** The project guide's Linux computer showed the
  pool about 2.7 times faster at 200 clients. My computer did not show this.
