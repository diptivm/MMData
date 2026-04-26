"""Teeter-specific storyboard: video frame thumbnail on top, IMU plot in the
middle (with the IMU-LOWEST-POINT line), and the neck-base Y-position curve
on the bottom (with the detected trough and first-peak markers, same as the
plots in DLC neck base positions/teeter_y_peaks/).

Reads Iter3/teeter/Results/Teeter Alignment Results.csv directly so callers
just need to pass the rep id (or omit it to render every populated row).

Usage:
    python teeter/teeter_storyboard.py [rep_id]
"""

import csv
import os
import sys

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
from scipy.signal import savgol_filter

_HERE = os.path.dirname(os.path.abspath(__file__))
_ITER3 = os.path.dirname(_HERE)
_REPO = os.path.dirname(_ITER3)
sys.path.insert(0, _REPO)
sys.path.insert(0, _ITER3)

from MMData import apply_lowpass, load_data
from mmdata_utils import find_video_csv_pair


RESULTS_CSV = os.path.join(_HERE, "Results", "Teeter Alignment Results.csv")
SB_DIR = os.path.join(_HERE, "Results", "Storyboard")
NECK_CSV_ROOT = os.path.join(_ITER3, "DLC neck base positions", "neck_base_csvs")
PEAK_SUMMARY = os.path.join(
    _ITER3, "DLC neck base positions", "teeter_y_peaks", "teeter_y_peak_summary.csv"
)
BASE = os.path.join(_ITER3, "720sync")

SMOOTH_WINDOW = 21
SMOOTH_POLYORDER = 3
FPS = 240.0


def grab_frame(cap, frame_num):
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
    ret, frame = cap.read()
    if not ret:
        return None
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


def overlay_frame_number(img, frame_num):
    img = np.ascontiguousarray(img)
    text = f"Frame: {frame_num}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = max(0.6, img.shape[1] / 600.0)
    thickness = max(1, int(scale * 2))
    (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
    x, y = 10, 10 + th
    cv2.rectangle(img, (x - 5, y - th - 5), (x + tw + 5, y + 5), (0, 0, 0), -1)
    cv2.putText(img, text, (x, y), font, scale, (255, 255, 255), thickness, cv2.LINE_AA)
    return img


def load_neck_y(rep_id):
    """rep_id like 'Arya_Teeter_2'. Neck CSV stored as rep{N}_{Dog}_Teeter."""
    parts = rep_id.split("_")
    dog = parts[0]
    rep_num = parts[2]
    sub = f"{dog}_Teeter"
    name = f"rep{rep_num}_{dog}_Teeter_neck_base.csv"
    path = os.path.join(NECK_CSV_ROOT, sub, name)
    if not os.path.exists(path):
        return None, None
    frames, ys = [], []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            frames.append(int(row["frame"]))
            x = float(row["x"]); y = float(row["y"])
            ys.append(np.nan if (x == 0.0 and y == 0.0) else y)
    return np.asarray(frames), np.asarray(ys, dtype=float)


def smooth_y(y):
    valid = ~np.isnan(y)
    if not valid.any():
        return y
    idx = np.arange(len(y))
    y_filled = np.interp(idx, idx[valid], y[valid])
    win = min(SMOOTH_WINDOW, len(y_filled) // 2 * 2 + 1)
    if win < 5 or len(y_filled) < win:
        return y_filled
    return savgol_filter(y_filled, window_length=win, polyorder=SMOOTH_POLYORDER)


def load_peak_summary():
    """Map rep_id -> (trough_frame, peak_frame) in DLC-relative coordinates."""
    out = {}
    if not os.path.exists(PEAK_SUMMARY):
        return out
    with open(PEAK_SUMMARY) as f:
        r = csv.DictReader(f)
        for row in r:
            # row['rep'] = 'rep1_Arya_Teeter' -> 'Arya_Teeter_1'
            parts = row["rep"].split("_")
            rep_num = parts[0].replace("rep", "")
            key = "_".join(parts[1:]) + f"_{rep_num}"
            out[key] = (
                int(row["trough_frame"]) if row["trough_frame"] else None,
                int(row["peak_frame"]) if row["peak_frame"] else None,
            )
    return out


def render_one(rep_id, video_frame, offset_ms, output_path, peak_map):
    data_dir = os.path.join(BASE, rep_id)
    video_path, csv_path = find_video_csv_pair(data_dir, prefer_trimmed=False)
    if not video_path or not csv_path:
        print(f"{rep_id}: missing video/CSV pair")
        return False

    df, err = load_data(csv_path)
    if err:
        print(f"{rep_id}: {err}")
        return False

    # IMU prep (same as storyboard.py)
    mag = np.sqrt(df["Ax"] ** 2 + df["Ay"] ** 2 + df["Az"] ** 2)
    mag = (mag - np.mean(mag)) / np.std(mag)
    diffs = np.diff(df["Relative_Time_s"])
    fs = 1.0 / np.mean(diffs) if len(diffs) > 0 else 100.0
    amag_f = apply_lowpass(mag, 5.0, fs)
    pressure_s = None
    if "Pressure" in df.columns:
        p = apply_lowpass(df["Pressure"].values, 2.0, fs)
        if p.max() > p.min():
            pressure_s = (p - p.min()) / (p.max() - p.min()) * mag.max()

    # Video thumbnail at original peak frame
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"{rep_id}: cannot open video")
        return False
    fps_v = cap.get(cv2.CAP_PROP_FPS) or FPS
    img = grab_frame(cap, video_frame)
    cap.release()
    if img is not None:
        img = overlay_frame_number(img, video_frame)
    imu_t_s = ((video_frame / fps_v) * 1000.0 + offset_ms) / 1000.0

    # Neck Y data
    y_frames, y_raw = load_neck_y(rep_id)
    y_smooth = smooth_y(y_raw) if y_frames is not None else None
    trough_idx, peak_idx = peak_map.get(rep_id, (None, None))

    # Layout: 3 rows. thumbnail (4"), IMU plot (3"), Y plot (3")
    plt.style.use("dark_background")
    fig = plt.figure(figsize=(18, 11), dpi=120, facecolor="#2b2b2b")
    gs = gridspec.GridSpec(
        3, 1,
        height_ratios=[4.5, 3, 3],
        hspace=0.25, left=0.05, right=0.98, top=0.94, bottom=0.06,
    )
    fig.suptitle(rep_id, color="white", fontsize=14, fontweight="bold")

    # Thumbnail
    ax_img = fig.add_subplot(gs[0])
    ax_img.set_facecolor("#1e1e1e")
    if img is not None:
        ax_img.imshow(img)
    ax_img.set_xticks([]); ax_img.set_yticks([])
    for sp in ax_img.spines.values():
        sp.set_color("#ff5252"); sp.set_linewidth(2.5)

    # IMU plot
    ax_imu = fig.add_subplot(gs[1])
    ax_imu.set_facecolor("#1e1e1e")
    t = df["Relative_Time_s"]
    ax_imu.plot(t, amag_f, color="#00bcd4", lw=1.4, label="Accel (5Hz)")
    if pressure_s is not None:
        ax_imu.plot(t, pressure_s, color="#ffb74d", lw=1.2, alpha=0.7, label="Pressure")
    ax_imu.axvline(imu_t_s, color="#ff5252", lw=1.8, alpha=0.9,
                   label=f"IMU-LOWEST @ {imu_t_s*1000:.0f} ms")
    ax_imu.set_xlabel("IMU time (s)", color="#e0e0e0")
    ax_imu.tick_params(colors="#e0e0e0")
    for sp in ax_imu.spines.values():
        sp.set_color("#555555")
    ax_imu.grid(True, ls="--", alpha=0.2, color="#555555")
    ax_imu.legend(fontsize=7, loc="upper left", framealpha=0.2,
                  facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white")

    # Y position plot
    ax_y = fig.add_subplot(gs[2])
    ax_y.set_facecolor("#1e1e1e")
    if y_frames is not None and len(y_frames) > 0:
        ax_y.plot(y_frames, y_raw, color="#888888", lw=1, label="Y (raw)")
        ax_y.plot(y_frames, y_smooth, color="#ffb74d", lw=1.2, label="Y (smoothed)")
        if trough_idx is not None:
            ax_y.axvline(y_frames[trough_idx], color="#40c4ff", ls="--",
                         label=f"trough @ {y_frames[trough_idx]}")
            ax_y.scatter([y_frames[trough_idx]], [y_smooth[trough_idx]],
                         color="#40c4ff", zorder=5)
        if peak_idx is not None:
            ax_y.axvline(y_frames[peak_idx], color="#ff5252", ls="--",
                         label=f"first peak @ {y_frames[peak_idx]}")
            ax_y.scatter([y_frames[peak_idx]], [y_smooth[peak_idx]],
                         color="#ff5252", zorder=5)
        ax_y.invert_yaxis()
        ax_y.set_xlabel("DLC frame (within trimmed video)", color="#e0e0e0")
        ax_y.set_ylabel("Y px (inverted)", color="#e0e0e0")
    else:
        ax_y.text(0.5, 0.5, "No neck-base CSV", color="#e0e0e0",
                  ha="center", va="center", transform=ax_y.transAxes)
    ax_y.tick_params(colors="#e0e0e0")
    for sp in ax_y.spines.values():
        sp.set_color("#555555")
    ax_y.grid(True, ls="--", alpha=0.2, color="#555555")
    ax_y.legend(fontsize=7, loc="upper left", framealpha=0.2,
                facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white")

    fig.savefig(output_path, facecolor=fig.get_facecolor(), dpi=120)
    plt.close(fig)
    return True


def main():
    os.makedirs(SB_DIR, exist_ok=True)
    target = sys.argv[1] if len(sys.argv) > 1 else None
    peak_map = load_peak_summary()
    with open(RESULTS_CSV) as f:
        rows = list(csv.reader(f))
    header = rows[0]
    i_rep = header.index("dog_obstacle_rep_n")
    i_orig = header.index("original_peak_frame")
    i_off = header.index("Offset_ms")

    n_ok = 0
    for r in rows[1:]:
        if not r or not r[0].strip():
            continue
        rep = r[i_rep].strip()
        if target and rep != target:
            continue
        if not r[i_orig].strip() or not r[i_off].strip():
            print(f"skip {rep}: missing data")
            continue
        out_png = os.path.join(SB_DIR, f"{rep}_script.png")
        ok = render_one(rep, int(r[i_orig]), int(round(float(r[i_off]))),
                        out_png, peak_map)
        if ok:
            n_ok += 1
            print(f"  ok: {rep} -> {out_png}")
    print(f"\nWrote {n_ok} storyboards to {SB_DIR}")


if __name__ == "__main__":
    main()
