"""
Plot inter-annotator alignment differences as a grouped scatter/bar chart.
X-axis: clustered by dog. Y-axis: difference in ms.
Color-coded by obstacle type (consistent order across dogs).

Usage:
    python plot_alignment_by_dog.py
    python plot_alignment_by_dog.py --dogs Arya,Vivi,Sass
    python plot_alignment_by_dog.py --output my_plot.png
"""

import argparse
import os
from pathlib import Path
from collections import OrderedDict

_MPL_CACHE = Path("/tmp/matplotlib-codex-cache")
_MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL_CACHE))
os.environ.setdefault("XDG_CACHE_HOME", str(_MPL_CACHE))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

try:
    import openpyxl
except ImportError:
    raise ImportError("openpyxl is required: pip install openpyxl")


XLSX_PATH = os.path.join(os.path.dirname(__file__), "Manual Alignment Times.xlsx")
DEFAULT_DOGS = ["Arya", "Vivi", "Sass", "Zazu", "Tigger"]

# Fixed obstacle order and colors
OBSTACLE_ORDER = ["Aframe", "Flat", "Teeter", "Weave", "Tunnel", "Jump", "Dogwalk"]
OBSTACLE_COLORS = OrderedDict([
    ("Aframe",  "#00bcd4"),
    ("Flat",    "#69f0ae"),
    ("Teeter",  "#ffb74d"),
    ("Weave",   "#e040fb"),
    ("Tunnel",  "#448aff"),
    ("Jump",    "#ff5252"),
    ("Dogwalk", "#f06292"),
])


def extract_data(xlsx_path, dogs):
    wb = openpyxl.load_workbook(xlsx_path)
    records = []
    for dog in dogs:
        if dog not in wb.sheetnames:
            print(f"Warning: sheet '{dog}' not found, skipping")
            continue
        ws = wb[dog]
        for row in range(2, ws.max_row + 1):
            a = ws.cell(row, 1).value
            b = ws.cell(row, 2).value
            e = ws.cell(row, 5).value
            if not (a and isinstance(a, str) and "_" in a):
                continue
            if b is None or e is None:
                continue
            if not isinstance(b, (int, float)) or not isinstance(e, (int, float)):
                continue

            if abs(b) < 100 and abs(e) < 100:
                diff_ms = (b - e) * 1000
            else:
                diff_ms = b - e


            parts = a.split("_")
            obstacle = parts[1] if len(parts) >= 3 else "Unknown"

            if abs(diff_ms) > 5000:
                print(f"  Skipping outlier {a}: diff={diff_ms:.0f}ms")
                continue

            records.append({
                "dog": dog,
                "obstacle": obstacle,
                "label": a,
                "diff_ms": diff_ms,
            })
    return records


def plot_by_dog(records, output_path=None):
    if not records:
        print("No data to plot.")
        return None

    fig, ax = plt.subplots(figsize=(14, 6), dpi=140)
    fig.patch.set_facecolor("#2b2b2b")
    ax.set_facecolor("#1e1e1e")

    dogs = list(dict.fromkeys(r["dog"] for r in records))  # preserve input order
    obs_present = [o for o in OBSTACLE_ORDER if any(r["obstacle"] == o for r in records)]

    # Group records by dog, preserving obstacle order within each cluster
    from collections import defaultdict
    dog_records = defaultdict(list)
    for r in records:
        dog_records[r["dog"]].append(r)
    # Sort each dog's records by obstacle order
    for dog in dog_records:
        dog_records[dog].sort(key=lambda r: OBSTACLE_ORDER.index(r["obstacle"])
                              if r["obstacle"] in OBSTACLE_ORDER else 99)

    # Layout: bars touching within a cluster, wide gap between dogs
    bar_width = 0.18
    gap = bar_width * 6  # wide gap between dog clusters
    dog_centers = {}
    bar_positions = []  # (x_pos, record) for each bar
    x = 0
    for dog in dogs:
        recs = dog_records[dog]
        n = len(recs)
        cluster_start = x
        for i, r in enumerate(recs):
            bar_positions.append((x, r))
            x += bar_width
        dog_centers[dog] = cluster_start + (n - 1) * bar_width / 2
        x += gap  # space before next dog

    # Plot bars
    for x_pos, r in bar_positions:
        color = OBSTACLE_COLORS.get(r["obstacle"], "#ffffff")
        ax.bar(
            x_pos, r["diff_ms"], width=bar_width,
            color=color, edgecolor="#444444", linewidth=0.5,
            alpha=0.9, zorder=5,
        )

    # Zero line
    ax.axhline(0, color="#888888", lw=1, ls="-", alpha=0.5)

    # Dog labels on x-axis
    ax.set_xticks([dog_centers[d] for d in dogs])
    ax.set_xticklabels(dogs, fontsize=11, fontweight="bold")

    # Obstacle color legend
    legend_patches = []
    for obs in obs_present:
        legend_patches.append(mpatches.Patch(
            facecolor=OBSTACLE_COLORS.get(obs, "#ffffff"),
            edgecolor="white", label=obs,
        ))
    ax.legend(
        handles=legend_patches, fontsize=8, loc="upper right",
        framealpha=0.3, facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white",
    )

    # Styling
    ax.set_title(
        "Inter-Annotator Alignment Difference by Dog\n(B − E from Manual Alignment Times.xlsx)",
        color="white", fontsize=12,
    )
    ax.set_ylabel("Difference (ms)", color="#e0e0e0", fontsize=11)
    ax.tick_params(colors="#e0e0e0")
    for spine in ax.spines.values():
        spine.set_color("#555555")
    ax.grid(True, axis="y", ls="--", alpha=0.2, color="#555555")

    subtitle = f"n={len(records)} | dogs: {', '.join(dogs)}"
    ax.text(0.01, 0.98, subtitle, transform=ax.transAxes,
            va="top", ha="left", color="#e0e0e0", fontsize=9)

    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(XLSX_PATH),
            "alignment_by_dog.png",
        )
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return str(output_path)


def main():
    parser = argparse.ArgumentParser(description="Plot alignment diffs clustered by dog, colored by obstacle")
    parser.add_argument("--xlsx", default=XLSX_PATH, help="Path to xlsx file")
    parser.add_argument("--dogs", default=",".join(DEFAULT_DOGS),
                        help="Comma-separated dog names (sheet names)")
    parser.add_argument("--output", default=None, help="Output PNG path")
    args = parser.parse_args()

    dogs = [d.strip() for d in args.dogs.split(",")]
    records = extract_data(args.xlsx, dogs)
    print(f"{len(records)} data points extracted")
    out = plot_by_dog(records, output_path=args.output)
    if out:
        print(f"Saved: {out}")


if __name__ == "__main__":
    main()
