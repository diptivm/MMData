Additions to `alignment_heuristics_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

## ANCHOR-APEX residual error and visual-cue sanity check

`aframe_aligner.find_apex_dip` returns the deepest local minimum of the filtered pressure curve in the trimmed window. On the four training examples, that pressure-min index can sit up to ~190 ms off the true apex:

| Rep            | Script pressure-min (full s) | Example apex IMU time (s) | Δ (ms) |
| -------------- | ---------------------------- | ------------------------- | ------ |
| Arya_Aframe_1  | 5.819                        | 5.777                     | +42    |
| Sass_Aframe_1  | 22.371                       | 22.516                    | −145   |
| Vivi_Aframe_1  | 7.527                        | 7.713                     | −186   |
| Zazu_Aframe_1  | 14.545                       | 14.517                    | +28    |

Do NOT apply any numerical refinement (no accel gate, no top-N rescanning, no Amag-snap window search) at the FIXED phase. Accept the script's deepest-pressure-min offset as-is and let the RELATIVE and STRIDE phases catch and correct any residual apex mis-localization visually.

**Visual cue from the phased walkthrough:** on all four training reps the APEX IMU point sits in the quiet region *between two distinct `Amag_F` clusters* — the first cluster is the ascent-side stride/foot impulses, the second is the descent-side impulses. If the candidate APEX line lands inside either cluster rather than in the quiet gap between them, the FIXED offset is wrong.

## ANCHOR-JUMPON / ANCHOR-JUMPOFF (RELATIVE)

The original heuristic says JUMPON/JUMPOFF "should correspond to the **base of a peak** in the acceleration curve." The base is the foot of the peak — the transition point where the Amag starts to rise. Refer to the example images in `alignment_heuristics_aframe.md` for the canonical position.

## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE (STRIDE)

The original heuristic says FIRST-STRIDE/LAST-STRIDE should correspond to a **peak** in the acceleration curve. The line should land at or near the peak itself, not at the base. The anchor order FIRST-STRIDE < JUMPON < APEX < JUMPOFF < LAST-STRIDE must hold.
