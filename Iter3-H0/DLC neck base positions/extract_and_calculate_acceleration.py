#!/usr/bin/env python3
"""
Extract bodyparts data and calculate acceleration from DeepLabCut JSON output.

This script:
1. Extracts bodyparts[row_index][column_index] from each frame
2. Creates zero-padded entries for frames where data is missing
3. Calculates second derivatives (acceleration) only for continuous tracking segments
4. Exports to CSV with x, y, z, ax, ay, az, and accel_magnitude columns
"""

import json
import csv
import math
import argparse
import numpy as np
from scipy.signal import savgol_filter
from scipy.fft import fft, fftfreq, ifft
from scipy.linalg import block_diag


def is_zero_padded(row):
    """Check if a row is zero-padded (all zeros)."""
    return row[0] == 0.0 and row[1] == 0.0 and row[2] == 0.0


class KalmanFilter3D:
    """
    Kalman filter for 3D position tracking with constant velocity model.
    
    State vector: [x, y, z, vx, vy, vz]
    - Position (x, y, z) in pixel space
    - Velocity (vx, vy, vz) in pixels per frame
    
    Measurement: [x, y, z] from DLC
    
    Features:
    - Predicts position based on previous position + velocity
    - Innovation gating: rejects measurements with large prediction errors
    - Handles missing data (zero-padded entries)
    """
    
    def __init__(self, dt=1.0, process_noise=1.0, measurement_noise=10.0, gate_threshold=100.0):
        """
        Initialize Kalman filter.
        
        Args:
            dt: Time step (default: 1.0 frame)
            process_noise: Process noise covariance (higher = trust measurements more)
            measurement_noise: Measurement noise covariance (higher = trust predictions more)
            gate_threshold: Innovation gating threshold in pixels (reject if error > this)
        """
        self.dt = dt
        self.gate_threshold = gate_threshold
        
        # State: [x, y, z, vx, vy, vz]
        self.state = None  # 6x1 vector
        self.P = None      # 6x6 covariance matrix
        
        # State transition matrix (constant velocity model)
        # x_t = x_t-1 + vx*dt
        # vx_t = vx_t-1
        self.F = np.array([
            [1, 0, 0, dt, 0,  0],   # x  = x  + vx*dt
            [0, 1, 0, 0,  dt, 0],   # y  = y  + vy*dt
            [0, 0, 1, 0,  0,  dt],  # z  = z  + vz*dt
            [0, 0, 0, 1,  0,  0],   # vx = vx
            [0, 0, 0, 0,  1,  0],   # vy = vy
            [0, 0, 0, 0,  0,  1]    # vz = vz
        ])
        
        # Measurement matrix (we only observe position)
        self.H = np.array([
            [1, 0, 0, 0, 0, 0],  # measure x
            [0, 1, 0, 0, 0, 0],  # measure y
            [0, 0, 1, 0, 0, 0]   # measure z
        ])
        
        # Process noise covariance (uncertainty in velocity changes)
        # Higher values = expect more erratic motion
        q = process_noise
        self.Q = np.array([
            [q*dt**4/4, 0, 0, q*dt**3/2, 0, 0],
            [0, q*dt**4/4, 0, 0, q*dt**3/2, 0],
            [0, 0, q*dt**4/4, 0, 0, q*dt**3/2],
            [q*dt**3/2, 0, 0, q*dt**2, 0, 0],
            [0, q*dt**3/2, 0, 0, q*dt**2, 0],
            [0, 0, q*dt**3/2, 0, 0, q*dt**2]
        ])
        
        # Measurement noise covariance (DLC uncertainty)
        # Higher values = trust measurements less
        r = measurement_noise
        self.R = np.eye(3) * r
        
        self.initialized = False
        self.num_rejected = 0
        self.num_accepted = 0
        
    def initialize(self, measurement):
        """
        Initialize filter with first valid measurement.
        
        Args:
            measurement: [x, y, z] initial position
        """
        # State: [x, y, z, 0, 0, 0] (zero initial velocity)
        self.state = np.array([
            measurement[0], measurement[1], measurement[2],
            0.0, 0.0, 0.0
        ])
        
        # Initial covariance (high uncertainty)
        self.P = np.eye(6) * 1000.0
        self.initialized = True
    
    def predict(self):
        """
        Prediction step: estimate state at next time step.
        
        Returns:
            Predicted position [x, y, z]
        """
        if not self.initialized:
            return None
        
        # Predict state: x_pred = F * x
        self.state = self.F @ self.state
        
        # Predict covariance: P_pred = F * P * F^T + Q
        self.P = self.F @ self.P @ self.F.T + self.Q
        
        # Return predicted position (first 3 elements)
        return self.state[:3].copy()
    
    def update(self, measurement, is_valid=True):
        """
        Update step: correct prediction with measurement.
        
        Args:
            measurement: [x, y, z] measured position
            is_valid: Whether measurement is valid (not zero-padded)
        
        Returns:
            Filtered position [x, y, z]
            Whether measurement was accepted (bool)
            Innovation distance in pixels (float)
            Predicted position [x, y, z] (before measurement update)
        """
        if not self.initialized:
            if is_valid:
                self.initialize(measurement)
                return measurement, True, 0.0, [0.0, 0.0, 0.0] 
            else:
                return [0.0, 0.0, 0.0], False, 0.0, [0.0, 0.0, 0.0]
        
        # Predict first
        predicted_pos = self.predict()
        
        # If no valid measurement, return prediction
        if not is_valid:
            return predicted_pos.tolist(), False, 0.0, predicted_pos.tolist()
        
        # Innovation (measurement residual)
        z = np.array(measurement)
        z_pred = self.H @ self.state
        innovation = z - z_pred
        
        # Innovation covariance
        S = self.H @ self.P @ self.H.T + self.R
        
        # Euclidean distance for gating (in pixels)
        # This is more intuitive than Mahalanobis distance
        innovation_distance_pixels = np.linalg.norm(innovation)
        
        # Gate: reject measurement if innovation is too large (in pixels)
        if innovation_distance_pixels > self.gate_threshold:
            # Reject measurement, use prediction
            self.num_rejected += 1
            return predicted_pos.tolist(), False, innovation_distance_pixels, predicted_pos.tolist()
        
        # Accept measurement - perform Kalman update
        self.num_accepted += 1
        
        # Kalman gain
        K = self.P @ self.H.T @ np.linalg.inv(S)
        
        # Update state: x = x + K * innovation
        self.state = self.state + K @ innovation
        
        # Update covariance: P = (I - K*H) * P
        I = np.eye(6)
        self.P = (I - K @ self.H) @ self.P
        
        # Return filtered position
        return self.state[:3].tolist(), True, innovation_distance_pixels, predicted_pos.tolist()
    
    def get_stats(self):
        """Get filter statistics."""
        total = self.num_accepted + self.num_rejected
        if total == 0:
            return {'accepted': 0, 'rejected': 0, 'rejection_rate': 0.0}
        return {
            'accepted': self.num_accepted,
            'rejected': self.num_rejected,
            'rejection_rate': self.num_rejected / total
        }


def extract_bodyparts_data(json_file, row_index=0, column_index=15):
    """
    Extract bodyparts data from JSON file.
    
    Args:
        json_file: Path to the DeepLabCut JSON file
        row_index: Which instance/row to extract (default: 0 for first detection)
        column_index: Which keypoint/column to extract (default: 15)
    
    Returns:
        List of [x, y, z] values for each frame
    """
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    extracted_series = []
    
    for frame_idx, frame in enumerate(data):
        bodyparts = frame['bodyparts']
        
        # Default to zero entry
        entry = [0.0, 0.0, 0.0]
        
        # Check if specified row exists
        if len(bodyparts) > row_index:
            row = bodyparts[row_index]
            
            # Only take the specified column if the entire row is "full" (i.e., all 39 keypoints are present and none of their (x, y) values are -1)
            is_row_full = (
                len(row) == 39 and
                all(len(kp) >= 2 and kp[0] != -1 and kp[1] != -1 for kp in row)
            )
            
            if is_row_full and len(row) > column_index:
                col = row[column_index]
                # Guaranteed by is_row_full: col is valid
                entry = col
        
        extracted_series.append(entry)
    
    return extracted_series


def apply_kalman_filter(position_data, process_noise=1.0, measurement_noise=10.0, 
                       gate_threshold=100.0, dt=1.0):
    """
    Apply Kalman filter to position sequence to smooth and reject outliers.
    
    Args:
        position_data: List of [x, y, z] positions
        process_noise: Process noise covariance (default: 1.0)
                      Higher = expect more erratic motion, trust measurements more
        measurement_noise: Measurement noise covariance (default: 10.0)
                          Higher = trust measurements less, trust predictions more
        gate_threshold: Innovation gating threshold in pixels (default: 100.0)
                       Measurements with prediction error > this are rejected
        dt: Time step in frames (default: 1.0)
    
    Returns:
        Filtered position data (same format as input)
        Dictionary with filter statistics
        Innovation distances (list of floats, one per frame)
        Predicted positions (list of [x, y, z], one per frame)
    """
    kf = KalmanFilter3D(
        dt=dt,
        process_noise=process_noise,
        measurement_noise=measurement_noise,
        gate_threshold=gate_threshold
    )
    
    filtered_data = []
    innovation_distances = []
    predicted_positions = []
    
    for i, pos in enumerate(position_data):
        is_valid = not is_zero_padded(pos)
        
        # Update filter
        filtered_pos, accepted, innovation_dist, predicted_pos = kf.update(pos, is_valid=is_valid)
        filtered_data.append(filtered_pos)
        innovation_distances.append(innovation_dist)
        predicted_positions.append(predicted_pos)
    
    # Get statistics
    stats = kf.get_stats()
    
    return filtered_data, stats, innovation_distances, predicted_positions


def calculate_accelerations(position_data):
    """
    Calculate second derivatives (acceleration) from position data.
    
    Uses central difference formula: f''(i) = f(i+1) - 2*f(i) + f(i-1)
    Only calculates when all three frames (i-1, i, i+1) have valid data.
    
    Args:
        position_data: List of [x, y, z] values
    
    Returns:
        Tuple of (ax_list, ay_list, az_list)
    """
    ax_list = []
    ay_list = []
    az_list = []
    
    for i in range(len(position_data)):
        if i == 0 or i == len(position_data) - 1:
            # Boundary points
            ax_list.append(0.0)
            ay_list.append(0.0)
            az_list.append(0.0)
        else:
            # Check if any of the three frames involved are zero-padded
            if (is_zero_padded(position_data[i-1]) or 
                is_zero_padded(position_data[i]) or 
                is_zero_padded(position_data[i+1])):
                # If any frame is zero-padded, set acceleration to 0
                ax_list.append(0.0)
                ay_list.append(0.0)
                az_list.append(0.0)
            else:
                # All three frames have valid data, calculate acceleration
                ax = position_data[i+1][0] - 2*position_data[i][0] + position_data[i-1][0]
                ay = position_data[i+1][1] - 2*position_data[i][1] + position_data[i-1][1]
                az = position_data[i+1][2] - 2*position_data[i][2] + position_data[i-1][2]
                
                ax_list.append(ax)
                ay_list.append(ay)
                az_list.append(az)
    
    return ax_list, ay_list, az_list


def filter_accel_magnitudes(ax_list, ay_list, az_list, threshold=10):
    """
    Filter acceleration values by setting magnitudes above threshold to 0.
    
    Args:
        ax_list: List of x-acceleration values
        ay_list: List of y-acceleration values
        az_list: List of z-acceleration values
        threshold: Maximum allowed acceleration magnitude (default: 10)
    
    Returns:
        Tuple of filtered (ax_list, ay_list, az_list)
    """
    filtered_ax = []
    filtered_ay = []
    filtered_az = []
    num_filtered = 0
    
    for i in range(len(ax_list)):
        accel_magnitude = math.sqrt(ax_list[i]**2 + ay_list[i]**2 + az_list[i]**2)
        
        if accel_magnitude > threshold:
            # Set to 0 if magnitude exceeds threshold
            filtered_ax.append(0.0)
            filtered_ay.append(0.0)
            filtered_az.append(0.0)
            num_filtered += 1
        else:
            # Keep original values
            filtered_ax.append(ax_list[i])
            filtered_ay.append(ay_list[i])
            filtered_az.append(az_list[i])
    
    print(f"Filtered {num_filtered} acceleration values with magnitude > {threshold}")
    
    return filtered_ax, filtered_ay, filtered_az


def lowpass_filter_frequency_domain(ax_list, ay_list, az_list, fps=240, cutoff_freq=50):
    """
    Apply low-pass filter in the frequency domain using FFT.
    
    This removes high-frequency noise by zeroing out frequency components above the cutoff.
    Uses FFT to transform to frequency domain, applies cutoff, then transforms back with IFFT.
    
    Args:
        ax_list: X-acceleration values
        ay_list: Y-acceleration values
        az_list: Z-acceleration values
        fps: Sampling frequency in frames per second (default: 240)
        cutoff_freq: Cutoff frequency in Hz - frequencies above this are removed (default: 50)
    
    Returns:
        Filtered (ax, ay, az) lists
    """
    # Convert to numpy arrays
    ax = np.array(ax_list)
    ay = np.array(ay_list)
    az = np.array(az_list)
    
    n = len(ax)
    
    # Compute FFT for each component
    ax_fft = fft(ax)
    ay_fft = fft(ay)
    az_fft = fft(az)
    
    # Get frequency bins
    freqs = fftfreq(n, d=1/fps)  # d = time step = 1/fps
    
    # Create frequency-domain filter (zero out frequencies above cutoff)
    # Use absolute value since FFT produces both positive and negative frequencies
    filter_mask = np.abs(freqs) <= cutoff_freq
    
    # Apply filter in frequency domain
    ax_fft_filtered = ax_fft * filter_mask
    ay_fft_filtered = ay_fft * filter_mask
    az_fft_filtered = az_fft * filter_mask
    
    # Transform back to time domain
    ax_filtered = np.real(ifft(ax_fft_filtered))
    ay_filtered = np.real(ifft(ay_fft_filtered))
    az_filtered = np.real(ifft(az_fft_filtered))
    
    num_filtered_freqs = np.sum(~filter_mask)
    print(f"Applied frequency-domain low-pass filter: cutoff={cutoff_freq}Hz at {fps}fps")
    print(f"  Zeroed out {num_filtered_freqs} frequency components (out of {n} total)")
    
    return ax_filtered.tolist(), ay_filtered.tolist(), az_filtered.tolist()


def smooth_acceleration(ax_list, ay_list, az_list, window_length=11, polyorder=3):
    """
    Apply Savitzky-Golay filter to smooth acceleration data.
    
    The Savitzky-Golay filter smooths data by fitting successive sub-sets of 
    adjacent data points with a polynomial. This preserves peaks and signal 
    shape better than simple averaging.
    
    Args:
        ax_list: X-acceleration values
        ay_list: Y-acceleration values  
        az_list: Z-acceleration values
        window_length: Length of filter window (must be odd, larger = more smoothing)
                      Examples at different frame rates:
                      - At 30fps: window=11 ≈ 0.37s, window=21 ≈ 0.7s
                      - At 240fps: window=49 ≈ 0.2s, window=81 ≈ 0.34s
        polyorder: Order of polynomial fit (typically 2 or 3)
                  Default: 3 (cubic fit, good for acceleration)
    
    Returns:
        Smoothed (ax, ay, az) lists
    """
    # Convert to numpy arrays
    ax = np.array(ax_list)
    ay = np.array(ay_list)
    az = np.array(az_list)
    
    # Only apply filter if we have enough data points
    if len(ax) < window_length:
        print(f"Warning: Data length ({len(ax)}) < window_length ({window_length}), returning original data")
        return ax_list, ay_list, az_list
    
    # Apply Savitzky-Golay filter
    # This smooths while preserving peaks and overall signal shape
    ax_smooth = savgol_filter(ax, window_length, polyorder)
    ay_smooth = savgol_filter(ay, window_length, polyorder)
    az_smooth = savgol_filter(az, window_length, polyorder)
    
    print(f"Applied Savitzky-Golay smoothing: window={window_length}, polyorder={polyorder}")
    
    return ax_smooth.tolist(), ay_smooth.tolist(), az_smooth.tolist()


def export_to_csv(position_data, ax_list, ay_list, az_list, output_file,
                 ax_before_kalman=None, ay_before_kalman=None, az_before_kalman=None,
                 predicted_positions=None,
                 innovation_distances=None,
                 ax_raw=None, ay_raw=None, az_raw=None,
                 ax_filtered=None, ay_filtered=None, az_filtered=None,
                 ax_lowpass=None, ay_lowpass=None, az_lowpass=None):
    """
    Export position and acceleration data to CSV with intermediate processing stages.
    
    Args:
        position_data: List of [x, y, z] values
        ax_list, ay_list, az_list: Final acceleration values
        output_file: Path to output CSV file
        ax_before_kalman, ay_before_kalman, az_before_kalman: Acceleration before Kalman filter
        predicted_positions: List of [x, y, z] predicted positions from Kalman filter
        innovation_distances: List of Kalman filter innovation distances (pixels)
        ax_raw, ay_raw, az_raw: Raw acceleration (after Kalman, before any filters)
        ax_filtered, ay_filtered, az_filtered: After magnitude cutoff filter
        ax_lowpass, ay_lowpass, az_lowpass: After frequency-domain low-pass filter
    """
    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Build header dynamically based on what's available
        header = ['x', 'y', 'z']
        
        # Add predicted positions if Kalman was used
        if predicted_positions is not None:
            header.extend(['predicted_x', 'predicted_y', 'predicted_z'])
        
        # Add magnitude columns for each processing stage
        if ax_before_kalman is not None:
            header.append('accel_mag_before_kalman')
        
        # Add Kalman innovation distance if available
        if innovation_distances is not None:
            header.append('kalman_innovation_distance_px')
        
        if ax_raw is not None:
            header.append('accel_mag_raw')
        
        if ax_filtered is not None:
            header.append('accel_mag_after_cutoff')
        
        if ax_lowpass is not None:
            header.append('accel_mag_after_lowpass')
        
        # Always include final acceleration components and magnitude
        header.extend(['ax', 'ay', 'az', 'accel_magnitude'])
        
        writer.writerow(header)
        
        # Write data rows
        for i in range(len(position_data)):
            x, y, z = position_data[i]
            row = [x, y, z]
            
            # Add predicted positions if available
            if predicted_positions is not None:
                pred_x, pred_y, pred_z = predicted_positions[i]
                row.extend([pred_x, pred_y, pred_z])
            
            # Add before-Kalman acceleration magnitude if available
            if ax_before_kalman is not None:
                accel_mag_before_kalman = math.sqrt(ax_before_kalman[i]**2 + ay_before_kalman[i]**2 + az_before_kalman[i]**2)
                row.append(accel_mag_before_kalman)
            
            # Add Kalman innovation distance if available
            if innovation_distances is not None:
                row.append(innovation_distances[i])
            
            # Add raw acceleration magnitude if available (after Kalman, before other filters)
            if ax_raw is not None:
                accel_mag_raw = math.sqrt(ax_raw[i]**2 + ay_raw[i]**2 + az_raw[i]**2)
                row.append(accel_mag_raw)
            
            # Add filtered acceleration magnitude if available
            if ax_filtered is not None:
                accel_mag_filt = math.sqrt(ax_filtered[i]**2 + ay_filtered[i]**2 + az_filtered[i]**2)
                row.append(accel_mag_filt)
            
            # Add lowpass filtered magnitude if available
            if ax_lowpass is not None:
                accel_mag_lowpass = math.sqrt(ax_lowpass[i]**2 + ay_lowpass[i]**2 + az_lowpass[i]**2)
                row.append(accel_mag_lowpass)
            
            # Always add final acceleration components and magnitude
            ax, ay, az = ax_list[i], ay_list[i], az_list[i]
            accel_magnitude = math.sqrt(ax**2 + ay**2 + az**2)
            row.extend([ax, ay, az, accel_magnitude])
            
            writer.writerow(row)


def get_statistics(position_data, ax_list, ay_list, az_list):
    """Calculate and return statistics about the extracted and calculated data."""
    # Count valid entries
    valid_position_count = sum(1 for pos in position_data if not is_zero_padded(pos))
    valid_accel_count = sum(1 for i in range(len(ax_list)) 
                           if ax_list[i] != 0 or ay_list[i] != 0 or az_list[i] != 0)
    
    # Calculate acceleration magnitudes
    accel_mags = [math.sqrt(ax_list[i]**2 + ay_list[i]**2 + az_list[i]**2) 
                  for i in range(len(ax_list))]
    non_zero_mags = [m for m in accel_mags if m > 0]
    
    return {
        'total_frames': len(position_data),
        'valid_positions': valid_position_count,
        'valid_accelerations': valid_accel_count,
        'non_zero_mags': non_zero_mags
    }


def print_statistics(stats):
    """Print statistics dictionary."""
    print(f"\n=== Statistics ===")
    print(f"Total frames: {stats['total_frames']}")
    print(f"Valid position entries: {stats['valid_positions']} ({100*stats['valid_positions']/stats['total_frames']:.2f}%)")
    print(f"Zero-padded entries: {stats['total_frames'] - stats['valid_positions']}")
    print(f"\nValid acceleration entries: {stats['valid_accelerations']} ({100*stats['valid_accelerations']/stats['total_frames']:.2f}%)")
    print(f"Zero acceleration entries: {stats['total_frames'] - stats['valid_accelerations']}")
    
    if stats['non_zero_mags']:
        print(f"\nAcceleration magnitude (non-zero values):")
        print(f"  Min: {min(stats['non_zero_mags']):.2f}")
        print(f"  Max: {max(stats['non_zero_mags']):.2f}")
        print(f"  Mean: {sum(stats['non_zero_mags'])/len(stats['non_zero_mags']):.2f}")
        print(f"  Median: {sorted(stats['non_zero_mags'])[len(stats['non_zero_mags'])//2]:.2f}")


def process_file(input_json, output_csv, row_index=0, column_index=15, 
                 smooth=True, window_length=11, polyorder=3, 
                 filter_threshold=None, lowpass_freq=None, fps=240,
                 use_kalman=False, kalman_process_noise=1.0, 
                 kalman_measurement_noise=10.0, kalman_gate_threshold=100.0):
    """
    High-level function to process a single JSON file.
    
    Extracts bodyparts data, calculates accelerations, and exports to CSV.
    
    Args:
        input_json: Path to input DeepLabCut JSON file
        output_csv: Path to output CSV file
        row_index: Which instance/row to extract (default: 0)
        column_index: Which keypoint/column to extract (default: 15)
        smooth: Apply Savitzky-Golay smoothing (default: True)
        window_length: Window size for smoothing (must be odd, default: 11)
        polyorder: Polynomial order for smoothing (default: 3)
        filter_threshold: If set, filter acceleration magnitudes above this value (default: None)
                         Note: Applied FIRST (on accelerations) before other filters
        lowpass_freq: If set, apply frequency-domain low-pass filter at this cutoff (Hz) (default: None)
                     Note: Applied AFTER magnitude filter but BEFORE Savitzky-Golay smoothing
        fps: Sampling frequency in frames per second (default: 240)
             Used for frequency-domain filtering
        use_kalman: Apply Kalman filter to positions before acceleration calculation (default: False)
        kalman_process_noise: Kalman process noise covariance (default: 1.0)
        kalman_measurement_noise: Kalman measurement noise covariance (default: 10.0)
        kalman_gate_threshold: Kalman innovation gating threshold in pixels (default: 100.0)
    
    Returns:
        Dictionary with statistics about the processing
    """
    # STEP 0: Extract bodyparts data
    position_data = extract_bodyparts_data(input_json, row_index, column_index)
    
    # Calculate accelerations BEFORE Kalman filter for comparison
    ax_before_kalman, ay_before_kalman, az_before_kalman = calculate_accelerations(position_data)
    
    # STEP 0.5: Apply Kalman filter to positions if enabled (before acceleration calculation)
    kalman_stats = None
    innovation_distances = None
    predicted_positions = None
    if use_kalman:
        position_data, kalman_stats, innovation_distances, predicted_positions = apply_kalman_filter(
            position_data,
            process_noise=kalman_process_noise,
            measurement_noise=kalman_measurement_noise,
            gate_threshold=kalman_gate_threshold,
            dt=1.0
        )
        print(f"Kalman filter: accepted={kalman_stats['accepted']}, "
              f"rejected={kalman_stats['rejected']} "
              f"({kalman_stats['rejection_rate']*100:.1f}% rejection rate)")
    
    # STEP 1: Calculate accelerations (from Kalman-filtered or original positions)
    ax_list, ay_list, az_list = calculate_accelerations(position_data)
    
    # Save raw acceleration (after Kalman if enabled, before any acceleration filters)
    ax_raw, ay_raw, az_raw = ax_list.copy(), ay_list.copy(), az_list.copy()
    
    # STEP 2: Apply hard threshold filter if specified (removes extreme outliers)
    ax_filtered, ay_filtered, az_filtered = None, None, None
    if filter_threshold is not None:
        ax_list, ay_list, az_list = filter_accel_magnitudes(
            ax_list, ay_list, az_list, threshold=filter_threshold
        )
        ax_filtered, ay_filtered, az_filtered = ax_list.copy(), ay_list.copy(), az_list.copy()
    
    # STEP 3: Apply frequency-domain low-pass filter if specified (removes high-frequency noise)
    ax_lowpass, ay_lowpass, az_lowpass = None, None, None
    if lowpass_freq is not None:
        ax_list, ay_list, az_list = lowpass_filter_frequency_domain(
            ax_list, ay_list, az_list, fps=fps, cutoff_freq=lowpass_freq
        )
        ax_lowpass, ay_lowpass, az_lowpass = ax_list.copy(), ay_list.copy(), az_list.copy()
    
    # STEP 4: Apply Savitzky-Golay smoothing if enabled (preserves peaks while smoothing)
    if smooth:
        ax_list, ay_list, az_list = smooth_acceleration(
            ax_list, ay_list, az_list, 
            window_length=window_length, 
            polyorder=polyorder
        )
    
    # Export to CSV with all intermediate stages
    export_to_csv(position_data, ax_list, ay_list, az_list, output_csv,
                 ax_before_kalman=ax_before_kalman, ay_before_kalman=ay_before_kalman, az_before_kalman=az_before_kalman,
                 predicted_positions=predicted_positions,
                 innovation_distances=innovation_distances,
                 ax_raw=ax_raw, ay_raw=ay_raw, az_raw=az_raw,
                 ax_filtered=ax_filtered, ay_filtered=ay_filtered, az_filtered=az_filtered,
                 ax_lowpass=ax_lowpass, ay_lowpass=ay_lowpass, az_lowpass=az_lowpass)
    
    # Get statistics
    stats = get_statistics(position_data, ax_list, ay_list, az_list)
    
    # Add Kalman filter stats if used
    if kalman_stats:
        stats['kalman'] = kalman_stats
    
    return stats


def main():
    parser = argparse.ArgumentParser(
        description='Extract bodyparts data and calculate acceleration from DeepLabCut JSON'
    )
    parser.add_argument('input_json', help='Path to DeepLabCut JSON file')
    parser.add_argument('output_csv', help='Path to output CSV file')
    parser.add_argument('--row', type=int, default=0, 
                       help='Row index to extract (default: 0)')
    parser.add_argument('--column', type=int, default=15,
                       help='Column index to extract (default: 15)')
    parser.add_argument('--no-smooth', action='store_true',
                       help='Disable Savitzky-Golay smoothing (enabled by default)')
    parser.add_argument('--window', type=int, default=11,
                       help='Smoothing window length, must be odd (default: 11)')
    parser.add_argument('--polyorder', type=int, default=3,
                       help='Polynomial order for smoothing (default: 3)')
    parser.add_argument('--filter', type=float, default=None,
                       help='Filter acceleration magnitudes above this threshold (default: None)')
    parser.add_argument('--lowpass', type=float, default=None,
                       help='Apply frequency-domain low-pass filter at this cutoff frequency in Hz (default: None)')
    parser.add_argument('--fps', type=float, default=240,
                       help='Sampling frequency in frames per second (default: 240)')
    parser.add_argument('--kalman', action='store_true',
                       help='Apply Kalman filter to positions before acceleration calculation (default: disabled)')
    parser.add_argument('--kalman-process-noise', type=float, default=1.0,
                       help='Kalman process noise covariance (default: 1.0)')
    parser.add_argument('--kalman-measurement-noise', type=float, default=10.0,
                       help='Kalman measurement noise covariance (default: 10.0)')
    parser.add_argument('--kalman-gate', type=float, default=100.0,
                       help='Kalman innovation gating threshold in pixels (default: 100.0)')
    parser.add_argument('--quiet', action='store_true',
                       help='Suppress statistics output')
    
    args = parser.parse_args()
    
    # Process the file using the high-level function
    if not args.quiet:
        print(f"Extracting bodyparts[{args.row}][{args.column}] from {args.input_json}...")
        if args.kalman:
            print(f"Will apply Kalman filter to positions: "
                  f"process_noise={args.kalman_process_noise}, "
                  f"measurement_noise={args.kalman_measurement_noise}, "
                  f"gate_threshold={args.kalman_gate}")
        if args.filter is not None:
            print(f"Will filter acceleration magnitudes > {args.filter}")
        if args.lowpass is not None:
            print(f"Will apply frequency-domain low-pass filter at {args.lowpass}Hz (fps={args.fps})")
        if not args.no_smooth:
            print(f"Will apply Savitzky-Golay smoothing: window={args.window}, polyorder={args.polyorder}")
    
    stats = process_file(
        args.input_json, args.output_csv, 
        args.row, args.column,
        smooth=not args.no_smooth,
        window_length=args.window,
        polyorder=args.polyorder,
        filter_threshold=args.filter,
        lowpass_freq=args.lowpass,
        fps=args.fps,
        use_kalman=args.kalman,
        kalman_process_noise=args.kalman_process_noise,
        kalman_measurement_noise=args.kalman_measurement_noise,
        kalman_gate_threshold=args.kalman_gate
    )
    
    # Print statistics
    if not args.quiet:
        print_statistics(stats)
        print(f"\n✓ Successfully created {args.output_csv}")


if __name__ == '__main__':
    main()

