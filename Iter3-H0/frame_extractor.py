"""
Extract specific frames from a video as PNG files.

Usage:
    # Extract individual frames:
    python frame_extractor.py <video_path> --frames 100,200,300 --output_dir /tmp/out

    # Extract a range with a step (coarse/fine scan):
    python frame_extractor.py <video_path> --range 1000,1500,50 --output_dir /tmp/out

    # Optional crop (x1 y1 x2 y2) for close-up views:
    python frame_extractor.py <video_path> --frames 1131 --crop 50 150 550 450 --output_dir /tmp/out

Output filename: {video_stem}_f{frame:05d}.png  (with _crop suffix if cropped)
"""

import argparse
import os
import sys

import cv2


def parse_frames(frames_arg, range_arg, total):
    if frames_arg:
        return [int(f) for f in frames_arg.split(',')]
    if range_arg:
        parts = [int(x) for x in range_arg.split(',')]
        if len(parts) != 3:
            raise ValueError("--range expects start,end,step")
        start, end, step = parts
        return list(range(start, min(end, total), step))
    raise ValueError("Provide --frames or --range")


def extract(video_path, frames, output_dir, crop=None):
    os.makedirs(output_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise IOError(f"Cannot open video: {video_path}")
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    stem = os.path.splitext(os.path.basename(video_path))[0]
    suffix = '_crop' if crop else ''
    saved = []
    for f in frames:
        if f < 0 or f >= total:
            print(f"  skip frame {f} (out of range 0..{total-1})")
            continue
        cap.set(cv2.CAP_PROP_POS_FRAMES, f)
        ok, img = cap.read()
        if not ok:
            print(f"  failed to read frame {f}")
            continue
        if crop:
            x1, y1, x2, y2 = crop
            img = img[y1:y2, x1:x2]
        out = os.path.join(output_dir, f"{stem}_f{f:05d}{suffix}.png")
        cv2.imwrite(out, img)
        saved.append(out)
    cap.release()
    return saved, total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video', help='Path to video file')
    ap.add_argument('--frames', help='Comma-separated frame numbers, e.g. 100,200,300')
    ap.add_argument('--range', dest='range_arg', help='start,end,step (end exclusive)')
    ap.add_argument('--output_dir', required=True, help='Directory to save PNGs')
    ap.add_argument('--crop', nargs=4, type=int, metavar=('X1', 'Y1', 'X2', 'Y2'), help='Optional crop region')
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.video)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    print(f"Video: {args.video}\n  total_frames={total}, fps={fps}")

    frames = parse_frames(args.frames, args.range_arg, total)
    saved, _ = extract(args.video, frames, args.output_dir, args.crop)
    print(f"Saved {len(saved)} frames to {args.output_dir}")
    for s in saved:
        print(f"  {s}")


if __name__ == '__main__':
    main()
