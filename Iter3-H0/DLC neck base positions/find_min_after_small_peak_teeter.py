"""
Find, for each teeter rep, the global "minimum" in the neck-base Y position
that occurs *after* the first "peak" whose Y value is <= MAX_PEAK_Y px
(default 325).

Convention (matches the inverted-display plots):
  - "peak"    : local maximum in the *inverted* view = local MIN in raw Y
                (i.e. keypoint goes high in the frame).
  - "minimum" : global minimum in the inverted view = global MAX in raw Y
                (i.e. keypoint at lowest point in the frame).

So in raw image-space Y this script:
  1. Finds the first local-min in Y whose value is <= MAX_PEAK_Y, and
  2. Returns the global max of Y over all frames after that local-min.

Output:
  - A summary CSV with one row per rep:
      rep, total_frames, peak_frame, peak_y, min_frame, min_y
  - PNG plots overlaying the qualifying peak and the post-peak global min on
    the (smoothed) Y curve.

Inputs:
  Iter3/DLC neck base positions/neck_base_csvs/<Dog>_Teeter/rep*_neck_base.csv
"""

import csv
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks, savgol_filter


HERE = os.path.dirname(os.path.abspath(__file__))
CSV_ROOT = os.path.join(HERE, "neck_base_csvs")
OUT_DIR = os.path.join(HERE, "teeter_min_after_small_peak")
SUMMARY_CSV = os.path.join(OUT_DIR, "teeter_min_after_small_peak_summary.csv")

FPS = 240.0
MAX_PEAK_Y = 330.0          # the qualifying peak must be <= this Y value (px)
PEAK_DISTANCE_S = 0.12       # min separation between detected peaks
PEAK_PROMINENCE_SCALE = 0.12 # prominence threshold scale (vs std of Y)

SMOOTH_WINDOW = 21          # frames; ~88 ms at 240 fps
SMOOTH_POLYORDER = 3


def load_y(csv_path):
    """Load (frames, y) arrays. Zero-padded rows are turned into NaN."""
    frames, ys = [], []
    with open(csv_path) as f:
        r = csv.DictReader(f)
        for row in r:
            frames.append(int(row["frame"]))
            x = float(row["x"])
            y = float(row["y"])
            if x == 0.0 and y == 0.0:
                ys.append(np.nan)
            else:
                ys.append(y)
    return np.asarray(frames), np.asarray(ys, dtype=float)


def smooth_y(y):
    """Linearly interpolate NaNs, then Savitzky-Golay smooth."""
    if np.all(np.isnan(y)):
        return y
    valid = ~np.isnan(y)
    if not valid.any():
        return y
    idx = np.arange(len(y))
    y_filled = np.interp(idx, idx[valid], y[valid])
    win = min(SMOOTH_WINDOW, len(y_filled) // 2 * 2 + 1)
    if win < 5 or len(y_filled) < win:
        return y_filled
    return savgol_filter(y_filled, window_length=win, polyorder=SMOOTH_POLYORDER)


def find_min_after_small_peak(y_smooth, max_peak_y=MAX_PEAK_Y):
    """Inverted-view algorithm (see module docstring).

    In raw Y: find the first local-MIN whose value is <= max_peak_y, then the
    global MAX of Y over all frames after that local-min.

    Returns (peak_idx, min_idx) integer indices into y_smooth, or
    (None, None) if no qualifying point exists.
    """
    n = len(y_smooth)
    if n < 5:
        return None, None

    peak_distance = max(1, int(round(FPS * PEAK_DISTANCE_S)))
    prominence = max(0.5, float(np.std(y_smooth) * PEAK_PROMINENCE_SCALE))
    # local minima of raw Y == "peaks" in the inverted display
    minima, _ = find_peaks(-y_smooth, distance=peak_distance, prominence=prominence)
    if len(minima) == 0:
        return None, None

    qualifying = minima[y_smooth[minima] <= max_peak_y]
    if len(qualifying) == 0:
        return None, None
    peak_idx = int(qualifying[0])

    if peak_idx >= n - 1:
        return peak_idx, None
    # Global MAX of raw Y over the post-peak segment
    rel_max = int(np.argmax(y_smooth[peak_idx + 1:]))
    min_idx = peak_idx + 1 + rel_max
    return peak_idx, min_idx


def process_rep(csv_path, plot_dir):
    frames, y_raw = load_y(csv_path)
    y_smooth = smooth_y(y_raw)
    peak_idx, min_idx = find_min_after_small_peak(y_smooth)

    base = os.path.basename(csv_path).replace("_neck_base.csv", "")
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frames, y_raw, color="lightgray", linewidth=1, label="Y (raw, NaN gaps)")
    ax.plot(frames, y_smooth, color="tab:orange", linewidth=1.2, label="Y (smoothed)")
    ax.axhline(MAX_PEAK_Y, color="gray", linestyle=":", alpha=0.5,
               label=f"max_peak_y = {MAX_PEAK_Y:.0f}")
    if peak_idx is not None:
        ax.axvline(frames[peak_idx], color="tab:blue", linestyle="--",
                   label=f"peak <= {MAX_PEAK_Y:.0f} @ {frames[peak_idx]}")
        ax.scatter([frames[peak_idx]], [y_smooth[peak_idx]],
                   color="tab:blue", zorder=5)
    if min_idx is not None:
        ax.axvline(frames[min_idx], color="tab:red", linestyle="--",
                   label=f"global min after peak @ {frames[min_idx]}")
        ax.scatter([frames[min_idx]], [y_smooth[min_idx]],
                   color="tab:red", zorder=5)
    ax.invert_yaxis()
    ax.set_title(f"{base} — Y position (axis inverted: up = smaller Y)")
    ax.set_xlabel("Frame")
    ax.set_ylabel("Y pixel coord")
    ax.legend(loc="best", fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out_png = os.path.join(plot_dir, f"{base}_min_after_small_peak.png")
    fig.savefig(out_png, dpi=100)
    plt.close(fig)

    return {
        "rep": base,
        "total_frames": len(frames),
        "peak_frame": int(frames[peak_idx]) if peak_idx is not None else "",
        "peak_y": f"{y_smooth[peak_idx]:.2f}" if peak_idx is not None else "",
        "min_frame": int(frames[min_idx]) if min_idx is not None else "",
        "min_y": f"{y_smooth[min_idx]:.2f}" if min_idx is not None else "",
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for sub in sorted(os.listdir(CSV_ROOT)):
        if not sub.endswith("_Teeter"):
            continue
        src = os.path.join(CSV_ROOT, sub)
        if not os.path.isdir(src):
            continue
        plot_dir = os.path.join(OUT_DIR, sub)
        os.makedirs(plot_dir, exist_ok=True)
        for csv_path in sorted(glob.glob(os.path.join(src, "*_neck_base.csv"))):
            row = process_rep(csv_path, plot_dir)
            rows.append(row)
            print(f"{row['rep']:35s} peak={row['peak_frame']!s:>6}  min={row['min_frame']!s:>6}")

    with open(SUMMARY_CSV, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["rep", "total_frames", "peak_frame", "peak_y",
                        "min_frame", "min_y"],
        )
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"\nWrote {len(rows)} reps. Summary -> {SUMMARY_CSV}")


if __name__ == "__main__":
    main()
