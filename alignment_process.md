# Video-to-IMU Alignment Process

## Summary of Results

| Data Pair      | Best Offset (ms) | Confidence | Key Anchor Point                                   |
|----------------|-------------------|------------|-----------------------------------------------------|
| Arya_Aframe_2  | +2500             | High       | Jump-on peak at IMU 7.08s ↔ video 4576ms            |
| Arya_Aframe_3  | +1200             | High       | Jump-on peak at IMU 4.99s ↔ video 3791ms            |
| Arya_Aframe_4  | +4200             | High       | Jump-on peak at IMU 8.10s ↔ video 3901ms            |

The offset is defined as: `IMU_time = video_time + offset`. A positive offset means the IMU recording started before the video.

---

## Steps Taken

### 1. Built headless screenshot tooling

Added `capture_sync_screenshot()` and `batch_screenshots()` to `MMData.py` so that composite video+IMU screenshots could be generated programmatically without launching the GUI. This was essential for iterating over many offset candidates quickly.

### 2. Explored video timelines

For each of the three data pairs (`Arya_Aframe_2`, `Arya_Aframe_3`, `Arya_Aframe_4`), generated screenshots at evenly-spaced seek positions (500ms, 1500ms, 2500ms, ...) with offset=0 to map out what happens in each video — identifying when the dog appears, approaches the aframe, jumps on, crosses the apex, and jumps off.

### 3. Explored IMU signatures

Generated wide-window IMU plots for each pair to see the full accelerometer and gyroscope signal shape, identifying the characteristic aframe "peak-dip-peak" pattern (large peak for jump-on, near-zero dip for apex jump, large peak for jump-off).

### 4. Coarse offset sweep

For each pair, estimated an initial offset range based on rough video-vs-IMU timing:
- Aframe_2: swept +500ms to +3500ms in 500ms steps
- Aframe_3: swept -1000ms to +2000ms in 500ms steps
- Aframe_4: swept +2500ms to +5500ms in 500ms steps

### 5. Fine offset sweep and multi-point verification

Narrowed the offset range and tested at finer granularity (250ms steps). For each candidate offset, checked alignment at multiple video moments — approach strides, jump-on, on-aframe, apex zone, jump-off — to confirm the offset produces consistent matches across the entire aframe sequence, not just a single anchor point.

### 6. Peak-matching verification

Used `scipy.signal.find_peaks` to programmatically identify all prominent peaks and dips in the IMU data. Mapped the biggest peak (corresponding to jump-on) back to video time at each candidate offset, and checked whether the video frame at that time showed the expected dog pose (rear legs thrusting off ground at base of aframe).

---

## Problems Faced and Solutions

### Problem 1: Small video thumbnails made visual inspection difficult

The composite screenshots use a side-by-side layout where the video frame is relatively small. Fine details of the dog's pose (e.g. rear legs vs front legs on ground) were hard to distinguish.

**Solution:** Generated additional screenshots at finer video time intervals (200ms steps) with a fixed offset to map the video timeline precisely. Also used wider IMU time windows to see more context.

### Problem 2: Multiple candidate peak-dip-peak patterns in IMU data

Some IMU recordings had multiple sequences of activity (approach running, aframe, post-aframe running), making it ambiguous which peak cluster was the actual aframe.

**Solution:** Used multi-point verification — checked that the offset produced consistent matches not just at the jump-on peak but also at approach strides (rhythmic peaks from gallop) and the apex zone (near-zero dip). The aframe's distinctive "peak → dip → peak" pattern is unique compared to normal running strides.

### Problem 3: Approach stride peaks are similar to each other

During the gallop approach, stride peaks repeat at regular intervals (~250ms), so matching a single stride peak to a video frame could be off by one stride cycle.

**Solution:** Anchored primarily on the strongest, most distinctive feature — the jump-on peak (largest peak in the sequence) and the apex dip (near-zero reading during the brief airborne phase over the apex). These are unambiguous events. Then cross-verified with stride patterns.

---

## Algorithm (High-Level Pseudo-Code)

```
ALIGN_VIDEO_TO_IMU(video_path, csv_path, obstacle_type):

    # --- Phase 1: Data Exploration ---
    video_duration = get_video_duration(video_path)
    imu_data = load_and_filter_imu(csv_path, lowpass_cutoff=5Hz)

    # Sample video frames at regular intervals to map the timeline
    for seek_ms in range(0, video_duration, 500ms):
        frame = extract_frame(video_path, seek_ms)
        # Identify key events: dog appears, approaches obstacle, interacts, departs

    # --- Phase 2: IMU Landmark Detection ---
    peaks = find_peaks(imu_data.accel_magnitude, min_height=0.3)
    dips = find_dips(imu_data.accel_magnitude)

    # Identify obstacle-specific signature
    if obstacle_type == "aframe":
        # Look for: big_peak (jump-on) → dip (apex) → big_peak (jump-off)
        aframe_pattern = find_peak_dip_peak_pattern(peaks, dips)
        imu_anchor_time = aframe_pattern.jump_on_peak_time

    # --- Phase 3: Coarse Offset Sweep ---
    # Estimate offset range from rough timing comparison
    estimated_offset = imu_activity_start - video_action_start
    coarse_range = (estimated_offset - 2000ms, estimated_offset + 2000ms)

    for offset in range(coarse_range, step=500ms):
        for seek_ms in key_video_moments:
            screenshot = render_composite(video_path, imu_data, seek_ms, offset)
            # Visual check: does dog pose match IMU signal at cursor?

    # --- Phase 4: Fine Offset Sweep ---
    # Narrow range based on coarse results
    fine_range = (best_coarse_offset - 500ms, best_coarse_offset + 500ms)

    for offset in range(fine_range, step=250ms):
        # Multi-point verification at 3+ key moments
        score = 0
        for (video_event_ms, expected_imu_feature) in anchor_points:
            imu_time = (video_event_ms + offset) / 1000
            if imu_feature_at(imu_time) matches expected_imu_feature:
                score += 1
        if score > best_score:
            best_offset = offset

    # --- Phase 5: Cross-Verification ---
    # Verify best offset against ALL heuristics:
    #   - Jump-on video frame → biggest IMU peak
    #   - Apex jump video frame → near-zero IMU dip
    #   - Approach strides → rhythmic IMU peaks with matching interval
    #   - Jump-off video frame → second biggest IMU peak

    return best_offset
```

---

## Files Created / Edited

### Edited Files

| File | Changes |
|------|---------|
| `MMData.py` | Added `capture_sync_screenshot()` — headless function to render composite video+IMU screenshots. Added `batch_screenshots()` — convenience wrapper to generate screenshots for multiple (seek, offset) pairs. Also added an offset value label to the GUI. |
| `heuristics.md` | Expanded with detailed general stride heuristics (rear leg thrust → peak base, front leg contact → deceleration) and aframe-specific heuristics with references to example images for each phase of the aframe obstacle. |

### New Directories

| Directory | Purpose |
|-----------|---------|
| `Examples/Examples-Aframe/` | Reference screenshots of known-good alignment for the aframe obstacle, showing each phase (jump-on, apex, jump-off) with the correct IMU cursor position. Used as ground truth for heuristic development. |
| `Examples/Examples-General/` | Reference screenshots of known-good alignment for general dog galloping motion, showing stride phases (rear thrust, airborne, front contact) matched to IMU peaks. |
| `Arya Aframe/` | Raw data directory containing three subfolders (`Arya_Aframe_2`, `Arya_Aframe_3`, `Arya_Aframe_4`), each with a video (.MOV) and IMU CSV pair for one aframe repetition. |
| `alignment_screenshots/` | All intermediate and final composite screenshots generated during the offset search process. Organized in subfolders by data pair and search phase (explore, coarse, fine, verify). |
| `test_screenshots/` | Initial test output from the `batch_screenshots()` function, verifying the tool works correctly before running the full alignment process. |
