"""
Render one image per rep for a dog-obstacle combination, pairing video anchor
snapshots with their corresponding IMU anchor lines.

For reps with multiple anchors (for example Jump), the output image stacks one
video-frame panel above one IMU panel for each anchor.

Usage:
    python plot_dog_obstacle_anchor_pairs.py Arya jump
    python plot_dog_obstacle_anchor_pairs.py Arya aframe --output-dir /tmp/pairs
"""

import argparse
import os
from pathlib import Path
import glob
import sys

_MPL_CACHE = Path("/tmp/matplotlib-codex-cache")
_MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL_CACHE))
os.environ.setdefault("XDG_CACHE_HOME", str(_MPL_CACHE))

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for extra_path in (
    str(ROOT),
    str(ROOT / "Tools"),
    str(ROOT / "MMData Tools"),
):
    if extra_path not in sys.path:
        sys.path.insert(0, extra_path)

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from mmdata_utils import find_video_csv_pair

from plot_dog_obstacle_imu import (
    ANCHOR_COLORS,
    OBSTACLE_CONFIG,
    SIGNAL_COLORS,
    abs_time_to_plot_time,
    load_rep_df,
    numeric_or_none,
    rep_sort_key,
    time_from_index,
)

GT_DIR = ROOT / "Ground Truth Manual Alignments"

JUMP_WEIGHTS = {
    "Launch": 1.0,
    "Midair": 0.0,
    "First contact": 0.7,
    "Gathered": 1.0,
}


def load_ground_truth_offsets():
    gt = {}
    for csv_path in glob.glob(str(GT_DIR / "*.csv")):
        df = pd.read_csv(csv_path)
        if "Directory" not in df.columns or "Offset_ms" not in df.columns:
            continue
        for _, row in df.iterrows():
            directory = row.get("Directory")
            offset_ms = numeric_or_none(row.get("Offset_ms"))
            if directory and offset_ms is not None and str(directory) not in gt:
                gt[str(directory)] = float(offset_ms)
    return gt


GROUND_TRUTH_OFFSETS = load_ground_truth_offsets()


def read_video_frame(rep_dir, frame_num):
    video_path, _ = find_video_csv_pair(str(rep_dir), prefer_trimmed=True)
    if not video_path:
        raise FileNotFoundError(f"Could not find video in {rep_dir}")

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(frame_num))
    ret, frame = cap.read()
    cap.release()
    if not ret:
        raise ValueError(f"Could not read frame {frame_num} from {video_path}")
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), float(fps)


def build_aframe_pairs(row, df, using_trimmed, trim_offset_s):
    frame = numeric_or_none(row.get("Apex Frame"))
    if frame is None or frame <= 0:
        return []

    pairs = []
    for label, col in (
        ("Pressure/valley dip", "Dip_Time_s"),
        ("IMU dip", "IMU_Dip_Time_s"),
    ):
        t = abs_time_to_plot_time(row.get(col), using_trimmed, trim_offset_s)
        if t is not None:
            pairs.append({"label": label, "video_frame": int(frame), "imu_time_s": t, "weight": None})
    return pairs


def build_jump_pairs(row, df, using_trimmed, trim_offset_s):
    pairs = []
    for label, frame_col, imu_col in (
        ("Launch", "Launch_Frame", "Launch_IMU"),
        ("Midair", "Midair_Frame", "Midair_IMU"),
        ("First contact", "First_Contact_Frame", "First_Contact_IMU"),
        ("Gathered", "Gathered_Frame", "Gathered_IMU"),
    ):
        frame = numeric_or_none(row.get(frame_col))
        imu_time_s = time_from_index(df, row.get(imu_col))
        if frame is not None and imu_time_s is not None:
            pairs.append(
                {
                    "label": label,
                    "video_frame": int(round(frame)),
                    "imu_time_s": imu_time_s,
                    "weight": JUMP_WEIGHTS.get(label),
                }
            )
    return pairs


def build_teeter_pairs(row, df, using_trimmed, trim_offset_s):
    pairs = []
    for label, frame_col, imu_col in (
        ("About to jump off", "Video_About_Frame", "IMU_About_Index"),
        ("Stepped off", "Video_Stepped_Frame", "IMU_Stepped_Index"),
        ("Hind legs leave", "Video_HindLeave_Frame", "IMU_HindLeave_Index"),
        ("Lowest point after tilt", "Video_LowestPoint_Frame", "IMU_LowestPoint_Index"),
    ):
        frame = numeric_or_none(row.get(frame_col))
        imu_time_s = time_from_index(df, row.get(imu_col))
        if frame is not None and imu_time_s is not None:
            pairs.append(
                {
                    "label": label,
                    "video_frame": int(round(frame)),
                    "imu_time_s": imu_time_s,
                    "weight": None,
                }
            )
    return pairs


def build_flat_pairs(row, df, using_trimmed, trim_offset_s):
    frame = numeric_or_none(row.get("Motion_Onset_Frame"))
    if frame is None or frame <= 0:
        return []
    imu_time_s = 0.0 if using_trimmed else numeric_or_none(row.get("Trim_Offset_s"))
    if imu_time_s is None:
        return []
    return [
        {
            "label": "Motion onset / trim start",
            "video_frame": int(round(frame)),
            "imu_time_s": float(imu_time_s),
            "weight": None,
        }
    ]


def build_tunnel_pairs(row, df, using_trimmed, trim_offset_s):
    frame = numeric_or_none(row.get("Motion_Onset_Frame"))
    if frame is None or frame <= 0:
        return []
    trim_time = numeric_or_none(row.get("IMU_Trim_Start_Time"))
    if trim_time is None:
        imu_time_s = 0.0 if using_trimmed else None
    else:
        imu_time_s = trim_time - trim_offset_s if using_trimmed else trim_time
    if imu_time_s is None:
        return []
    return [
        {
            "label": "Motion onset / trim start",
            "video_frame": int(round(frame)),
            "imu_time_s": float(imu_time_s),
            "weight": None,
        }
    ]


PAIR_BUILDERS = {
    "aframe": build_aframe_pairs,
    "jump": build_jump_pairs,
    "teeter": build_teeter_pairs,
    "flat": build_flat_pairs,
    "tunnel": build_tunnel_pairs,
}


def format_anchor_label(label, weight):
    if weight is None:
        return f"Anchor: {label}"
    return f"Anchor: {label} (weight {weight:.1f})"


def plot_anchor_panel(ax, df, anchor_time_s, label, color, gt_time_s=None):
    t = df["Relative_Time_s"].values
    ax.set_facecolor("#1e1e1e")
    ax.plot(t, df["Amag_raw"].values, color=SIGNAL_COLORS["amag_raw"], lw=0.8, alpha=0.3)
    ax.plot(t, df["Amag_F"].values, color=SIGNAL_COLORS["amag_f"], lw=1.5, label="Accel (5Hz)")

    if "Pressure_scaled" in df.columns:
        ax.plot(t, df["Pressure_scaled"].values, color=SIGNAL_COLORS["pressure"], lw=1.2, alpha=0.7, label="Pressure")

    ax.plot(t, df["Gmag_raw"].values, color=SIGNAL_COLORS["gmag_raw"], lw=0.8, alpha=0.3)
    ax.plot(t, df["Gmag_F"].values, color=SIGNAL_COLORS["gmag_f"], lw=1.5, label="Gyro (5Hz)")
    ax.axvline(x=anchor_time_s, color=color, lw=2.0, ls="--", label=label)
    if gt_time_s is not None:
        ax.axvline(x=gt_time_s, color="#ffffff", lw=1.8, ls=":", label="GT offset applied")

    ax.tick_params(colors="#e0e0e0")
    ax.xaxis.label.set_color("#e0e0e0")
    ax.yaxis.label.set_color("#e0e0e0")
    for spine in ax.spines.values():
        spine.set_color("#555555")
    ax.grid(True, ls="--", alpha=0.2, color="#555555")
    ax.legend(fontsize=7, loc="upper left", framealpha=0.2, facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white")


def render_rep(rep_name, obstacle, row, output_dir):
    rep_dir = ROOT / "720sync" / rep_name
    df, _, using_trimmed, trim_offset_s = load_rep_df(rep_dir, prefer_trimmed=True)
    pair_builder = PAIR_BUILDERS[obstacle]
    pairs = pair_builder(row, df, using_trimmed, trim_offset_s)
    if not pairs:
        return None

    video_frames = {}
    fps = None
    for pair in pairs:
        frame_num = pair["video_frame"]
        if frame_num not in video_frames:
            frame_rgb, frame_fps = read_video_frame(rep_dir, frame_num)
            video_frames[frame_num] = frame_rgb
            if fps is None:
                fps = frame_fps

    gt_offset_ms = GROUND_TRUTH_OFFSETS.get(rep_name)

    fig, axes = plt.subplots(
        len(pairs) * 2,
        1,
        figsize=(12, max(4.2 * len(pairs), 5.0)),
        dpi=120,
        squeeze=False,
        gridspec_kw={"height_ratios": [1.35, 1.0] * len(pairs)},
    )
    fig.patch.set_facecolor("#2b2b2b")
    axes = axes[:, 0]

    for idx, pair in enumerate(pairs):
        frame_ax = axes[2 * idx]
        imu_ax = axes[2 * idx + 1]
        color = ANCHOR_COLORS[idx % len(ANCHOR_COLORS)]

        frame_ax.imshow(video_frames[pair["video_frame"]])
        frame_ax.set_facecolor("#2b2b2b")
        frame_ax.set_title(
            f"{pair['label']} — frame {pair['video_frame']}",
            color="white",
            fontsize=10,
            loc="left",
        )
        frame_ax.axis("off")

        gt_time_s = None
        if gt_offset_ms is not None and fps and fps > 0:
            gt_abs_time_s = (pair["video_frame"] / fps) + (gt_offset_ms / 1000.0)
            gt_time_s = gt_abs_time_s - trim_offset_s if using_trimmed else gt_abs_time_s

        plot_anchor_panel(imu_ax, df, pair["imu_time_s"], pair["label"], color, gt_time_s=gt_time_s)
        imu_ax.set_xlabel(format_anchor_label(pair["label"], pair["weight"]), color="white")

    fig.suptitle(rep_name, color="white", fontsize=14, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.985], pad=0.6)

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{rep_name}_anchor_pairs.png"
    fig.savefig(output_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return output_path


def render_dog_obstacle(dog, obstacle, output_dir=None):
    obstacle = obstacle.lower()
    if obstacle not in OBSTACLE_CONFIG:
        raise ValueError(f"Unsupported obstacle '{obstacle}'. Choose from: {', '.join(sorted(OBSTACLE_CONFIG))}")

    cfg = OBSTACLE_CONFIG[obstacle]
    csv_path = cfg["csv"]
    df = pd.read_csv(csv_path)
    obstacle_token = obstacle.capitalize() if obstacle != "aframe" else "Aframe"
    rep_rows = df.loc[df["Folder"].astype(str).str.startswith(f"{dog}_{obstacle_token}_")].copy()
    if rep_rows.empty:
        raise ValueError(f"No reps found for {dog}_{obstacle_token} in {csv_path}")
    rep_rows = rep_rows.sort_values("Folder", key=lambda s: s.map(rep_sort_key))

    if output_dir is None:
        output_dir = HERE / obstacle / f"{dog}_{obstacle_token}_anchor_pairs"
    output_dir = Path(output_dir)

    outputs = []
    for _, row in rep_rows.iterrows():
        rep_name = str(row["Folder"])
        out = render_rep(rep_name, obstacle, row, output_dir)
        if out is not None:
            outputs.append(out)
    return outputs


def main():
    parser = argparse.ArgumentParser(description="Render per-rep video/IMU anchor pair images for a dog-obstacle combination.")
    parser.add_argument("dog", help="Dog name, e.g. Arya")
    parser.add_argument("obstacle", help="Obstacle type: aframe, jump, teeter, flat, tunnel")
    parser.add_argument("--output-dir", help="Optional output directory")
    args = parser.parse_args()

    outputs = render_dog_obstacle(args.dog, args.obstacle, output_dir=args.output_dir)
    for out in outputs:
        print(out)


if __name__ == "__main__":
    main()
