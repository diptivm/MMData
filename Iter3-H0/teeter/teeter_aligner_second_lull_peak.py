"""
Teeter-specific IMU anchor detection — second-lull-peak variant.

Differences from teeter_aligner.py:
  * Small-dog branch is identical (Amag_F lull → first-peak-after; default
    anchor `hind_legs_leave_teeter`, the right-base trough).
  * Large-dog branch is rewritten to use the same Amag_F lull/peak machinery
    as the small-dog branch. It ranks all (lull, first-peak-after) pairs by
    the same lexicographic score, takes the top-2, then orders those two
    chronologically and returns the RIGHT-BASE TROUGH after the
    chronologically-LATER pair's peak. Returned under the anchor name
    `hind_legs_leave_teeter` (matching the small-dog branch's output name).
"""

import json
import os
import sys

import numpy as np
from scipy.signal import find_peaks

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_HERE)
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

from obstacle_aligner import ObstacleAligner


KNOWN_SMALL_DOGS = {"Arya", "Vivi", "Chester", "Delta", "Jyn", "Kahlua"}
KNOWN_LARGE_DOGS = {"Sass", "Tigger", "Zazu"}


def _contiguous_regions(mask):
    """Return inclusive (start, end) runs of True values."""
    indices = np.flatnonzero(mask)
    if len(indices) == 0:
        return []

    splits = np.where(np.diff(indices) > 1)[0] + 1
    groups = np.split(indices, splits)
    return [(int(group[0]), int(group[-1])) for group in groups]


class TeeterAligner(ObstacleAligner):
    """Detect teeter-related IMU anchor points from a repetition folder."""

    def __init__(self, data_dir, prefer_trimmed=True, strategy="auto"):
        super().__init__(data_dir, prefer_trimmed=prefer_trimmed)
        self.strategy = self._resolve_strategy(strategy)

    def _resolve_strategy(self, strategy):
        if strategy in {"small", "large"}:
            return strategy
        if strategy != "auto":
            raise ValueError("strategy must be one of: auto, small, large")

        dog_name = self.rep_name.split("_", 1)[0]
        if dog_name in KNOWN_SMALL_DOGS:
            return "small"
        if dog_name in KNOWN_LARGE_DOGS:
            return "large"

        raise ValueError(
            f"Could not infer teeter strategy for '{self.rep_name}'. "
            "Pass strategy='small' or strategy='large'."
        )

    def teeter_signal(self):
        return self.df["Amag_F"].to_numpy()

    def detect_teeter_imu_anchors(
        self,
        low_quantile=0.25,
        min_low_s=0.25,
        peak_distance_s=0.12,
        peak_prominence_scale=0.40,
        right_base_window_s=0.45,
    ):
        retry_params = [
            (low_quantile, min_low_s),
            (0.30, 0.20),
            (0.35, 0.18),
            (0.40, 0.15),
        ]

        last_error = None
        for retry_low_quantile, retry_min_low_s in retry_params:
            try:
                if self.strategy == "small":
                    return self._detect_small_dog_anchors(
                        low_quantile=retry_low_quantile,
                        min_low_s=retry_min_low_s,
                        peak_distance_s=peak_distance_s,
                        peak_prominence_scale=peak_prominence_scale,
                        right_base_window_s=right_base_window_s,
                    )
                return self._detect_large_dog_anchor_second_pair(
                    low_quantile=retry_low_quantile,
                    min_low_s=retry_min_low_s,
                    peak_distance_s=peak_distance_s,
                    peak_prominence_scale=peak_prominence_scale,
                    right_base_window_s=right_base_window_s,
                )
            except ValueError as exc:
                last_error = exc

        raise last_error

    def _anchor(self, index, time_s):
        relative_time_s = float(time_s[index])
        return {
            "index": int(index),
            "time_s_trimmed": relative_time_s,
            "time_s": relative_time_s + self.trim_offset_s,
        }

    def _low_regions(self, signal, low_quantile, min_low_s):
        fs = self.fs
        low_threshold = float(np.quantile(signal, low_quantile))
        min_len = max(3, int(round(fs * min_low_s)))
        regions = [
            region
            for region in _contiguous_regions(signal <= low_threshold)
            if (region[1] - region[0] + 1) >= min_len
        ]
        return low_threshold, regions

    def _rank_lull_peak_pairs(self, signal, peaks, regions):
        """Build and rank (lull, first-peak-after-it) pairs.

        Score is lexicographic: (-low_width, -rebound_height, low_mean), so
        the widest lull wins, with rebound height as tie-breaker, then a
        lower lull mean.
        """
        candidates = []
        for start, end in regions:
            post_peaks = peaks[peaks > end]
            if len(post_peaks) == 0:
                continue
            first_peak = int(post_peaks[0])
            low_mean = float(signal[start:end + 1].mean())
            low_width = end - start + 1
            rebound_height = float(signal[first_peak] - low_mean)
            score = (-low_width, -rebound_height, low_mean)
            candidates.append((score, int(start), int(end), first_peak))
        candidates.sort(key=lambda t: t[0])
        return candidates

    def _detect_small_dog_anchors(
        self,
        low_quantile,
        min_low_s,
        peak_distance_s,
        peak_prominence_scale,
        right_base_window_s,
    ):
        signal = self.teeter_signal()
        time_s = self.df["Relative_Time_s"].to_numpy()
        fs = self.fs

        low_threshold, low_regions = self._low_regions(signal, low_quantile, min_low_s)
        if not low_regions:
            raise ValueError("Could not find a prolonged low-acceleration teeter period.")

        prominence = max(0.08, float(np.std(signal) * peak_prominence_scale))
        peak_distance = max(1, int(round(fs * peak_distance_s)))
        peaks, _ = find_peaks(signal, distance=peak_distance, prominence=prominence)
        if len(peaks) == 0:
            raise ValueError("Could not find a post-low teeter acceleration peak.")

        ranked = self._rank_lull_peak_pairs(signal, peaks, low_regions)
        if not ranked:
            raise ValueError("Found low regions, but none were followed by a peak.")
        _, low_start, low_end, peak_idx = ranked[0]

        left_start = low_end
        left_base_idx = int(np.argmin(signal[left_start:peak_idx + 1]) + left_start)

        minima, _ = find_peaks(-signal, distance=max(1, peak_distance // 2))
        right_minima = minima[minima > peak_idx]
        if len(right_minima) > 0:
            right_base_idx = int(right_minima[0])
        else:
            right_window = max(3, int(round(fs * right_base_window_s)))
            search_end = min(len(signal), peak_idx + right_window)
            right_base_idx = int(np.argmin(signal[peak_idx:search_end]) + peak_idx)

        next_peaks = peaks[peaks > peak_idx]
        if len(next_peaks) > 0 and right_base_idx > int(next_peaks[0]):
            next_peak_idx = int(next_peaks[0])
            right_base_idx = int(
                np.argmin(signal[peak_idx:next_peak_idx + 1]) + peak_idx
            )

        return {
            "strategy": "small",
            "signal_name": "Amag_F",
            "low_threshold": low_threshold,
            "low_region_start_index": int(low_start),
            "low_region_end_index": int(low_end),
            "low_region_start_time_s_trimmed": float(time_s[low_start]),
            "low_region_end_time_s_trimmed": float(time_s[low_end]),
            "about_to_jump_off": self._anchor(left_base_idx, time_s),
            "stepped_off": self._anchor(int(peak_idx), time_s),
            "hind_legs_leave_teeter": self._anchor(right_base_idx, time_s),
        }

    def _detect_large_dog_anchor_second_pair(
        self,
        low_quantile,
        min_low_s,
        peak_distance_s,
        peak_prominence_scale,
        right_base_window_s,
    ):
        """Large dogs: take the top-2 ranked (lull, first-peak-after) pairs,
        order chronologically, and return the right-base TROUGH after the
        chronologically-later pair's peak as `hind_legs_leave_teeter`.
        """
        signal = self.teeter_signal()
        time_s = self.df["Relative_Time_s"].to_numpy()
        fs = self.fs

        low_threshold, low_regions = self._low_regions(signal, low_quantile, min_low_s)
        if not low_regions:
            raise ValueError("Could not find a prolonged low-acceleration teeter period.")

        prominence = max(0.08, float(np.std(signal) * peak_prominence_scale))
        peak_distance = max(1, int(round(fs * peak_distance_s)))
        peaks, _ = find_peaks(signal, distance=peak_distance, prominence=prominence)
        if len(peaks) == 0:
            raise ValueError("Could not find a post-low teeter acceleration peak.")

        ranked = self._rank_lull_peak_pairs(signal, peaks, low_regions)
        if len(ranked) < 2:
            raise ValueError(
                "Need at least two ranked (lull, peak) pairs for the second-pair "
                f"strategy; found {len(ranked)}."
            )

        # Take the top-2 by ranking score, then order chronologically by lull start.
        top2 = sorted(ranked[:2], key=lambda t: t[1])
        first_score, first_start, first_end, first_peak = top2[0]
        second_score, second_start, second_end, second_peak = top2[1]

        # Right-base trough after the chronologically-later peak — same logic
        # as the small-dog branch's `hind_legs_leave_teeter`.
        minima, _ = find_peaks(-signal, distance=max(1, peak_distance // 2))
        right_minima = minima[minima > second_peak]
        if len(right_minima) > 0:
            right_base_idx = int(right_minima[0])
        else:
            right_window = max(3, int(round(fs * right_base_window_s)))
            search_end = min(len(signal), second_peak + right_window)
            right_base_idx = int(np.argmin(signal[second_peak:search_end]) + second_peak)
        next_peaks = peaks[peaks > second_peak]
        if len(next_peaks) > 0 and right_base_idx > int(next_peaks[0]):
            next_peak_idx = int(next_peaks[0])
            right_base_idx = int(np.argmin(signal[second_peak:next_peak_idx + 1]) + second_peak)

        return {
            "strategy": "large",
            "signal_name": "Amag_F",
            "low_threshold": low_threshold,
            "first_lull_start_index": int(first_start),
            "first_lull_end_index": int(first_end),
            "first_lull_start_time_s_trimmed": float(time_s[first_start]),
            "first_lull_end_time_s_trimmed": float(time_s[first_end]),
            "first_pair_peak": self._anchor(int(first_peak), time_s),
            "second_lull_start_index": int(second_start),
            "second_lull_end_index": int(second_end),
            "second_lull_start_time_s_trimmed": float(time_s[second_start]),
            "second_lull_end_time_s_trimmed": float(time_s[second_end]),
            "second_pair_peak": self._anchor(int(second_peak), time_s),
            "hind_legs_leave_teeter": self._anchor(int(right_base_idx), time_s),
        }

    def align(self, anchor_name=None, video_anchor_frame=None):
        if video_anchor_frame is None:
            raise ValueError("video_anchor_frame is required for teeter alignment.")

        anchors = self.detect_teeter_imu_anchors()
        if anchor_name is None:
            anchor_name = "hind_legs_leave_teeter"
        if anchor_name not in anchors:
            raise ValueError(f"Unknown teeter anchor '{anchor_name}'")

        video_ms = self.frame_to_ms(int(video_anchor_frame))
        imu_ms = anchors[anchor_name]["time_s"] * 1000.0
        offset_ms = imu_ms - video_ms

        return {
            "offset_ms": float(offset_ms),
            "confidence": 0.70 if self.strategy == "small" else 0.65,
            "strategy": self.strategy,
            "anchor_name": anchor_name,
            "video_anchor_frame": int(video_anchor_frame),
            "imu_anchor_index": anchors[anchor_name]["index"],
            "imu_anchor_time_s": anchors[anchor_name]["time_s"],
            "anchors": anchors,
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: python teeter_aligner_second_lull_peak.py <data_dir> "
            "[strategy] [anchor_name] [video_anchor_frame]"
        )
        sys.exit(1)

    data_dir = sys.argv[1]
    strategy = "auto"
    arg_idx = 2
    if len(sys.argv) > 2 and sys.argv[2] in {"auto", "small", "large"}:
        strategy = sys.argv[2]
        arg_idx = 3

    aligner = TeeterAligner(data_dir, prefer_trimmed=True, strategy=strategy)

    if len(sys.argv) <= arg_idx:
        result = aligner.detect_teeter_imu_anchors()
    else:
        anchor_name = sys.argv[arg_idx]
        video_anchor_frame = int(sys.argv[arg_idx + 1])
        result = aligner.align(
            anchor_name=anchor_name,
            video_anchor_frame=video_anchor_frame,
        )

    print(json.dumps(result, indent=2))
