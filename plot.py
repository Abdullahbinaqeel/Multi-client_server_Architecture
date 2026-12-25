# plot.py - turns results.csv into two graphs.
#
# Run benchmark.py first, then:  python plot.py
import csv
import matplotlib.pyplot as plt

with open("results.csv") as f:
    rows = list(csv.DictReader(f))


def draw(column, title, y_label, file_name, scale):
    plt.figure(figsize=(7, 4))
    # One line on the graph for each version of the server
    for mode, name, color in [("threads", "Without thread pool", "#257de0"),
                              ("pool", "With thread pool", "#f47230")]:
        x = [int(row["clients"]) for row in rows if row["mode"] == mode]
        y = [float(row[column]) for row in rows if row["mode"] == mode]
        plt.plot(x, y, marker="o", linewidth=2, color=color, label=name)
    plt.title(title)
    plt.xlabel("Number of clients")
    plt.ylabel(y_label)
    plt.yscale(scale)
    plt.gca().yaxis.set_major_formatter("{x:,.0f}")
    plt.grid(color="#e5e5e5")
    plt.legend()
    plt.tight_layout()
    plt.savefig(file_name, dpi=200)


draw("latency_ms", "Latency (lower is better)",
     "Average latency (ms)", "latency.png", "linear")
draw("messages_per_second", "Throughput (higher is better)",
     "Messages per second (log scale)", "throughput.png", "log")
print("Saved latency.png and throughput.png")
