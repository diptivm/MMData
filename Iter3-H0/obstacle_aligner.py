"""
Base class for obstacle-specific video-to-IMU alignment.

Each obstacle type (Aframe, Teeter, Flat, etc.) subclasses ObstacleAligner
and implements its own align() method using obstacle-specific heuristics.
"""

import os
import sys
from abc import ABC, abstractmethod

import cv2
import numpy as np
import pandas as pd

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
for _extra_path in (
    _ROOT,
    os.path.join(_ROOT, 'Tools'),
    os.path.join(_ROOT, 'MMData Tools'),
):
    if _extra_path not in sys.path:
        sys.path.insert(0, _extra_path)

from preprocessing import preprocess_imu
from mmdata_utils import find_video_csv_pair


class ObstacleAligner(ABC):
    """Abstract base for aligning a video to IMU data for a single repetition.

    Parameters
    ----------
    data_dir : str
        Path to a repetition folder (e.g. 720sync/Derby_Aframe_1/) containing
        one video file and one cleaned IMU CSV.
    prefer_trimmed : bool
        If True, prefer *_trimmed.csv over *_cleaned.csv.
    """

    _HERE = os.path.dirname(os.path.abspath(__file__))

    def __init__(self, data_dir, prefer_trimmed=False):
        self.data_dir = data_dir
        self.rep_name = os.path.basename(os.path.normpath(data_dir))
        self.prefer_trimmed = prefer_trimmed

        video_path, csv_path = find_video_csv_pair(data_dir, prefer_trimmed=prefer_trimmed)
        if not video_path or not csv_path:
            raise FileNotFoundError(f"Could not find video/CSV pair in {data_dir}")

        self.video_path = video_path
        self.csv_path = csv_path
        self.using_trimmed = '_trimmed.csv' in csv_path

        # A trimmed CSV is REQUIRED when prefer_trimmed=True. find_video_csv_pair
        # silently falls back to the cleaned CSV if the trimmed one is missing;
        # catch that case here and fail loudly with instructions to re-trim.
        if prefer_trimmed and not self.using_trimmed:
            raise FileNotFoundError(
                f"[{self.rep_name}] prefer_trimmed=True but no *_trimmed.csv "
                f"was found in {data_dir}. The alignment pipeline requires "
                f"pre-trimmed IMU CSVs. Re-run the trim step with:\n"
                f"    python Iter3/trim_imu.py <master_csv> {os.path.dirname(data_dir)}\n"
                f"(see Iter3/trim_imu.py for details). This condition should "
                f"also be flagged in the Notes column of the results CSV for "
                f"this rep."
            )

        # Preprocess IMU
        self.df = preprocess_imu(csv_path)

        self.fs = self.df.attrs['fs']

        # Trim offset: time (s) from original IMU start to trimmed start.
        # Read directly from the trimmed CSV's first Relative_Time_s row
        # (the trimmed CSV carries original timestamps, so the first row's
        # relative time within the *cleaned* timeline is the trim offset).
        self.trim_offset_s = 0.0
        if self.using_trimmed:
            self.trim_offset_s = self._compute_trim_offset_from_cleaned()

        # Video metadata
        cap = cv2.VideoCapture(video_path)
        self.video_fps = cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.video_duration_ms = (self.total_frames / self.video_fps) * 1000
        cap.release()

    def _compute_trim_offset_from_cleaned(self):
        """Compute the trim offset (s) by diffing the first Timestamp of the
        trimmed and cleaned CSVs for this rep.

        The trimmed CSV preserves the original Timestamp values from the
        cleaned CSV, so the difference between their first Timestamp rows is
        exactly the time (in seconds) at which the trimmed region begins
        within the full cleaned stream. If the cleaned CSV cannot be found,
        raises FileNotFoundError — we deliberately do NOT silently fall back
        to 0, because that would invalidate all full-IMU times downstream.
        """
        cleaned_path = self.csv_path.replace('_trimmed.csv', '_cleaned.csv')
        if not os.path.exists(cleaned_path):
            raise FileNotFoundError(
                f"[{self.rep_name}] trimmed CSV is present but cleaned CSV "
                f"was not found at {cleaned_path}. The trim offset cannot be "
                f"computed without the cleaned reference."
            )
        cleaned_ts0 = float(pd.read_csv(cleaned_path, usecols=['Timestamp']).iloc[0]['Timestamp'])
        trimmed_ts0 = float(pd.read_csv(self.csv_path, usecols=['Timestamp']).iloc[0]['Timestamp'])
        return trimmed_ts0 - cleaned_ts0

    @abstractmethod
    def align(self):
        """Find the best time offset (ms) to align video to IMU.

        Returns
        -------
        dict with at least:
            offset_ms : float
                The offset such that imu_time = video_time + offset_ms.
            confidence : float
                A score in [0, 1] indicating alignment confidence.
        """
        ...

    def frame_to_ms(self, frame_num):
        """Convert a video frame number to milliseconds."""
        return (frame_num / self.video_fps) * 1000

    def ms_to_frame(self, ms):
        """Convert milliseconds to the nearest video frame number."""
        return int(round((ms / 1000) * self.video_fps))

    def imu_time_at(self, video_ms, offset_ms):
        """Return the IMU time (s) corresponding to a video time + offset."""
        return (video_ms + offset_ms) / 1000.0
