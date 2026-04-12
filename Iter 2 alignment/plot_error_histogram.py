"""
Plot a histogram of Error_ms values from an alignment CSV.

The CSV is expected to have:
- Folder
- Error_ms

Filtering:
- --include-dogs Arya,Vivi
- --exclude-dogs Arya,Vivi

If both are provided, include takes precedence.

Usage:
    python plot_error_histogram.py 'Iter 2 alignment/aframe/Aframe Apex Frames v2.csv'
    python plot_error_histogram.py 'Iter 2 alignment/aframe/Aframe Apex Frames v2.csv' --exclude-dogs Arya,Vivi,Sass,Tigger,Zazu
"""

import argparse
import os
from pathlib import Path

_MPL_CACHE = Path("/tmp/matplotlib-codex-cache")
_MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL_CACHE))
os.environ.setdefault("XDG_CACHE_HOME", str(_MPL_CACHE))

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def parse_names(value):
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def dog_name_from_folder(folder):
    return str(folder).split("_", 1)[0]


def filter_df(df, include_dogs=None, exclude_dogs=None):
    include_dogs = include_dogs or []
    exclude_dogs = exclude_dogs or []

    dog_series = df["Folder"].astype(str).map(dog_name_from_folder)
    if include_dogs:
        mask = dog_series.isin(include_dogs)
        return df.loc[mask].copy()
    if exclude_dogs:
        mask = ~dog_series.isin(exclude_dogs)
        return df.loc[mask].copy()
    return df.copy()


def plot_histogram(csv_path, output_path=None, include_dogs=None, exclude_dogs=None, bins=15, winsorize_pct=5):
    csv_path = Path(csv_path)
    df = pd.read_csv(csv_path)

    required = {"Folder", "Error_ms"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing required columns: {sorted(missing)}")

    filtered = filter_df(df, include_dogs=include_dogs, exclude_dogs=exclude_dogs)
    filtered = filtered[pd.to_numeric(filtered["Error_ms"], errors="coerce").notna()].copy()
    filtered["Error_ms"] = pd.to_numeric(filtered["Error_ms"], errors="coerce")

    if filtered.empty:
        raise ValueError("No rows with non-null Error_ms after filtering.")

    if output_path is None:
        stem = csv_path.stem
        suffix = "all"
        if include_dogs:
            suffix = "include_" + "_".join(include_dogs)
        elif exclude_dogs:
            suffix = "exclude_" + "_".join(exclude_dogs)
        output_path = csv_path.with_name(f"{stem} - Error Histogram - {suffix}.png")
    output_path = Path(output_path)

    # Winsorize: clamp extreme values to percentile bounds for display
    errors = filtered["Error_ms"].values
    lo = np.percentile(errors, winsorize_pct)
    hi = np.percentile(errors, 100 - winsorize_pct)
    n_clipped_lo = int((errors < lo).sum())
    n_clipped_hi = int((errors > hi).sum())
    n_clipped = n_clipped_lo + n_clipped_hi
    errors_display = np.clip(errors, lo, hi)

    fig, ax = plt.subplots(figsize=(10, 6), dpi=140)
    fig.patch.set_facecolor("#2b2b2b")
    ax.set_facecolor("#1e1e1e")

    ax.hist(errors_display, bins=bins, color="#00bcd4", alpha=0.85, edgecolor="#80deea")
    # Stats use original (un-winsorized) values
    ax.axvline(errors.mean(), color="#ffb74d", lw=2, ls="--", label=f"Mean: {errors.mean():.1f} ms")
    ax.axvline(np.median(errors), color="#69f0ae", lw=2, ls=":", label=f"Median: {np.median(errors):.1f} ms")

    ax.set_title(f"Error_ms Histogram\n{csv_path.name}", color="white", fontsize=12)
    ax.set_xlabel("Error_ms", color="#e0e0e0")
    ax.set_ylabel("Count", color="#e0e0e0")
    ax.tick_params(colors="#e0e0e0")
    for spine in ax.spines.values():
        spine.set_color("#555555")
    ax.grid(True, ls="--", alpha=0.2, color="#555555")
    ax.legend(fontsize=8, loc="upper right", framealpha=0.2, facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white")

    subtitle = f"n={len(filtered)}"
    if include_dogs:
        subtitle += f" | include={','.join(include_dogs)}"
    elif exclude_dogs:
        subtitle += f" | exclude={','.join(exclude_dogs)}"
    if n_clipped:
        subtitle += f" | {n_clipped} clipped to [{lo:.0f}, {hi:.0f}]"
    ax.text(0.01, 0.98, subtitle, transform=ax.transAxes, va="top", ha="left", color="#e0e0e0", fontsize=9)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Plot a histogram of Error_ms values from an alignment CSV.")
    parser.add_argument("csv_path", help="Path to CSV containing Folder and Error_ms columns")
    parser.add_argument("--output", help="Optional output PNG path")
    parser.add_argument("--include-dogs", help="Comma-separated dog names to include")
    parser.add_argument("--exclude-dogs", help="Comma-separated dog names to exclude")
    parser.add_argument("--bins", type=int, default=15, help="Histogram bin count")
    parser.add_argument("--winsorize-pct", type=float, default=5, help="Percentile to clip extremes at (default 5)")
    args = parser.parse_args()

    include_dogs = parse_names(args.include_dogs)
    exclude_dogs = parse_names(args.exclude_dogs)
    output = plot_histogram(
        args.csv_path,
        output_path=args.output,
        include_dogs=include_dogs,
        exclude_dogs=exclude_dogs,
        bins=args.bins,
        winsorize_pct=args.winsorize_pct,
    )
    print(output)


if __name__ == "__main__":
    main()
