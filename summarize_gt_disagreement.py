"""Summarize manual GT vs CR_GT disagreement across dogs and obstacles.

Reads `Round2 Manual Alignments - <Dog>2.csv` files from
`Dipti Ground Truth/` (each contains separate sections for Aframe,
Teeter, Jump with an Error column = manual - CR_GT) and produces a
per-(dog, obstacle) summary of mean signed error and RMSE.

Output: paper/gt_disagreement_summary.csv

Usage:
    python summarize_gt_disagreement.py
"""

import csv
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
GT_DIR = os.path.join(ROOT, "Dipti Ground Truth")
OBSTACLES = ["Aframe", "Teeter", "Jump"]
DOGS = ["Arya", "Sass", "Tigger", "Vivi", "Zazu"]
EXCLUDE = {
    ("Tigger", "Jump", "Tigger_Jump_1"),
    ("Tigger", "Jump", "Tigger_Jump_2"),
}


def _parse_dog_csv(path, dog):
    """Yield (obstacle, rep_id, error_value) for each rep with a non-blank Error."""
    with open(path, newline="") as f:
        rows = list(csv.reader(f))

    current_obstacle = None
    error_idx = None
    for row in rows:
        if not any(cell.strip() for cell in row):
            continue
        first = row[0].strip()
        second = row[1].strip() if len(row) > 1 else ""

        # Section header: 2nd col reads "Manual Align Time".
        if second == "Manual Align Time":
            for ob in OBSTACLES:
                if first.startswith(ob):
                    current_obstacle = ob
                    break
            else:
                current_obstacle = None
            error_idx = next(
                (i for i, c in enumerate(row) if c.strip() == "Error"), None
            )
            continue

        if current_obstacle is None or error_idx is None:
            continue
        if error_idx >= len(row):
            continue
        cell = row[error_idx].strip()
        if not cell:
            continue
        try:
            err = float(cell)
        except ValueError:
            continue
        # Normalize rep_id: Arya's CSV uses bare numbers, others use full names.
        rep_id = first if "_" in first else f"{dog}_{current_obstacle}_{first}"
        if (dog, current_obstacle, rep_id) in EXCLUDE:
            continue
        yield current_obstacle, rep_id, err


def main():
    records = []
    for dog in DOGS:
        path = os.path.join(GT_DIR, f"Round2 Manual Alignments - {dog}2.csv")
        if not os.path.exists(path):
            print(f"[warn] missing {path}")
            continue
        for obstacle, rep_id, err in _parse_dog_csv(path, dog):
            records.append({"Dog": dog, "Obstacle": obstacle, "Rep": rep_id, "Error_ms": err})

    df = pd.DataFrame(records)
    summary = (
        df.groupby(["Dog", "Obstacle"])["Error_ms"]
        .agg(
            n="size",
            mean_signed_ms=lambda s: float(np.mean(s)),
            rmse_ms=lambda s: float(np.sqrt(np.mean(s ** 2))),
        )
        .round(1)
        .reset_index()
    )

    # Wide form: one row per dog, two columns per obstacle.
    wide = summary.pivot(index="Dog", columns="Obstacle",
                        values=["n", "mean_signed_ms", "rmse_ms"])
    wide = wide.reorder_levels([1, 0], axis=1).sort_index(axis=1)
    wide = wide[[(ob, stat) for ob in OBSTACLES
                 for stat in ("n", "mean_signed_ms", "rmse_ms")]]

    out_path = os.path.join(ROOT, "paper", "gt_disagreement_summary.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    wide.to_csv(out_path)
    print(f"Wrote {out_path}")
    print(wide)


if __name__ == "__main__":
    main()
