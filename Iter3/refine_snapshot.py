"""Zoomed refinement snapshot tool.

Wraps `MMData.capture_sync_screenshot` to render a single composite view
(video frame + IMU plot zoomed to ±window_s around the cursor) for a given
anchor frame and candidate offset. Used during FIXED/RELATIVE/STRIDE phase
refinement to check how an anchor's IMU line sits against the examples in
the heuristics file without cluttering Results/Storyboards with every tmp
candidate.

Usage:
    python Iter3/refine_snapshot.py --dir 720sync/<rep> \\
        --frame <F> --offset <offset_full_ms> \\
        [--output <path>] [--window 2.0] [--full] [--no-trimmed]

The trimmed IMU CSV is used by default (the active-region segment), which
already cuts the plotted range down substantially. On top of that:

- The default --window is 2.0 s half-width (4 s total), intended for
  sub-100 ms fine refinement in the RELATIVE/STRIDE phases.
- Pass --full for the VERY FIRST refinement after the numeric script's
  candidate offset. The script can occasionally place the candidate in
  the wrong region entirely (hundreds of ms or more off), so the first
  refinement needs to see the full trimmed IMU range to detect and
  correct that. After the first refinement, drop back to the default
  4 s window for subsequent sub-100 ms tuning.
- Pass --no-trimmed only in the rare case you explicitly need the full
  untrimmed CSV.

If --output is omitted, snapshots go to tmp/refine/<rep>_f<F>_o<offset>.png.
The tmp/refine directory is intended to be cleaned after a rep's alignment
is finalized (the final offset should then be recorded with a proper
storyboard via Iter3/storyboard.py).
"""

import argparse
import os
import sys

import pandas as pd

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from MMData import capture_sync_screenshot
from mmdata_utils import find_video_csv_pair


def _trim_offset_ms(trimmed_csv, cleaned_csv):
    """Offset in ms between the trimmed CSV's first timestamp and the cleaned
    CSV's first timestamp — i.e. how far into the full IMU stream the trimmed
    segment starts. Needed because MMData.load_data computes Relative_Time_s
    as 0-based within whichever CSV is loaded."""
    if not cleaned_csv or not os.path.exists(cleaned_csv):
        return 0.0
    t_trim = pd.read_csv(trimmed_csv, usecols=['Timestamp'], nrows=1)['Timestamp'].iloc[0]
    t_clean = pd.read_csv(cleaned_csv, usecols=['Timestamp'], nrows=1)['Timestamp'].iloc[0]
    return float(t_trim - t_clean) * 1000.0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir', required=True, help='Rep folder (e.g. 720sync/Arya_Aframe_1)')
    p.add_argument('--frame', type=int, required=True, help='Anchor video frame number')
    p.add_argument('--offset', type=int, required=True, help='Candidate full-IMU offset in ms')
    p.add_argument('--output', default=None, help='Output PNG path (default: tmp/refine/<rep>_f<F>_o<offset>.png)')
    p.add_argument('--window', type=float, default=2.0, help='Half-width of IMU x-axis window in seconds (default 2.0)')
    p.add_argument('--full', action='store_true', help='Disable x-axis windowing — plot full trimmed IMU range (use for the first refinement after the script)')
    p.add_argument('--fps', type=float, default=240.0, help='Video fps (default 240)')
    p.add_argument('--no-trimmed', action='store_true', help='Use *_cleaned.csv instead of *_trimmed.csv (default is trimmed)')
    args = p.parse_args()

    use_trimmed = not args.no_trimmed
    video_path, csv_path = find_video_csv_pair(args.dir, prefer_trimmed=use_trimmed)
    if not video_path or not csv_path:
        print(f"Error: Could not find video/CSV pair in {args.dir}", file=sys.stderr)
        sys.exit(1)

    # MMData.load_data makes Relative_Time_s 0-based within the loaded CSV.
    # If the trimmed CSV is used, shift the full-IMU offset back into trim-
    # relative space so the cursor lands on the correct sample.
    offset_for_plot = args.offset
    if use_trimmed:
        cleaned_path, _ = os.path.splitext(csv_path)
        cleaned_csv = csv_path.replace('_trimmed.csv', '_cleaned.csv')
        trim_offset_ms = _trim_offset_ms(csv_path, cleaned_csv)
        offset_for_plot = int(round(args.offset - trim_offset_ms))

    seek_ms = int(round(args.frame * 1000.0 / args.fps))

    if args.output is None:
        rep = os.path.basename(os.path.normpath(args.dir))
        out_dir = os.path.join(_ROOT, 'tmp', 'refine')
        os.makedirs(out_dir, exist_ok=True)
        args.output = os.path.join(out_dir, f'{rep}_f{args.frame}_o{args.offset}.png')

    window_s = None if args.full else args.window
    ok = capture_sync_screenshot(
        video_path, csv_path, seek_ms, offset_for_plot, args.output, window_s=window_s
    )
    if not ok:
        sys.exit(2)
    print(args.output)


if __name__ == '__main__':
    main()
