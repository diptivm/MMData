"""
Aframe-specific video-to-IMU alignment.

Heuristic: the dog jumping over the A-frame apex is briefly airborne,
producing a near-zero dip in accelerometer magnitude. This dip sits
between two large peaks (jump onto and jump off the A-frame).

The aligner matches the known apex video frame to the IMU dip between
the two largest peaks.
"""

import os
import sys

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_HERE)
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

from obstacle_aligner import ObstacleAligner

APEX_FRAMES_CSV = os.path.join(_HERE, 'Aframe Apex Frames.csv')


class AframeAligner(ObstacleAligner):
    """Align an A-frame repetition using the apex-dip anchor.

    Parameters
    ----------
    data_dir : str
        Path to a repetition folder (e.g. 720sync/Derby_Aframe_1/).
    apex_frame : int or None
        Video frame number where the dog is at the A-frame apex.
        If None, attempts to read from a frame_*_apex.png file in data_dir.
    prefer_trimmed : bool
        If True, prefer *_trimmed.csv over *_cleaned.csv.
    """

    def __init__(self, data_dir, apex_frame=None, prefer_trimmed=False):
        super().__init__(data_dir, prefer_trimmed=prefer_trimmed)
        self.apex_frame = apex_frame or self._detect_apex_frame()

    def _detect_apex_frame(self):
        """Look up the apex frame number from Aframe Apex Frames.csv."""
        if not os.path.exists(APEX_FRAMES_CSV):
            return None
        df = pd.read_csv(APEX_FRAMES_CSV)
        row = df.loc[df['Folder'] == self.rep_name]
        if row.empty:
            return None
        n = int(row.iloc[0]['Apex Frame'])
        return n if n > 0 else None

    def find_apex_dip(self):
        """Find the IMU time (s) of the apex dip.

        Strategy: locate the top 3 pressure dips (deepest local minima in the
        filtered pressure curve). For each candidate, inspect the accel
        magnitude at that same instant. Return the deepest pressure dip whose
        accel is also much lower than the mean accel — i.e., the dog is
        airborne (low accel) at the moment of lowest cabin pressure (apex).

        When using a trimmed CSV, the returned time is relative to the
        *original* (untrimmed) IMU stream, adjusted by trim_offset_s.

        Returns
        -------
        dip_time_s : float
            IMU time in seconds of the apex dip (relative to original IMU start).
        dip_index : int
            DataFrame row index of the dip within the loaded CSV.
        """
        if 'Pressure_F' not in self.df.columns:
            raise ValueError("No Pressure data available in this CSV.")

        time_s = self.df['Relative_Time_s'].values
        pressure = self.df['Pressure_F'].values
        amag = self.df['Amag_F'].values

        # Find local minima in pressure by running find_peaks on -pressure
        min_indices, _ = find_peaks(
            -pressure,
            distance=int(self.fs * 0.3),
            prominence=np.std(pressure) * 0.2,
        )

        if len(min_indices) == 0:
            # Fallback to global minimum
            dip_index = int(np.argmin(pressure))
            return time_s[dip_index] + self.trim_offset_s, dip_index

        # Sort by pressure value ascending — deepest dip first
        order = np.argsort(pressure[min_indices])
        top3 = min_indices[order[:3]]

        # "Much lower than average accel": below mean - 0.5 * std
        amag_mean = float(np.mean(amag))
        amag_std = float(np.std(amag))
        accel_thresh = amag_mean - 0.5 * amag_std

        for idx in top3:
            if amag[idx] < accel_thresh:
                return time_s[idx] + self.trim_offset_s, int(idx)

        # No candidate satisfied the accel constraint — fall back to deepest
        dip_index = int(top3[0])
        return time_s[dip_index] + self.trim_offset_s, dip_index

    def align(self):
        """Compute the offset aligning the apex video frame to the IMU dip.

        Returns
        -------
        dict
            offset_ms : float
                Offset such that imu_time = video_time + offset_ms.
            confidence : float
                Confidence score in [0, 1].
            apex_frame : int
                Video frame used as anchor.
            dip_time_s : float
                IMU time of the apex dip (relative to original IMU start).
            dip_index : int
                DataFrame row index of the dip.
        """
        if self.apex_frame is None:
            raise ValueError(
                f"No apex frame for {self.rep_name}. "
                "Provide apex_frame or add a frame_*_apex.png file."
            )

        apex_video_ms = self.frame_to_ms(self.apex_frame)
        dip_time_s, dip_index = self.find_apex_dip()
        dip_time_ms = dip_time_s * 1000

        offset_ms = dip_time_ms - apex_video_ms

        # Confidence: combine pressure-dip depth and how-low-accel-is at that point
        pressure = self.df['Pressure_F'].values
        amag = self.df['Amag_F'].values
        p_range = pressure.max() - pressure.min()
        p_conf = float((pressure.max() - pressure[dip_index]) / p_range) if p_range > 0 else 0.0
        a_mean = float(np.mean(amag))
        a_std = float(np.std(amag))
        a_conf = float(np.clip((a_mean - amag[dip_index]) / (2 * a_std), 0, 1)) if a_std > 0 else 0.0
        confidence = float(np.clip(0.5 * p_conf + 0.5 * a_conf, 0, 1))

        return {
            'offset_ms': offset_ms,
            'confidence': confidence,
            'apex_frame': self.apex_frame,
            'dip_time_s': dip_time_s,
            'dip_index': dip_index,
        }


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python aframe_aligner.py <data_dir> [apex_frame]")
        sys.exit(1)

    data_dir = sys.argv[1]
    apex = int(sys.argv[2]) if len(sys.argv) > 2 else None
    aligner = AframeAligner(data_dir, apex_frame=apex)
    result = aligner.align()

    print(f"\n{aligner.rep_name}")
    print(f"  Apex frame:   {result['apex_frame']}")
    print(f"  IMU dip at:   {result['dip_time_s']:.3f}s (row {result['dip_index']})")
    print(f"  Offset:       {result['offset_ms']:+.1f} ms")
    print(f"  Confidence:   {result['confidence']:.2f}")
