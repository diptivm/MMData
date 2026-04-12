"""
Extract teeter anchor region frames using ffmpeg (no opencv).
For each rep, extracts frames around the estimated f4-f6 region
so we can visually identify the true anchor frames.
"""
import os
import subprocess
import sys

SYNC_DIR = "/Users/DiptiVM1/Projects/MMData/720sync"
OUT_DIR = "/Users/DiptiVM1/Projects/MMData/Iter 2 alignment/teeter/anchor_screenshots"
FPS = 240

# Reps with initial estimates from the existing CSV
# Format: (folder, dog_lower, rep_num, est_f4, est_f5, est_f6)
REPS = [
    ("Nico_Teeter_1", "nico", 1, 950, 962, 972),
    ("Nico_Teeter_2", "nico", 2, 1022, 1033, 1155),
    ("Nico_Teeter_3", "nico", 3, 1222, 1240, 1420),
    ("Nico_Teeter_4", "nico", 4, 1205, 1218, 1320),
    ("Noodle_Teeter_1", "noodle", 1, 2115, 2135, 2158),
    ("Noodle_Teeter_2", "noodle", 2, 1760, 1784, 1830),
    ("Noodle_Teeter_4", "noodle", 4, 1560, 1585, 1640),
    ("Noodle_Teeter_5", "noodle", 5, 1680, 1710, 1745),
    ("Pizza_Teeter_1", "pizza", 1, 2060, 2085, 2110),
    ("Pizza_Teeter_2", "pizza", 2, 1910, 1935, 1960),
    ("Pizza_Teeter_3", "pizza", 3, 2310, 2345, 2380),
    ("Pizza_Teeter_4", "pizza", 4, 2110, 2140, 2170),
]


def frame_to_timestamp(frame_num, fps=240):
    """Convert frame number to HH:MM:SS.mmm timestamp."""
    seconds = frame_num / fps
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}"


def extract_single_frame(video_path, frame_num, output_path, fps=240):
    """Extract a single frame using ffmpeg."""
    timestamp = frame_to_timestamp(frame_num, fps)
    cmd = [
        "ffmpeg", "-y", "-ss", timestamp,
        "-i", video_path,
        "-frames:v", "1",
        "-q:v", "2",
        output_path
    ]
    subprocess.run(cmd, capture_output=True, timeout=30)


def extract_frames_for_rep(folder, dog_lower, rep_num, est_f4, est_f5, est_f6):
    """Extract frames around the anchor region for one rep."""
    video_path = os.path.join(
        SYNC_DIR, folder,
        f"rep{rep_num}_teeter_{dog_lower}_full_720p.mp4"
    )
    if not os.path.exists(video_path):
        print(f"  WARNING: Video not found: {video_path}")
        return

    rep_dir = os.path.join(OUT_DIR, folder)
    os.makedirs(rep_dir, exist_ok=True)

    # For Nico (2o2o), we need a wider range after f5 since f6 can be 100-180 frames later
    is_nico = dog_lower == "nico"

    # Extract a wider context: from ~200 frames before est_f4 to capture f1-f3,
    # and through est_f6 + margin
    # For f1-f3 context: every 20 frames from f4-300 to f4-50
    start_context = max(0, est_f4 - 300)
    for f in range(start_context, est_f4 - 40, 20):
        out = os.path.join(rep_dir, f"frame_{f:05d}_context.jpg")
        extract_single_frame(video_path, f, out)

    # Dense extraction around f4 region: every 5 frames from f4-50 to f4+20
    for f in range(max(0, est_f4 - 50), est_f4 + 25, 5):
        out = os.path.join(rep_dir, f"frame_{f:05d}_f4region.jpg")
        extract_single_frame(video_path, f, out)

    # Dense extraction around f5 region: every 5 frames from f5-30 to f5+30
    for f in range(max(0, est_f5 - 30), est_f5 + 35, 5):
        out = os.path.join(rep_dir, f"frame_{f:05d}_f5region.jpg")
        extract_single_frame(video_path, f, out)

    # Dense extraction around f6 region
    if is_nico:
        # Nico: f6 can be 100-180 frames after f5, need wider range
        # Extract every 10 frames from f5+20 to f5+200
        for f in range(est_f5 + 20, est_f5 + 210, 10):
            out = os.path.join(rep_dir, f"frame_{f:05d}_f6region.jpg")
            extract_single_frame(video_path, f, out)
    else:
        # Normal: every 5 frames around f6
        for f in range(max(0, est_f6 - 40), est_f6 + 50, 5):
            out = os.path.join(rep_dir, f"frame_{f:05d}_f6region.jpg")
            extract_single_frame(video_path, f, out)

    print(f"  Extracted frames for {folder}")


if __name__ == "__main__":
    # Process specific rep if given as argument, otherwise all
    target = sys.argv[1] if len(sys.argv) > 1 else None

    for folder, dog_lower, rep_num, est_f4, est_f5, est_f6 in REPS:
        if target and folder != target:
            continue
        print(f"Processing {folder}...")
        extract_frames_for_rep(folder, dog_lower, rep_num, est_f4, est_f5, est_f6)

    print("Done!")
