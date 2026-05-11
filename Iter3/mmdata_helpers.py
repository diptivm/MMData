"""Standalone helper functions extracted from MMData.py for use by Iter3
alignment scripts. These do not depend on PyQt and can be imported without
loading the GUI application.

Originally lived in /MMData.py (the GUI app). Copied here so that Iter3 is
a self-contained alignment toolkit.
"""

import os

import cv2
import numpy as np
import pandas as pd
from scipy.signal import butter, filtfilt


def apply_lowpass(data, cutoff, fs, order=4):
    nyquist = 0.5 * fs
    normal_cutoff = cutoff / nyquist
    if normal_cutoff >= 1:
        normal_cutoff = 0.99
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return filtfilt(b, a, data)


def load_data(csv_path):
    try:
        df = pd.read_csv(csv_path)
        if df.empty:
            return None, "CSV file is empty."
    except Exception as e:
        return None, f"Error loading CSV: {e}"

    if 'Timestamp' not in df.columns or 'Ax' not in df.columns:
        return None, "Error: 'Timestamp' or 'Ax' column not found in CSV."

    df['Relative_Time_s'] = df['Timestamp'] - df['Timestamp'].iloc[0]
    df['Relative_Time_ms'] = df['Relative_Time_s'] * 1000
    return df, None


def find_closest_data_index(df, target_time_ms):
    time_series = df['Relative_Time_ms'].values
    idx = np.searchsorted(time_series, target_time_ms, side="left")
    if idx == 0:
        return 0
    if idx == len(df):
        return len(df) - 1
    return idx if abs(time_series[idx - 1] - target_time_ms) > abs(time_series[idx] - target_time_ms) else idx - 1


def capture_sync_screenshot(video_path, csv_path, seek_ms, offset_ms, output_path, window_s=5.0):
    """Render a composite screenshot (video frame + IMU plot) without GUI.

    If window_s is None, plots the full IMU range instead of zooming to ±window_s.
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as mplt

    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_POS_MSEC, seek_ms)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        print(f"Warning: Could not read frame at {seek_ms}ms from {video_path}")
        return False
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    df, err = load_data(csv_path)
    if df is None:
        print(f"Warning: Could not load CSV: {err}")
        return False

    mag = np.sqrt(df['Ax'] ** 2 + df['Ay'] ** 2 + df['Az'] ** 2)
    mag = (mag - np.mean(mag)) / np.std(mag)
    diffs = np.diff(df['Relative_Time_s'])
    fs = 1.0 / np.mean(diffs) if len(diffs) > 0 else 100.0
    amag_f = apply_lowpass(mag, 5.0, fs)

    cursor_s = (seek_ms + offset_ms) / 1000.0

    fig, (ax_vid, ax_imu) = mplt.subplots(1, 2, figsize=(14, 5), dpi=120,
                                          gridspec_kw={'width_ratios': [1, 1.5]})
    fig.patch.set_facecolor('#2b2b2b')

    ax_vid.imshow(frame_rgb)
    ax_vid.set_title(f'Video @ {seek_ms}ms', color='white', fontsize=10)
    ax_vid.axis('off')

    ax_imu.set_facecolor('#1e1e1e')
    t = df['Relative_Time_s'].values
    ax_imu.plot(t, amag_f, color='#00bcd4', lw=1.5, label='Accel (5Hz)')
    ax_imu.axvline(x=cursor_s, color='#ff5252', lw=2, label=f'Cursor ({offset_ms:+d}ms offset)')
    if window_s is not None:
        ax_imu.set_xlim(cursor_s - window_s, cursor_s + window_s)
    ax_imu.set_title(f'IMU — offset: {offset_ms:+d}ms', color='white', fontsize=10)
    ax_imu.set_xlabel('Time (s)', color='#e0e0e0')
    ax_imu.tick_params(colors='#e0e0e0')
    for spine in ax_imu.spines.values():
        spine.set_color('#555555')
    ax_imu.grid(True, ls='--', alpha=0.2, color='#555555')
    ax_imu.legend(fontsize=7, loc='upper left', framealpha=0.2, facecolor='#2b2b2b',
                  edgecolor='#555555', labelcolor='white')

    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, facecolor=fig.get_facecolor())
    mplt.close(fig)
    print(f"Saved: {output_path}")
    return True
