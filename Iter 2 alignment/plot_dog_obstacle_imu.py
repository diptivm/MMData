"""
Plot all reps' IMU traces for one dog-obstacle combination in one image.

The preprocessing and plot styling are matched to MMData.py:
- raw accel magnitude (light cyan)
- filtered accel magnitude (cyan)
- raw gyro magnitude (pink)
- filtered gyro magnitude (green)
- scaled filtered pressure (orange), if present

For each rep, obstacle-specific IMU anchors are loaded from that obstacle's CSV
and drawn as vertical lines with legend labels.

Usage:
    python plot_dog_obstacle_imu.py Arya aframe
    python plot_dog_obstacle_imu.py Arya jump --output /tmp/arya_jump.png
"""

import argparse
import math
import os
import sys
from pathlib import Path

_MPL_CACHE = Path("/tmp/matplotlib-codex-cache")
_MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL_CACHE))
os.environ.setdefault("XDG_CACHE_HOME", str(_MPL_CACHE))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for extra_path in (
    str(ROOT),
    str(ROOT / "Tools"),
    str(ROOT / "MMData Tools"),
):
    if extra_path not in sys.path:
        sys.path.insert(0, extra_path)

from mmdata_utils import find_video_csv_pair
from preprocessing import preprocess_imu


TRIM_TIMES_CSV = (
    HERE / "imu_trim_times.csv"
    if (HERE / "imu_trim_times.csv").exists()
    else ROOT / "Tools" / "imu_trim_times.csv"
)

SIGNAL_COLORS = {
    "amag_raw": "#80deea",
    "amag_f": "#00bcd4",
    "pressure": "#ffb74d",
    "gmag_raw": "#f069ab",
    "gmag_f": "#69f0ae",
}

ANCHOR_COLORS = [
    "#ff5252",
    "#448aff",
    "#ffd740",
    "#e040fb",
    "#ffab40",
    "#64ffda",
]

OBSTACLE_CONFIG = {
    "aframe": {
        "csv": HERE / "aframe" / "Aframe Apex Frames.csv",
        "extract": "aframe",
    },
    "jump": {
        "csv": HERE / "jump" / "jump anchor frames.csv",
        "extract": "jump",
    },
    "teeter": {
        "csv": HERE / "teeter" / "teeter_frames2.csv",
        "extract": "teeter",
    },
    "flat": {
        "csv": HERE / "flat" / "Flat Motion Onset Frames.csv",
        "extract": "flat",
    },
    "tunnel": {
        "csv": HERE / "tunnel" / "Tunnel Motion Onset Frames.csv",
        "extract": "tunnel",
    },
}


def lookup_trim_offset(rep_name):
    if not TRIM_TIMES_CSV.exists():
        return 0.0
    df = pd.read_csv(TRIM_TIMES_CSV)
    row = df.loc[df["Repetition"] == rep_name]
    if row.empty:
        return 0.0
    return float(row.iloc[0]["trim_start_time_s"])


def load_rep_df(rep_dir, prefer_trimmed=True):
    _, csv_path = find_video_csv_pair(str(rep_dir), prefer_trimmed=prefer_trimmed)
    if not csv_path:
        raise FileNotFoundError(f"Could not find CSV in {rep_dir}")

    using_trimmed = "_trimmed.csv" in csv_path
    try:
        df = preprocess_imu(csv_path)
    except ValueError:
        fallback_csv = None
        if using_trimmed:
            candidate = csv_path.replace("_trimmed.csv", "_cleaned.csv")
            if candidate != csv_path and os.path.exists(candidate):
                fallback_csv = candidate
        if fallback_csv is None:
            raise
        csv_path = fallback_csv
        using_trimmed = False
        df = preprocess_imu(csv_path)

    trim_offset_s = lookup_trim_offset(rep_dir.name) if using_trimmed else 0.0
    return df, csv_path, using_trimmed, trim_offset_s


def numeric_or_none(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    if pd.isna(value):
        return None
    try:
        return float(value)
    except Exception:
        return None


def time_from_index(df, index_value):
    idx = numeric_or_none(index_value)
    if idx is None:
        return None
    idx = int(round(idx))
    if idx < 0 or idx >= len(df):
        return None
    return float(df["Relative_Time_s"].iloc[idx])


def abs_time_to_plot_time(abs_time_s, using_trimmed, trim_offset_s):
    value = numeric_or_none(abs_time_s)
    if value is None:
        return None
    return float(value - trim_offset_s) if using_trimmed else float(value)


def extract_aframe_anchors(row, df, using_trimmed, trim_offset_s):
    anchors = []
    for label, col in (
        ("Pressure/valley dip", "Dip_Time_s"),
        ("IMU dip", "IMU_Dip_Time_s"),
    ):
        t = abs_time_to_plot_time(row.get(col), using_trimmed, trim_offset_s)
        if t is not None:
            anchors.append((label, t))
    return anchors


def extract_jump_anchors(row, df, using_trimmed, trim_offset_s):
    anchors = []
    for label, col in (
        ("Launch", "Launch_IMU"),
        ("Midair", "Midair_IMU"),
        ("First contact", "First_Contact_IMU"),
        ("Gathered", "Gathered_IMU"),
    ):
        t = time_from_index(df, row.get(col))
        if t is not None:
            anchors.append((label, t))
    return anchors


def extract_teeter_anchors(row, df, using_trimmed, trim_offset_s):
    anchors = []
    for label, col in (
        ("About to jump off", "IMU_About_Index"),
        ("Stepped off", "IMU_Stepped_Index"),
        ("Hind legs leave", "IMU_HindLeave_Index"),
        ("Lowest point after tilt", "IMU_LowestPoint_Index"),
    ):
        t = time_from_index(df, row.get(col))
        if t is not None:
            anchors.append((label, t))
    return anchors


def extract_flat_anchors(row, df, using_trimmed, trim_offset_s):
    if using_trimmed:
        return [("Trim start / motion onset", 0.0)]
    t = numeric_or_none(row.get("Trim_Offset_s"))
    return [("Trim start / motion onset", t)] if t is not None else []


def extract_tunnel_anchors(row, df, using_trimmed, trim_offset_s):
    t = numeric_or_none(row.get("IMU_Trim_Start_Time"))
    if t is None and using_trimmed:
        return [("Trim start / motion onset", 0.0)]
    if t is None:
        return []
    return [("Trim start / motion onset", t - trim_offset_s if using_trimmed else t)]


EXTRACTORS = {
    "aframe": extract_aframe_anchors,
    "jump": extract_jump_anchors,
    "teeter": extract_teeter_anchors,
    "flat": extract_flat_anchors,
    "tunnel": extract_tunnel_anchors,
}


def rep_sort_key(name):
    parts = name.split("_")
    try:
        rep_num = int(parts[-1])
    except ValueError:
        rep_num = 9999
    return (parts[0], rep_num, name)


def plot_rep(ax, rep_name, df, anchors):
    t = df["Relative_Time_s"].values

    ax.set_facecolor("#1e1e1e")
    ax.plot(t, df["Amag_raw"].values, color=SIGNAL_COLORS["amag_raw"], lw=0.8, alpha=0.3)
    ax.plot(t, df["Amag_F"].values, color=SIGNAL_COLORS["amag_f"], lw=1.5, label="Accel (5Hz)")

    if "Pressure_scaled" in df.columns:
        ax.plot(t, df["Pressure_scaled"].values, color=SIGNAL_COLORS["pressure"], lw=1.2, alpha=0.7, label="Pressure")

    ax.plot(t, df["Gmag_raw"].values, color=SIGNAL_COLORS["gmag_raw"], lw=0.8, alpha=0.3)
    ax.plot(t, df["Gmag_F"].values, color=SIGNAL_COLORS["gmag_f"], lw=1.5, label="Gyro (5Hz)")

    for idx, (label, anchor_t) in enumerate(anchors):
        if anchor_t is None:
            continue
        ax.axvline(
            x=anchor_t,
            color=ANCHOR_COLORS[idx % len(ANCHOR_COLORS)],
            lw=1.8,
            ls="--",
            label=label,
        )

    ax.set_title(rep_name, color="white", fontsize=10, loc="left")
    ax.tick_params(colors="#e0e0e0")
    ax.xaxis.label.set_color("#e0e0e0")
    ax.yaxis.label.set_color("#e0e0e0")
    for spine in ax.spines.values():
        spine.set_color("#555555")
    ax.grid(True, ls="--", alpha=0.2, color="#555555")
    ax.legend(fontsize=7, loc="upper left", framealpha=0.2, facecolor="#2b2b2b", edgecolor="#555555", labelcolor="white")


def plot_dog_obstacle(dog, obstacle, output_path=None):
    obstacle = obstacle.lower()
    if obstacle not in OBSTACLE_CONFIG:
        raise ValueError(f"Unsupported obstacle '{obstacle}'. Choose from: {', '.join(sorted(OBSTACLE_CONFIG))}")

    cfg = OBSTACLE_CONFIG[obstacle]
    csv_path = cfg["csv"]
    if not csv_path.exists():
        raise FileNotFoundError(f"Obstacle CSV not found: {csv_path}")

    anchors_df = pd.read_csv(csv_path)
    obstacle_token = obstacle.capitalize() if obstacle != "aframe" else "Aframe"
    rep_rows = anchors_df.loc[anchors_df["Folder"].astype(str).str.startswith(f"{dog}_{obstacle_token}_")].copy()
    if rep_rows.empty:
        raise ValueError(f"No reps found for {dog}_{obstacle_token} in {csv_path}")

    rep_rows = rep_rows.sort_values("Folder", key=lambda s: s.map(rep_sort_key))

    fig, axes = plt.subplots(len(rep_rows), 1, figsize=(14, max(3.2 * len(rep_rows), 4.5)), dpi=120, squeeze=False)
    fig.patch.set_facecolor("#2b2b2b")
    axes = axes[:, 0]

    extractor = EXTRACTORS[cfg["extract"]]
    data_root = ROOT / "720sync"
    for ax, (_, row) in zip(axes, rep_rows.iterrows()):
        rep_name = str(row["Folder"])
        rep_dir = data_root / rep_name
        df, _, using_trimmed, trim_offset_s = load_rep_df(rep_dir, prefer_trimmed=True)
        anchors = extractor(row, df, using_trimmed, trim_offset_s)
        plot_rep(ax, rep_name, df, anchors)

    axes[-1].set_xlabel("Time (s)", color="#e0e0e0")
    fig.suptitle(f"{dog} {obstacle_token} IMU Reps", color="white", fontsize=14, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.985], pad=0.6)

    if output_path is None:
        output_path = HERE / obstacle / f"{dog}_{obstacle_token}_imu_reps.png"
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Plot stacked IMU traces for one dog-obstacle combination.")
    parser.add_argument("dog", help="Dog name, e.g. Arya")
    parser.add_argument("obstacle", help="Obstacle type: aframe, jump, teeter, flat, tunnel")
    parser.add_argument("--output", help="Optional output PNG path")
    args = parser.parse_args()

    out = plot_dog_obstacle(args.dog, args.obstacle, output_path=args.output)
    print(out)


if __name__ == "__main__":
    main()
