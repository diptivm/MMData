Additions to `alignment_heuristics_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

## Refinement of the ANCHOR-APEX candidate point

The numerical script (`aframe_aligner.find_apex_dip`) selects the deepest local minimum of the filtered pressure curve (subject to a low-acceleration gate). On the four training examples, that pressure-min index systematically falls earlier than the true apex by up to ~190 ms — too much for the 100 ms script-phase budget on Sass and Vivi:

| Rep            | Script pressure-min (full s) | Example apex IMU time (s) | Δ (ms) |
| -------------- | ---------------------------- | ------------------------- | ------ |
| Arya_Aframe_1  | 5.819                        | 5.777                     | +42    |
| Sass_Aframe_1  | 22.371                       | 22.516                    | −145   |
| Vivi_Aframe_1  | 7.527                        | 7.713                     | −186   |
| Zazu_Aframe_1  | 14.545                       | 14.517                    | +28    |

**Heuristic refinement (Amag-based snap):** within a ±0.3 s window around the script's pressure-min, re-locate the candidate apex IMU index at the **local minimum of `Amag_F`** (filtered accelerometer magnitude). Physically, the dog's body is closest to free-fall at the true apex, so `Amag_F` bottoms out at the apex whereas the pressure curve is smoother and can dip slightly off-peak. On the four training reps this reduces |Δ| to ≤64 ms:

| Rep            | Amag-min (full s) | Δ (ms) |
| -------------- | ----------------- | ------ |
| Arya_Aframe_1  | 5.757             | −20    |
| Sass_Aframe_1  | 22.474            | −42    |
| Vivi_Aframe_1  | 7.777             | +64    |
| Zazu_Aframe_1  | 14.545            | +28    |

How to apply in validation:
1. Run `aframe_aligner.py` to get the candidate pressure-dip index and offset.
2. Search the filtered `Amag_F` in a ±0.3 s window around that index and relocate the apex candidate to the index with minimum `Amag_F` in the window.
3. Recompute the offset from `apex_video_ms` and the relocated IMU time.
4. Verify on the storyboard before accepting.

This is a heuristic refinement only — do NOT modify `aframe_aligner.py` logic for it. It belongs in the visual/heuristic verification phase.

**Visual cue from the phased walkthrough:** on all four training reps the APEX IMU point sits at the pressure trough *between two distinct `Amag_F` clusters* — the first cluster is the ascent-side stride/foot impulses, the second is the descent-side impulses. If the candidate APEX line lands inside either cluster rather than in the quiet dip between them, the offset is wrong.

## ANCHOR-JUMPON / ANCHOR-JUMPOFF (RELATIVE) sanity check

For all four training reps the JUMPON and JUMPOFF IMU times in `Aframe Alignment Results.csv` sit at the rising base of a tall `Amag_F` peak (not the peak apex). When a candidate offset is within ~200 ms of true, the JUMPON/JUMPOFF red lines should land clearly on the upstroke leading into the peak. If a line lands past the peak or on a flat region, the offset is off by > ~100 ms and the refinement should be revisited.

## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE (STRIDE) cross-check

FIRST-STRIDE and LAST-STRIDE IMU points in the training examples align with distinct `Amag_F` peaks in the periodic stride pattern surrounding the aframe crossing. Use these as coarse left/right bookends around JUMPON/APEX/JUMPOFF — both stride lines must land on `Amag_F` peaks, and the anchor order FIRST-STRIDE < JUMPON < APEX < JUMPOFF < LAST-STRIDE must hold. The stride peaks do NOT need to sit symmetrically around the aframe crossing — the run-up and run-out can have different lengths, so asymmetric framing is normal.
