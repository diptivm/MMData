Expanding anchor-based alignment (using an agent + VLM) to other obstacles

For each obstacle we create a "find obstacle anchor frames" md file with instructions for finding visual anchor frames and references to example images. We separately instruct the agent to find the desired IMU point using a reusable numerical script. These video and IMU anchor features can be simply subtracted to find an offset between the video and IMU stream.

<details>
<summary>All Obstacles</summary>

# All Obstacles

## IMU Preprocessing

IMU preprocessing steps are the same as those for the MMData tool:
- Raw acceleration and gyro magnitude are z-scored.
- Filtered acceleration and gyro magnitude have a 5Hz low-pass filter.
- Filtered pressure has a 2Hz low-pass filter, and is then scaled to be in the same range as raw acceleration.
- If `prefer_trimmed` is true and a `_trimmed.csv` file is present and not corrupted, preprocessing is performed on the `_trimmed.csv` path. Else, the fallback is the full `_cleaned.csv`.

- <span style="color:#800000;">[DVM]</span> Double check performance across all obstacles; check equivalent of "unseen test" set because some degree of "train"/"validation" was done on 4 dogs (`Arya/Tigger/Sass/Vivi/Zazu`).

</details>

<details>
<summary>Aframe</summary>

# Aframe

Uses the dog's jump over the apex as the anchor.

## Visual Anchor

Dog midair jumping over the Aframe.

## IMU Anchor

Lowest pressure dip, OR IMU dip that is in between two large peaks.

### IMU Method

- Works on filtered accel magnitude.
- Finds all peaks above a height threshold (`0.5 * std`), separated by at least `0.3 * fs` counts, and with prominence at least `0.3 * std`.
- Finds the two biggest of these peaks, and then the minimum within the valley between these two peaks.
- <span style="color:#800000;">[DVM]</span> Two biggest peaks may be on one side of the Aframe apex. Check if the peak-finding parameters make sense.

## Example Input Set

Single image of Arya over apex, with IMU in the same screenshot.

<details>
<summary>Example input set used for Aframe (Arya)</summary>

![Arya right before jump over apex](../Examples/Examples-Aframe/Right%20before%20small%20jump%20over%20Aframe%20apex.png)
![Arya in jump over apex](../Examples/Examples-Aframe/In%20Jump%20over%20Aframe%20apex.png)
![Arya first contact on downslope](../Examples/Examples-Aframe/First%20contact%20on%20downslope%20after%20jump%20over%20apex.png)

</details>

## Performance

### Performance on Visual Anchor

Model was able to find matching frame numbers for all dogs jumping over the apex, though it was better for some dogs than others (ex. Goose).

### Performance on IMU Point

Finding the minimum of the pressure reading (since it's the maximum height) - good  
Finding the dip in the IMU stream that sits in between the largest peaks - needs inspection

### Final Performance on Offset wrt Ground Truth

`Sass, Tigger, Vivi, Zazu`

</details>

<details>
<summary>Jump</summary>

# Jump

Uses the dog's jump over the bar as the anchor region.

## Visual Anchor

`launch`, `midair`, `first ground contact`, `four legs drawn in after jump`

## IMU Anchor

Last peak before the trough, trough minimum, first rising point after the trough, first peak after the trough.

### IMU Method

- Averages `jump_signal = accel and gyro` since they share a trough-peak structure.
- Finds all peaks separated by a minimum `peak_distance` and above a minimum prominence.
- Finds all `trough_regions` where the signal is below a low threshold and the region length is at least `min_trough_len`.
- Finds the best candidate trough by ranking trough regions in order of: trough mean lowest, trough width highest, flank height highest.
- Reports `launch_idx` and `gathered_idx` as the first peak before and first peak after the best trough.
- Reports `midair_idx` as `argmin` of the signal in the best trough region, and `first_contact_idx` as `argmin` of the region between `trough_end` and `gathered_idx`.
- <span style="color:#800000;">[DVM]</span> Check tuning of `peak_distance`, prominence, `low_threshold`, and `min_trough_len`. Check weighting method. Check if `midair_idx` should be a range instead of a point.

## Example Input Set

Arya, Goose, Izzy, and Tigger jump images, with IMU plots showing the matched point.

<details>
<summary>Example input set used for Jump (Arya)</summary>

![Arya jump launch](../Examples/Examples%20-%20Jump/Arya_at%20launch%20of%20jump.png)
![Arya jump midair](../Examples/Examples%20-%20Jump/Arya_midair%20in%20jump.png)
![Arya jump first contact](../Examples/Examples%20-%20Jump/Arya_first%20contact%20with%20ground%20after%20jump.png)
![Arya jump gathered](../Examples/Examples%20-%20Jump/Arya_four%20legs%20drawn%20in%20after%20jump.png)

</details>

## Performance

### Performance on Visual Anchor

Model was able to find the 4 jump frame anchors across dogs, but repeated correction was needed. Common failure modes were choosing `launch` from an earlier stride, choosing `midair` while the dog was still rising, and choosing the 2 landing-side anchors too early.

Two successive corrections improved performance:
1. `launch` has to be to the right side of the obstacle and cannot be followed by another stride.
2. `midair` should be approximately right above the obstacle, with the body horizontal.
3. `first ground contact` and `gathered` should be on the left side of the obstacle, and the dog's body should be facing downward at first ground contact.

### Performance on IMU Point

Finding the broad trough corresponding to the jump interval - good  
Finding the last peak before the trough and first peak after the trough - good  
Finding the trough minimum for `midair` - usable but lower-confidence  
Finding the first rising point after the trough for `first ground contact` - usable but more sensitive than the flanking peaks

### Final Performance on Offset wrt Ground Truth

`Sass, Tigger, Vivi, Zazu`

</details>

<details>
<summary>Teeter</summary>

# Teeter

Uses the dog's post-tilt exit from the teeter as the anchor region.

## Visual Anchor

Small dogs use `about to jump off`, `stepped off`, `hind legs leave teeter`.  
Large dogs use `lowest point after tilt`.

## IMU Anchor

Small dogs use left base, peak, and right base of the first post-low-acceleration peak.  
Large dogs use the pressure-rise plateau after the sharp dip-and-rise pattern.

- <span style="color:#800000;">[DVM]</span> Double check visual-IMU anchor correspondence for small dogs.

### IMU Method

Small dogs:
- Find a prolonged low-acceleration interval.
- Find the first clear acceleration peak after that interval.
- Use the left base, peak, and right base of that first post-low peak.

Large dogs:
- Use the filtered pressure signal.
- Find the sharpest pressure dip-and-rise pattern corresponding to teeter ascent, tilt, and descent.
- Use the point on the post-dip rise where the pressure stops increasing further and plateaus or begins to fall slightly.

## Example Input Set

Arya, Delta, Izzy, and large-dog lowest-point examples.

<details>
<summary>Example input set used for Teeter (Arya)</summary>

![Arya teeter 1](../Examples/Examples%20-%20Teeter/Arya-1%20-%20Dog%20reached%20highest%20point%20on%20teeter,%20just%20before%20teeter%20tilt.png)
![Arya teeter 2](../Examples/Examples%20-%20Teeter/Arya-2-Dog%20on%20horizontal%20teeter.png)
![Arya teeter 3](../Examples/Examples%20-%20Teeter/Arya-3-Teeter%20finished%20tilting,%20dog%20facing%20downwards.png)
![Arya teeter 4](../Examples/Examples%20-%20Teeter/Arya-4-Dog%20about%20to%20jump%20off%20teeter.png)
![Arya teeter 5](../Examples/Examples%20-%20Teeter/Arya-5-Dog%20stepped%20off%20teeter.png)
![Arya teeter 6](../Examples/Examples%20-%20Teeter/Arya-6-Hind%20legs%20leave%20teeter.png)

</details>

## Performance

### Performance on Visual Anchor

Small-dog teeter anchors required repeated correction because early jump-off-looking poses were often false starts. Large-dog visual anchors were more stable once reduced to a single `lowest point after tilt` frame.

### Performance on IMU Point

Small dogs: first post-low acceleration peak structure is usable for the 3 jump-off anchors.  
Large dogs: pressure-based dip-and-rise detection is the more stable representation of post-tilt behavior.

### Final Performance on Offset wrt Ground Truth

`Sass, Tigger, Vivi, Zazu`

</details>

<details>
<summary>Flat / Tunnel</summary>

# Flat / Tunnel

Uses the dog's first onset of directed forward locomotion as the anchor.

## Visual Anchor

First frame where the dog begins a committed stride toward the obstacle (leftward). Not the handler's lead-out, not weight shifts.

## IMU Anchor

First acceleration peak corresponding to the dog's initial movement burst (`trim_start_time` from the IMU stream).

## Example Input Set

<details>
<summary>Example input set used for Flat (Arya)</summary>

![Arya flat stationary](../Examples/Examples%20-%20Flat/Arya_stationary.png)
![Arya flat starting stride](../Examples/Examples%20-%20Flat/Arya_starting%20stride.png)

</details>

<details>
<summary>Example input set used for Tunnel (Arya)</summary>

![Arya tunnel stationary](../Examples/Examples%20-%20Tunnel/Arya_stationary.png)
![Arya tunnel first leap](../Examples/Examples%20-%20Tunnel/Arya_first%20leap.png)

</details>

## Performance

### Flat-Specific Notes

- Video is `2560x720` panoramic (dual-lens stitched) at `240fps`.
- Dog starts at far right (`x > 2520`, often off-screen).
- The "between" crop zone (`x=2350-2520`) between the slalom pole and right edge is used to detect when the dog enters from the right.
- Handler often does a long lead-out while the dog holds sit-stay.
- Onset is when the dog breaks its stay, not when the handler moves.
- Some reps are together-starts where handler and dog begin simultaneously.

### Tunnel-Specific Notes

- Video is `1280x720` at `240fps`.
- Dog starts stationary, then launches toward the tunnel entrance.
- The anchor is the frame at the peak of the dog's first leap.
- False starts exist in some reps such as `Zazu_Tunnel_1`; the correct onset is the successful second start.

### Performance on Visual Anchor

Model found onset frames for `141/143` flat reps and `67/67` tunnel reps. Two flat reps (`Derby_Flat_3`, `Raina_Flat_6`) had no video. Most flat reps were found at `+/-24`-frame resolution from coarse crop scans; a subset were confirmed at per-frame resolution. Tunnel reps were found using coarse-to-fine visual scans.

### Performance on IMU Point

Flat: the `trim_start_time_s` from `imu_trim_times.csv` was used directly. `Offset = trim_start_time_s x 1000 - onset_frame / 240 x 1000.`  
Tunnel: same formula applied.

### Final Performance on Offset vs Ground Truth

Flat (`n=24`, Sass/Tigger/Vivi/Zazu): median error `-107ms`, std `878ms`. Tigger had the tightest errors (`-4` to `-251ms`). Sass was systematically early (`-284` to `-647ms`). Two large outliers in Zazu (`+2516ms`, `+1963ms`) and Vivi (`+2208ms`) likely reflect different reference points or incorrect onset detection for those specific reps.  
Tunnel (`n=12`, Sass/Vivi/Zazu): median error `-163ms`, std `264ms`. Range `-489` to `+647ms`. More consistent than flat due to clearer visual onset.

</details>
