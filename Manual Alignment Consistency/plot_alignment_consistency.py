"""
Plot a histogram of manual alignment consistency (col B - col E) from
Manual Alignment Times.xlsx for specified dog sheets.

Col B = one annotator's manual alignment offset (ms)
Col E = another annotator's manual alignment offset (ms)
F = B - E = inter-annotator difference (ms)

For sheets where B and E are in seconds (small values), the diff is
converted to ms by multiplying by 1000.

Usage:
    python plot_alignment_consistency.py
    python plot_alignment_consistency.py --dogs Arya,Vivi,Sass
    python plot_alignment_consistency.py --output my_plot.png
"""

import argparse
import os
from pathlib import Path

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

# Dog colors
DOG_COLORS = {
    "Arya": "#00bcd4",
    "Vivi": "#69f0ae",
    "Sass": "#ffb74d",
    "Zazu": "#e040fb",
    "Tigger": "#ff5252",
    "Cayenne": "#448aff",
    "Chester": "#80deea",
    "Delta": "#f06292",
    "Derby": "#aed581",
    "Dolphin": "#ce93d8",
    "Goose": "#ffcc80",
    "Izzy": "#90caf9",
    "Jyn": "#ef9a9a",
    "Kahlua": "#a5d6a7",
    "Nico": "#b39ddb",
}

# Obstacle hatch patterns
OBSTACLE_HATCHES = {
    "Aframe": "",
    "Flat": "//",
    "Teeter": "\\\\",
    "Weave": "xx",
    "Tunnel": "..",
    "Jump": "||",
    "Dogwalk": "--",
}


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

            # Determine if values are in seconds (small) or ms (large)
            if abs(b) < 100 and abs(e) < 100:
                diff_ms = (b - e) * 1000
            else:
                diff_ms = b - e

            parts = a.split("_")
            obstacle = parts[1] if len(parts) >= 3 else "Unknown"

            # Filter out clear unit-mismatch outliers (> 5000ms diff)
            if abs(diff_ms) > 5000:
                print(f"  Skipping outlier {a}: diff={diff_ms:.0f}ms (likely units mismatch)")
                continue

            records.append({
                "dog": dog,
                "obstacle": obstacle,
                "label": a,
                "diff_ms": diff_ms,
            })
    return records


def _compute_rmse_tables(records):
    """Compute RMSE per dog (across obstacles) and per obstacle (across dogs)."""
    from collections import defaultdict
    by_dog = defaultdict(list)
    by_obs = defaultdict(list)
    for r in records:
        by_dog[r["dog"]].append(r["diff_ms"])
        by_obs[r["obstacle"]].append(r["diff_ms"])

    dog_rmse = {}
    for dog in sorted(by_dog):
        vals = np.array(by_dog[dog])
        dog_rmse[dog] = np.sqrt(np.mean(vals ** 2))

    obs_rmse = {}
    for obs in sorted(by_obs):
        vals = np.array(by_obs[obs])
        obs_rmse[obs] = np.sqrt(np.mean(vals ** 2))

    return dog_rmse, obs_rmse


def plot_consistency(records, output_path=None, bins=20, bin_width_ms=None):
    if not records:
        print("No data to plot.")
        return None

    fig, ax = plt.subplots(figsize=(14, 7), dpi=140)
    fig.patch.set_facecolor("#2b2b2b")
    ax.set_facecolor("#1e1e1e")

    all_diffs = [r["diff_ms"] for r in records]
    diffs = np.array(all_diffs)

    # Use fixed bin width if specified, otherwise use bin count
    if bin_width_ms:
        lo = np.floor(diffs.min() / bin_width_ms) * bin_width_ms
        hi = np.ceil(diffs.max() / bin_width_ms) * bin_width_ms
        bin_edges = np.arange(lo, hi + bin_width_ms, bin_width_ms)
    else:
        bin_edges = np.histogram_bin_edges(all_diffs, bins=bins)

    ax.hist(
        all_diffs, bins=bin_edges,
        color="#00bcd4", edgecolor="#80deea", linewidth=0.5,
        alpha=0.85,
    )

    # Stats
    ax.axvline(diffs.mean(), color="#ffb74d", lw=2, ls="--",
               label=f"Mean: {diffs.mean():.1f} ms")
    ax.axvline(np.median(diffs), color="#69f0ae", lw=2, ls=":",
               label=f"Median: {np.median(diffs):.1f} ms")

    ax.legend(
        fontsize=8, loc="upper right",
        framealpha=0.3, facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white",
    )

    ax.set_title(
        "Inter-Annotator Alignment Difference (B − E)\nManual Alignment Times.xlsx",
        color="white", fontsize=12,
    )
    ax.set_xlabel("Difference (ms)", color="#e0e0e0")
    ax.set_ylabel("Count", color="#e0e0e0")
    ax.tick_params(colors="#e0e0e0")
    for spine in ax.spines.values():
        spine.set_color("#555555")
    ax.grid(True, ls="--", alpha=0.2, color="#555555")

    dogs_present = sorted(set(r["dog"] for r in records))
    subtitle = f"n={len(records)} | dogs: {', '.join(dogs_present)}"
    ax.text(0.01, 0.98, subtitle, transform=ax.transAxes,
            va="top", ha="left", color="#e0e0e0", fontsize=9)

    # RMSE tables
    dog_rmse, obs_rmse = _compute_rmse_tables(records)

    # Build table text: two side-by-side mini-tables
    dog_header = "RMSE by Dog"
    dog_lines = [f"  {d}: {v:.0f} ms" for d, v in sorted(dog_rmse.items())]
    obs_header = "RMSE by Obstacle"
    obs_lines = [f"  {o}: {v:.0f} ms" for o, v in sorted(obs_rmse.items())]

    # Place dog table on the left side of the plot
    dog_text = dog_header + "\n" + "\n".join(dog_lines)
    ax.text(0.01, 0.72, dog_text, transform=ax.transAxes,
            va="top", ha="left", color="#e0e0e0", fontsize=8,
            fontfamily="monospace",
            bbox=dict(facecolor="#2b2b2b", alpha=0.7, edgecolor="#555555", boxstyle="round,pad=0.4"))

    # Place obstacle table next to the dog table
    obs_text = obs_header + "\n" + "\n".join(obs_lines)
    ax.text(0.18, 0.72, obs_text, transform=ax.transAxes,
            va="top", ha="left", color="#e0e0e0", fontsize=8,
            fontfamily="monospace",
            bbox=dict(facecolor="#2b2b2b", alpha=0.7, edgecolor="#555555", boxstyle="round,pad=0.4"))

    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(XLSX_PATH),
            "alignment_consistency_histogram.png",
        )
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return str(output_path)


def main():
    parser = argparse.ArgumentParser(description="Plot inter-annotator alignment consistency histogram")
    parser.add_argument("--xlsx", default=XLSX_PATH, help="Path to the xlsx file")
    parser.add_argument("--dogs", default=",".join(DEFAULT_DOGS),
                        help="Comma-separated dog names (sheet names)")
    parser.add_argument("--output", default=None, help="Output PNG path")
    parser.add_argument("--bins", type=int, default=20, help="Number of histogram bins")
    parser.add_argument("--bin-width-ms", type=float, default=None, help="Fixed bin width in ms (overrides --bins)")
    args = parser.parse_args()

    dogs = [d.strip() for d in args.dogs.split(",")]
    records = extract_data(args.xlsx, dogs)
    print(f"\n{len(records)} data points extracted")
    out = plot_consistency(records, output_path=args.output, bins=args.bins, bin_width_ms=args.bin_width_ms)
    if out:
        print(f"Saved: {out}")


if __name__ == "__main__":
    main()
