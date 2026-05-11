"""Summarize per-dog alignment error for an obstacle, comparing two pipelines.

Reads the obstacle's `<Obstacle> Alignment Results.csv` from
`Iter3/<obstacle>/` and `Iter3-H0/<obstacle>/`, groups by dog (the leading
token of the `Folder` column), and writes one row per dog with the median
absolute error and RMSE of the signed `Error_ms` column for each pipeline.

Output is written to `paper/<Obstacle>_summary.csv`.

Usage:
    python summarize_results.py Aframe
    python summarize_results.py Jump
    python summarize_results.py Teeter
"""

import argparse
import csv
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))

# Reps to drop from all per-dog summaries (corrupted source data).
EXCLUDE_FOLDERS = {"Tigger_Jump_1", "Tigger_Jump_2"}


def _results_path(iter_dir, obstacle):
    return os.path.join(
        ROOT, iter_dir, obstacle.lower(), f"{obstacle} Alignment Results.csv"
    )


def _load(path):
    """Read just the Folder and Error_ms columns, tolerant to unquoted commas
    in the trailing Notes column."""
    rows = []
    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        try:
            folder_idx = header.index("Folder")
            error_idx = header.index("Error_ms")
        except ValueError as exc:
            raise ValueError(f"Missing 'Folder' or 'Error_ms' in {path}") from exc
        for row in reader:
            if len(row) <= max(folder_idx, error_idx):
                continue
            if row[folder_idx] in EXCLUDE_FOLDERS:
                continue
            rows.append((row[folder_idx], row[error_idx]))

    df = pd.DataFrame(rows, columns=["Folder", "Error_ms"])
    df["Error_ms"] = pd.to_numeric(
        df["Error_ms"].astype(str).str.replace("+", "", regex=False),
        errors="coerce",
    )
    df = df.dropna(subset=["Error_ms"]).copy()
    df["Dog"] = df["Folder"].astype(str).str.split("_", n=1).str[0]
    return df


def _per_dog_stats(df, prefix):
    grouped = df.groupby("Dog")["Error_ms"]
    out = pd.DataFrame({
        f"{prefix}_n": grouped.size(),
        f"{prefix}_median_abs_ms": grouped.apply(lambda s: float(np.median(np.abs(s)))),
        f"{prefix}_rmse_ms": grouped.apply(lambda s: float(np.sqrt(np.mean(s ** 2)))),
    })
    return out.round(1)


def summarize(obstacle, h0_dir="Iter3-H0", other_dir="Iter3", out_dir="paper", from_dir=None):
    if from_dir:
        base = from_dir if os.path.isabs(from_dir) else os.path.join(ROOT, from_dir)
        h0_candidates = [
            os.path.join(base, f"{obstacle} Alignment Results-H0.csv"),
            os.path.join(base, f"{obstacle} Alignment Results -H0.csv"),
        ]
        h0_path = next((p for p in h0_candidates if os.path.exists(p)), h0_candidates[0])
        other_path = os.path.join(base, f"{obstacle} Alignment Results.csv")
    else:
        h0_path = _results_path(h0_dir, obstacle)
        other_path = _results_path(other_dir, obstacle)

    for label, path in [("H0", h0_path), ("Other", other_path)]:
        if not os.path.exists(path):
            print(f"[error] {label} results not found at {path}", file=sys.stderr)
            sys.exit(1)

    h0_stats = _per_dog_stats(_load(h0_path), "H0")
    other_stats = _per_dog_stats(_load(other_path), "Heuristic")
    summary = h0_stats.join(other_stats, how="outer").reset_index()

    os.makedirs(os.path.join(ROOT, out_dir), exist_ok=True)
    out_path = os.path.join(ROOT, out_dir, f"{obstacle}_summary.csv")
    summary.to_csv(out_path, index=False)
    print(f"Wrote {out_path}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obstacle", help="e.g. Aframe, Jump, Teeter")
    parser.add_argument("--h0-dir", default="Iter3-H0")
    parser.add_argument("--other-dir", default="Iter3")
    parser.add_argument("--out-dir", default="paper")
    parser.add_argument(
        "--from-dir",
        default=None,
        help=("Directory containing both '<Obstacle> Alignment Results.csv' "
              "and '<Obstacle> Alignment Results-H0.csv' (overrides --h0-dir/--other-dir)."),
    )
    args = parser.parse_args()
    summarize(args.obstacle, args.h0_dir, args.other_dir, args.out_dir, args.from_dir)
