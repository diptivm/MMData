"""
Teeter-specific IMU anchor detection — first-peak-trough variant.

For both small and large dogs, the algorithm finds a (lull, first-peak-after)
pair via the same lull/peak machinery, but pair-selection and the returned
anchor differ by strategy:

  * Small dogs: select the TOP-RANKED pair (widest lull wins, with rebound
    height as tie-breaker). Return the trough AFTER the peak (right_base_idx).
    Matches ANCHOR-SPRING-OFF visual.
  * Large dogs: select the CHRONOLOGICALLY-FIRST acceptable pair (the first
    lull in time that has a qualifying peak after it). Return the trough
    BEFORE the peak (left_base_idx). Matches ANCHOR-TEETER-CONTACT visual.

The returned anchor is `hind_legs_leave_teeter` for both strategies, so
callers do not need to pass a strategy-specific anchor_name.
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
    """Detect teeter IMU anchor as the trough after the first qualifying peak-after-lull."""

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
                return self._detect_first_peak_trough(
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

    def _detect_first_peak_trough(
        self,
        low_quantile,
        min_low_s,
        peak_distance_s,
        peak_prominence_scale,
        right_base_window_s,
    ):
        """Return the right-base trough after the first qualifying lull-peak pair."""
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
        if self.strategy == "large":
            # Chronologically-first acceptable pair (first lull in time with a peak after).
            _, low_start, low_end, peak_idx = min(ranked, key=lambda t: t[1])
        else:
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

        # Small dogs: trough after the peak (SPRING-OFF correlate).
        # Large dogs: trough before the peak (TEETER-CONTACT correlate).
        returned_idx = left_base_idx if self.strategy == "large" else right_base_idx

        return {
            "strategy": self.strategy,
            "signal_name": "Amag_F",
            "low_threshold": low_threshold,
            "low_region_start_index": int(low_start),
            "low_region_end_index": int(low_end),
            "low_region_start_time_s_trimmed": float(time_s[low_start]),
            "low_region_end_time_s_trimmed": float(time_s[low_end]),
            "about_to_jump_off": self._anchor(left_base_idx, time_s),
            "stepped_off": self._anchor(int(peak_idx), time_s),
            "hind_legs_leave_teeter": self._anchor(int(returned_idx), time_s),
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
            "Usage: python teeter_aligner_firstpeaktrough.py <data_dir> "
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
