"""Generate a storyboard PNG: a row of video frame thumbnails on top, the IMU
plot beneath with one color-coded vertical line per frame.

Example:
    python storyboard.py --dir "path/to/rep" --frames 100,200,300 --offset 50 \
        --output storyboard.png [--trimmed]

IMPORTANT — for final alignment verification:
    Pass the **full-IMU offset** (offset_full_ms, not the trimmed-relative
    offset returned by the aligner scripts) and do NOT use `--trimmed`.
    The IMU times recorded in results CSVs are with respect to the full
    (cleaned) IMU stream. If you pass a trimmed-relative offset and/or
    `--trimmed`, the vertical lines will land outside the plotted IMU
    region and the storyboard will be misleading.
"""
import argparse
import os
import sys

import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from mmdata_helpers import apply_lowpass, load_data
from mmdata_utils import find_video_csv_pair

# 10 distinguishable colors, fixed order
COLORS = [
    '#ff5252', '#ffeb3b', '#69f0ae', '#40c4ff', '#e040fb',
    '#ffab40', '#18ffff', '#b388ff', '#f06292', '#aeea00',
]
THUMBS_PER_ROW = 6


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
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)
    x, y = 10, 10 + th
    cv2.rectangle(img, (x - 5, y - th - 5), (x + tw + 5, y + baseline + 5), (0, 0, 0), -1)
    cv2.putText(img, text, (x, y), font, scale, (255, 255, 255), thickness, cv2.LINE_AA)
    return img


def render_storyboard(data_dir, frame_nums, offset_ms, output_path, prefer_trimmed=False):
    video_path, csv_path = find_video_csv_pair(data_dir, prefer_trimmed=prefer_trimmed)
    if not video_path or not csv_path:
        print(f"Error: could not find video/CSV pair in {data_dir}")
        return

    rep_name = os.path.basename(os.path.normpath(data_dir))

    # Sort frames in ascending order so thumbnails read left-to-right in time
    frame_nums = sorted(frame_nums)

    df, err = load_data(csv_path)
    if err:
        print(f"Error loading CSV: {err}")
        return

    # IMU prep — same as MMData plot (5Hz lowpass on accel magnitude z-scored)
    mag = np.sqrt(df['Ax']**2 + df['Ay']**2 + df['Az']**2)
    mag = (mag - np.mean(mag)) / np.std(mag)
    diffs = np.diff(df['Relative_Time_s'])
    fs = 1.0 / np.mean(diffs) if len(diffs) > 0 else 100.0
    amag_f = apply_lowpass(mag, 5.0, fs)

    pressure_s = None
    if 'Pressure' in df.columns:
        p = apply_lowpass(df['Pressure'].values, 2.0, fs)
        if p.max() > p.min():
            pressure_s = (p - p.min()) / (p.max() - p.min()) * mag.max()
        else:
            pressure_s = p

    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: cannot open video {video_path}")
        return
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    # Grab thumbnails + compute IMU times
    thumbs = []
    imu_times_s = []
    for fn in frame_nums:
        img = grab_frame(cap, fn)
        if img is None:
            print(f"Warning: could not read frame {fn}")
            thumbs.append(None)
        else:
            thumbs.append(overlay_frame_number(img, fn))
        seek_ms = (fn / fps) * 1000.0
        imu_times_s.append((seek_ms + offset_ms) / 1000.0)
    cap.release()

    # Layout — figure sized so each thumbnail slot is ~1/10 of figure width.
    # IMU plot is fixed at 20% of figure height; thumbnails take the other 80%.
    n = len(frame_nums)
    n_rows_thumb = (n + THUMBS_PER_ROW - 1) // THUMBS_PER_ROW
    fig_w = 20.0  # inches; with 6 thumbs/row -> ~3.33 in/thumb
    thumb_h_per_row = 4.0  # inches per thumbnail row
    thumb_total = n_rows_thumb * thumb_h_per_row
    fig_h = thumb_total / 0.8  # IMU plot takes the remaining 20%
    plot_h = fig_h - thumb_total
    plt.style.use('dark_background')
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=120, facecolor='#2b2b2b')

    gs = gridspec.GridSpec(
        n_rows_thumb + 1, THUMBS_PER_ROW,
        height_ratios=[thumb_h_per_row] * n_rows_thumb + [plot_h],
        hspace=0.15, wspace=0.08,
        left=0.04, right=0.98, top=0.93, bottom=0.08,
    )

    fig.suptitle(rep_name, color='white', fontsize=14, fontweight='bold')

    # Thumbnails
    for i, img in enumerate(thumbs):
        r, c = divmod(i, THUMBS_PER_ROW)
        ax = fig.add_subplot(gs[r, c])
        ax.set_facecolor('#1e1e1e')
        if img is not None:
            ax.imshow(img)
        ax.set_xticks([])
        ax.set_yticks([])
        # Color-coded border matching its IMU line
        color = COLORS[i % len(COLORS)]
        for spine in ax.spines.values():
            spine.set_color(color)
            spine.set_linewidth(2.5)

    # IMU plot spans full bottom row
    ax_imu = fig.add_subplot(gs[n_rows_thumb, :])
    ax_imu.set_facecolor('#1e1e1e')
    t = df['Relative_Time_s']
    ax_imu.plot(t, amag_f, color='#00bcd4', lw=1.5, label='Accel (5Hz)')
    if pressure_s is not None:
        ax_imu.plot(t, pressure_s, color='#ffb74d', lw=1.2, alpha=0.7, label='Pressure')

    # Vertical lines for each frame
    for i, (fn, t_s) in enumerate(zip(frame_nums, imu_times_s)):
        color = COLORS[i % len(COLORS)]
        ax_imu.axvline(x=t_s, color=color, lw=1.8, alpha=0.9, label=f'f{fn}')

    ax_imu.set_xlabel('Time (s)', color='#e0e0e0')
    ax_imu.tick_params(colors='#e0e0e0')
    for spine in ax_imu.spines.values():
        spine.set_color('#555555')
    ax_imu.grid(True, ls='--', alpha=0.2, color='#555555')
    ax_imu.legend(fontsize=7, loc='upper left', framealpha=0.2,
                  facecolor='#2b2b2b', edgecolor='#555555', labelcolor='white', ncol=2)

    fig.savefig(output_path, facecolor=fig.get_facecolor(), dpi=120)
    plt.close(fig)
    print(f"Saved storyboard to {output_path}")


def parse_frames(s):
    return [int(x.strip()) for x in s.split(',') if x.strip()]


def main():
    p = argparse.ArgumentParser(description="Render a video/IMU storyboard.")
    p.add_argument('--dir', required=True, help="Rep directory containing video and CSV")
    p.add_argument('--frames', required=True, type=parse_frames,
                   help="Comma-separated frame numbers, e.g. 100,200,300")
    p.add_argument('--offset', required=True, type=int, help="Offset in ms (video->IMU)")
    p.add_argument('--output', required=True, help="Output PNG path")
    p.add_argument('--trimmed', action='store_true', help="Prefer trimmed CSV")
    args = p.parse_args()

    render_storyboard(args.dir, args.frames, args.offset, args.output,
                      prefer_trimmed=args.trimmed)


if __name__ == '__main__':
    main()
