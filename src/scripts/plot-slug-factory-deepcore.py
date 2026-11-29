"""Regenerate the blog's labeled deepcore graph from its published timing CSV.

Run with Python 3 and Matplotlib. An optional argument saves a PNG preview.
"""

import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "downloads/slug-factory-deepcore-timings.csv"
OUTPUT = ROOT / "posts/images/slug-factory-deepcore-timings.svg"


def duration(seconds):
    seconds = Decimal(str(seconds))
    if seconds < 60:
        return f"{seconds:.1f} s"
    hours, rest = divmod(int(seconds.quantize(Decimal("1"), rounding=ROUND_HALF_UP)), 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours}h{minutes:02d}m{seconds:02d}s" if hours else f"{minutes}m{seconds:02d}s"


with SOURCE.open() as source:
    rows = list(csv.DictReader(source))
assert [int(row["digits"]) for row in rows] == list(range(20, 161, 5))

plt.rcParams.update({
    "font.family": ["DejaVu Sans", "sans-serif"],
    "font.size": 10,
    "text.color": "#263238",
    "axes.labelcolor": "#465335",
    "xtick.color": "#465335",
    "ytick.color": "#465335",
    "svg.fonttype": "none",
    "svg.hashsalt": "slug-factory-deepcore",
})

fig = plt.figure(figsize=(8.5, 7.6), facecolor="white")
fig.text(.105, .968, "Deepcore factoring times", fontsize=18, weight="bold")
fig.text(.105, .934, "Complete factorizations · elapsed wall time", fontsize=10.5, color="#586451")

panels = [
    (20, 70, .705, (.12, 40), [.2, 1, 10], ["0.2 s", "1 s", "10 s"], "QS", "#8b641f"),
    (75, 115, .410, (60, 3000), [60, 300, 1800], ["1 min", "5 min", "30 min"], "GNFS", "#576444"),
    (120, 160, .115, (1200, 140000), [1800, 7200, 21600, 86400], ["30 min", "2 h", "6 h", "24 h"], "GNFS", "#576444"),
]

for low, high, bottom, limits, ticks, tick_labels, method, color in panels:
    ax = fig.add_axes([.105, bottom, .855, .180])
    selected = [row for row in rows if low <= int(row["digits"]) <= high]
    x = [int(row["digits"]) for row in selected]
    y = [float(row["wall_seconds"]) for row in selected]
    ax.set_yscale("log")
    ax.set_ylim(*limits)
    ax.set_xlim(low - 2.5, high + 2.5)
    ax.set_xticks(x)
    ax.set_xlabel("Decimal digits", fontsize=10, labelpad=7)
    ax.set_title(f"{method} · {low}–{high} digits", fontsize=12, weight="bold", loc="left", pad=10)
    ax.set_yticks(ticks, labels=tick_labels)
    ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y", color="#e3e3dc", linewidth=.8)
    ax.set_axisbelow(True)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    for side in ["left", "bottom"]:
        ax.spines[side].set_color("#aaa9a2")
        ax.spines[side].set_linewidth(.7)
    ax.tick_params(length=3, labelsize=9.5)
    ax.plot(x, y, color=color, linewidth=1.7, marker="o", markersize=4.7, zorder=3)
    for index, (digits, seconds) in enumerate(zip(x, y)):
        alignment = "left" if index == 0 else "right" if index == len(x) - 1 else "center"
        ax.annotate(duration(seconds), (digits, seconds), xytext=(0, 10),
                    textcoords="offset points", ha=alignment, va="bottom",
                    fontsize=9.2, color=color)

fig.text(.105, .023, "Logarithmic time axes · Each point is labeled with its elapsed time", fontsize=9.5, color="#586451")
fig.savefig(OUTPUT, metadata={
    "Title": "Slug Factory: elapsed factoring time on deepcore, 20–160 digits",
    "Description": "All 29 completed factorizations, with a numerical elapsed-time label at every point. Three panels cover 20–70, 75–115, and 120–160 digits, with logarithmic time axes.",
    "Date": "2026-11-28",
})
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=150)
plt.close(fig)
print(f"Wrote {OUTPUT} from {len(rows)} timing records.")
