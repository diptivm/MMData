# Aframe validation run 1 — APEX anchor only, no phased alignment

This run was done before the full FIXED → RELATIVE → STRIDE phased protocol was executed. It records the result of using **only** the APEX anchor with the numerical aligner script (+ a numerical Amag-min refinement), with no visual verification of the other anchors.

## Method

For each rep-2 video, the following procedure was applied:

1. Scanned the video visually to locate the APEX frame (using the `find_anchor_frames_aframe.md` rule: dog body horizontal, body-center over the aframe peak).
2. Ran `aframe_aligner.AframeAligner.align()` on the trimmed IMU with that APEX frame. The aligner returns `dip_time_s`, which is the deepest pressure-min local minimum (subject to a low-accel gate) in the trimmed window, expressed in full-IMU seconds.
3. **Numerical Amag-snap refinement** (not visual): searched `Amag_F` in a ±0.3 s window around the script's pressure-min index and relocated the candidate apex IMU index to the local minimum of `Amag_F`. Recomputed the offset as `snapped_dip_ms − apex_video_ms`.
4. Skipped the RELATIVE and STRIDE alignment phases entirely (JUMPON, JUMPOFF, FIRST-STRIDE, LAST-STRIDE were never picked or mapped to IMU).

## Visual verification performed

| Rep            | Storyboard saved at script offset? | Storyboard saved at snapped offset? | Storyboard viewed (human check)? | Any iteration based on visual check? |
| -------------- | ---------------------------------- | ----------------------------------- | -------------------------------- | ------------------------------------ |
| Arya_Aframe_2  | no                                 | yes (`Arya_Aframe_2_v1.png`)        | yes, one look                    | no                                   |
| Sass_Aframe_2  | no                                 | no                                  | no                               | no                                   |
| Vivi_Aframe_2  | no                                 | no                                  | no                               | no                                   |
| Zazu_Aframe_2  | no                                 | no                                  | no                               | no                                   |

Only Arya had a single storyboard rendered and looked at, and no iteration was done on it. For Sass/Vivi/Zazu the final offset was the script's numerical output after Amag-snap, with no visual confirmation at all.

## Results

All times are in milliseconds unless noted.

| Rep            | APEX video frame | APEX video time (ms) | Script pressure-min dip (full s) | Script offset | Amag-snapped dip (full s) | Amag-snapped offset | Trim start (s) |
| -------------- | ----------------: | --------------------: | --------------------------------: | --------------: | --------------------------: | --------------------: | --------------: |
| Arya_Aframe_2  | 1210              | 5041.7                | 7.929                             | +2887           | 8.147                     | **+3106**             | 5.732           |
| Sass_Aframe_2  | 1700              | 7083.3                | ~19.71                            | +12628          | 19.775                    | **+12692**            | 15.543          |
| Vivi_Aframe_2  | 1240              | 5166.7                | ~10.39                            | +5220           | 10.341                    | **+5174**             | 8.373           |
| Zazu_Aframe_2  | 3198              | 13325.0               | ~15.52                            | +2199           | 15.230                    | **+1905**             | 13.499          |

(Script dip s values shown approximately where only the delta was printed.)

## Caveats to keep in mind when reading these numbers

- The APEX frame for each rep was picked visually but never cross-checked against the other anchors via storyboard. A wrong apex pick would propagate directly into the offset with no sanity check.
- The Amag-snap refinement is purely numerical — it is a ±0.3 s window search on the filtered Amag_F curve, not a human visual judgement.
- Because the RELATIVE and STRIDE phases were skipped, this run provides **no independent confirmation** that the final offset places JUMPON/JUMPOFF at acceleration-peak bases or that the stride peaks bracket the crossing correctly. Any error from a mis-picked apex frame is uncorrected for Sass, Vivi, and Zazu — and uncorrected for Arya beyond the single storyboard glance.
