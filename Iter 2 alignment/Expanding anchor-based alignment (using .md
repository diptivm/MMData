Expanding anchor-based alignment (using an agent + VLM) to other obstacles

For each obstacle we create a "find obstacle anchor frames" md file with instructions for finding visual anchor frames and references to example images. We separately instruct the agent to find the desired IMU point using a reusable numerical script. These video and IMU anchor features can be simply subtracted to find an offset between the video and IMU stream.

<details>
<summary>Aframe</summary>

Uses the dog's jump over the apex as the "anchor".

Visual anchor: Dog midair jumping over the Aframe  
IMU anchor: lowest pressure dip, OR smallest IMU peak that is in between two large peaks  
Examples: Single image of Arya over apex, with IMU in same screenshot.

<details>
<summary>Example input set used for Aframe (Arya)</summary>

![Arya right before jump over apex](../Examples/Examples-Aframe/Right%20before%20small%20jump%20over%20Aframe%20apex.png)
![Arya in jump over apex](../Examples/Examples-Aframe/In%20Jump%20over%20Aframe%20apex.png)
![Arya first contact on downslope](../Examples/Examples-Aframe/First%20contact%20on%20downslope%20after%20jump%20over%20apex.png)

</details>

Performance on visual anchor:  
Model was able to find matching frame numbers for all dogs jumping over the apex, though it was better for some dogs than others (ex. Goose).

Performance on IMU point:  
Finding the minimum of the pressure reading (since it's the maximum height) - good  
Finding the smallest peak in the IMU stream that sits in between the largest peaks - needs inspection

Final performance on offset wrt ground truth (Sass, Tigger, Vivi, Zazu):

</details>

<details>
<summary>Jump</summary>

Uses the dog's jump over the bar as the anchor region.

Visual anchors: `launch`, `midair`, `first ground contact`, `four legs drawn in after jump`  
IMU anchors: last peak before the trough, trough minimum, first rising point after the trough, first peak after the trough  
Examples: Arya, Goose, Izzy, and Tigger jump images, with IMU plots showing the matched point.

<details>
<summary>Example input set used for Jump (Arya)</summary>

![Arya jump launch](../Examples/Examples%20-%20Jump/Arya_at%20launch%20of%20jump.png)
![Arya jump midair](../Examples/Examples%20-%20Jump/Arya_midair%20in%20jump.png)
![Arya jump first contact](../Examples/Examples%20-%20Jump/Arya_first%20contact%20with%20ground%20after%20jump.png)
![Arya jump gathered](../Examples/Examples%20-%20Jump/Arya_four%20legs%20drawn%20in%20after%20jump.png)

</details>

Performance on visual anchors:  
Model was able to find the 4 jump frame anchors across dogs, but repeated correction was needed. Common failure modes were choosing `launch` from an earlier stride, choosing `midair` while the dog was still rising, and choosing the 2 landing-side anchors too early.

Performance on IMU point:  
Finding the broad trough corresponding to the jump interval - good  
Finding the last peak before the trough and first peak after the trough - good  
Finding the trough minimum for `midair` - usable but lower-confidence  
Finding the first rising point after the trough for `first ground contact` - usable but more sensitive than the flanking peaks

Final performance on offset wrt ground truth (Sass, Tigger, Vivi, Zazu):

</details>

<details>
<summary>Teeter</summary>

Uses the dog's post-tilt exit from the teeter as the anchor region.

Visual anchors: small dogs use `about to jump off`, `stepped off`, `hind legs leave teeter`; large dogs use `lowest point after tilt`  
IMU anchors: small dogs use left base, peak, and right base of the first post-low-acceleration peak; large dogs use the pressure-rise plateau after the sharp dip-and-rise pattern  
Examples: Arya, Delta, Izzy, and large-dog lowest-point examples.

<details>
<summary>Example input set used for Teeter (Arya)</summary>

![Arya teeter 1](../Examples/Examples%20-%20Teeter/Arya-1%20-%20Dog%20reached%20highest%20point%20on%20teeter,%20just%20before%20teeter%20tilt.png)
![Arya teeter 2](../Examples/Examples%20-%20Teeter/Arya-2-Dog%20on%20horizontal%20teeter.png)
![Arya teeter 3](../Examples/Examples%20-%20Teeter/Arya-3-Teeter%20finished%20tilting,%20dog%20facing%20downwards.png)
![Arya teeter 4](../Examples/Examples%20-%20Teeter/Arya-4-Dog%20about%20to%20jump%20off%20teeter.png)
![Arya teeter 5](../Examples/Examples%20-%20Teeter/Arya-5-Dog%20stepped%20off%20teeter.png)
![Arya teeter 6](../Examples/Examples%20-%20Teeter/Arya-6-Hind%20legs%20leave%20teeter.png)

</details>

</details>

<details>
<summary>Flat / Tunnel</summary>

Uses the dog's first onset of directed forward locomotion as the anchor.

Visual anchor: First frame where the dog begins a committed stride toward the obstacle (leftward). Not the handler's lead-out, not weight shifts.  
IMU anchor: First acceleration peak corresponding to the dog's initial movement burst (trim_start_time from the IMU stream).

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

Flat-specific notes:
- Video is 2560x720 panoramic (dual-lens stitched) at 240fps. Dog starts at far right (x > 2520, often off-screen). The "between" crop zone (x=2350-2520) between the slalom pole and right edge is used to detect when the dog enters from the right.
- Handler often does a long lead-out (walking left past slalom pole while dog holds sit-stay). Onset is when the DOG breaks its stay, not when the handler moves.
- Some reps are "together-starts" where handler and dog begin simultaneously.

Tunnel-specific notes:
- Video is 1280x720 at 240fps. Dog starts stationary, then launches toward the tunnel entrance.
- The anchor is the frame at the peak of the dog's first leap (first airborne moment during the initial stride).
- False starts exist in some reps (ex. `Zazu_Tunnel_1`) where the dog moves but returns; the correct onset is the successful second start.

Performance on visual anchor:  
Model found onset frames for 141/143 flat reps and 67/67 tunnel reps. Two flat reps (`Derby_Flat_3`, `Raina_Flat_6`) had no video. Most flat reps were found at +/-24-frame resolution from coarse crop scans; a subset were confirmed at per-frame resolution. Tunnel reps were found using coarse-to-fine visual scans.

Performance on IMU point:  
Flat: The `trim_start_time_s` from `imu_trim_times.csv` was used directly. `Offset = trim_start_time_s x 1000 - onset_frame / 240 x 1000.`  
Tunnel: Same formula applied.

Final performance on offset vs ground truth:  
Flat (`n=24`, Sass/Tigger/Vivi/Zazu): median error `-107ms`, std `878ms`. Tigger had the tightest errors (`-4` to `-251ms`). Sass was systematically early (`-284` to `-647ms`). Two large outliers in Zazu (`+2516ms`, `+1963ms`) and Vivi (`+2208ms`) likely reflect different reference points or incorrect onset detection for those specific reps.  
Tunnel (`n=12`, Sass/Vivi/Zazu): median error `-163ms`, std `264ms`. Range `-489` to `+647ms`. More consistent than flat due to clearer visual onset (dog goes from stationary to airborne).

</details>
