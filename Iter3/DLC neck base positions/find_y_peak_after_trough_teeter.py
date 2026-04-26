"""
Find the first peak in the neck-base Y position after a trough, for each
teeter rep. Mirrors the large-dog pressure-dip logic in
Iter3/teeter/teeter_aligner.py:

  pressure dip (valley) -> rise -> first peak

Translated to image-space Y (where smaller Y = higher in frame, larger Y =
lower in frame):

  Y trough (keypoint high in frame) -> Y rise -> first Y peak after trough

Output:
  - A summary CSV with one row per rep:
      rep, total_frames, trough_frame, trough_y, peak_frame, peak_y
  - PNG plots overlaying the detected trough and peak on the Y curve.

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
OUT_DIR = os.path.join(HERE, "teeter_y_peaks")
SUMMARY_CSV = os.path.join(OUT_DIR, "teeter_y_peak_summary.csv")

FPS = 240.0

# Mirror of teeter_aligner large-dog parameters, scaled to 240 fps frames.
LOW_QUANTILE = 0.25
MIN_LOW_S = 0.25
PEAK_DISTANCE_S = 0.12
PEAK_PROMINENCE_SCALE = 0.12

SMOOTH_WINDOW = 21          # frames; ~88 ms at 240 fps
SMOOTH_POLYORDER = 3


def _contiguous_regions(mask):
    indices = np.flatnonzero(mask)
    if len(indices) == 0:
        return []
    splits = np.where(np.diff(indices) > 1)[0] + 1
    groups = np.split(indices, splits)
    return [(int(g[0]), int(g[-1])) for g in groups]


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


def find_trough_then_peak(y_smooth):
    """Find the first peak in Y after a prolonged low-Y trough.

    Returns (trough_frame, peak_frame) as integer indices, or (None, None)
    if no acceptable pattern is found.
    """
    n = len(y_smooth)
    if n < 10:
        return None, None

    peak_distance = max(1, int(round(FPS * PEAK_DISTANCE_S)))
    prominence = max(0.5, float(np.std(y_smooth) * PEAK_PROMINENCE_SCALE))

    peaks, _ = find_peaks(y_smooth, distance=peak_distance, prominence=prominence)
    if len(peaks) == 0:
        return None, None

    # Retry low-quantile / min-low-duration like the teeter aligner does.
    retry_params = [
        (LOW_QUANTILE, MIN_LOW_S),
        (0.30, 0.20),
        (0.35, 0.18),
        (0.40, 0.15),
    ]

    for low_q, min_low_s in retry_params:
        low_threshold = float(np.quantile(y_smooth, low_q))
        min_len = max(3, int(round(FPS * min_low_s)))
        regions = [
            r for r in _contiguous_regions(y_smooth <= low_threshold)
            if (r[1] - r[0] + 1) >= min_len
        ]
        if not regions:
            continue

        best = None
        for low_start, low_end in regions:
            valley_idx = int(np.argmin(y_smooth[low_start:low_end + 1]) + low_start)
            right_peaks = peaks[peaks > valley_idx]
            if len(right_peaks) == 0:
                continue
            right_peak_idx = int(right_peaks[0])
            rise = float(y_smooth[right_peak_idx] - y_smooth[valley_idx])
            if rise <= 0:
                continue
            width = right_peak_idx - valley_idx
            score = (-rise, width)
            if best is None or score < best[0]:
                best = (score, valley_idx, right_peak_idx)

        if best is not None:
            _, valley_idx, right_peak_idx = best
            return valley_idx, right_peak_idx

    return None, None


def process_rep(csv_path, plot_dir):
    frames, y_raw = load_y(csv_path)
    y_smooth = smooth_y(y_raw)
    trough_idx, peak_idx = find_trough_then_peak(y_smooth)

    base = os.path.basename(csv_path).replace("_neck_base.csv", "")
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frames, y_raw, color="lightgray", linewidth=1, label="Y (raw, NaN gaps)")
    ax.plot(frames, y_smooth, color="tab:orange", linewidth=1.2, label="Y (smoothed)")
    if trough_idx is not None:
        ax.axvline(frames[trough_idx], color="tab:blue", linestyle="--",
                   label=f"trough @ frame {frames[trough_idx]}")
        ax.scatter([frames[trough_idx]], [y_smooth[trough_idx]], color="tab:blue", zorder=5)
    if peak_idx is not None:
        ax.axvline(frames[peak_idx], color="tab:red", linestyle="--",
                   label=f"first peak @ frame {frames[peak_idx]}")
        ax.scatter([frames[peak_idx]], [y_smooth[peak_idx]], color="tab:red", zorder=5)
    ax.invert_yaxis()  # so up-in-frame plots up
    ax.set_title(f"{base} — Y position (axis inverted: up = smaller Y)")
    ax.set_xlabel("Frame")
    ax.set_ylabel("Y pixel coord")
    ax.legend(loc="best", fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out_png = os.path.join(plot_dir, f"{base}_y_peak.png")
    fig.savefig(out_png, dpi=100)
    plt.close(fig)

    return {
        "rep": base,
        "total_frames": len(frames),
        "trough_frame": int(frames[trough_idx]) if trough_idx is not None else "",
        "trough_y": f"{y_smooth[trough_idx]:.2f}" if trough_idx is not None else "",
        "peak_frame": int(frames[peak_idx]) if peak_idx is not None else "",
        "peak_y": f"{y_smooth[peak_idx]:.2f}" if peak_idx is not None else "",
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
            print(f"{row['rep']:35s} trough={row['trough_frame']!s:>6}  peak={row['peak_frame']!s:>6}")

    with open(SUMMARY_CSV, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["rep", "total_frames", "trough_frame", "trough_y",
                        "peak_frame", "peak_y"],
        )
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"\nWrote {len(rows)} reps. Summary -> {SUMMARY_CSV}")


if __name__ == "__main__":
    main()
