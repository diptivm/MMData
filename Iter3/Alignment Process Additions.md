Additions to `Alignment Process.md`. Read this file whenever you read `Alignment Process.md` — the rules below sharpen the phased protocol and must be applied in every phase of every rep.

## Every visual anchor must be picked visually

All anchor frame numbers — FIXED, RELATIVE, and STRIDE — must be derived by visually inspecting the video using the obstacle-specific instructions (`Iter3/find_anchor_frames_general.md`, `Iter3/{Obstacle_Name}/find_anchor_frames_{Obstacle_Name}.md`, and any companion additions file) and by reference to the provided example images in those files. Do **not** substitute template-based estimates from another rep's anchor spacing, even as a starting point. If a frame cannot be picked visually (e.g. severe handler occlusion), flag it explicitly in the Notes column; do not silently fill it from a template.

## Heuristics and visual examples are authoritative

The obstacle-specific heuristics file (`Iter3/{Obstacle_Name}/alignment_heuristics_{Obstacle_Name}.md`) and its companion additions file (`Iter3/{Obstacle_Name}/alignment_heuristics_{Obstacle_Name}_additions.md`) are the ground truth for where every anchor's IMU line should land. **Both files must be read in full at the start of every alignment session**, and re-opened whenever you render a phase storyboard so you can check the candidate against the stored visual examples.

The example images referenced under each `[ANCHOR-...]` section (e.g. `Iter3/aframe/Examples/ANCHOR-JUMPON/...`) are not decorative — they are the canonical definition of where the anchor's red line sits in the IMU plot. For every phase of every rep, before accepting a candidate offset:

1. Render the phase storyboard at the candidate offset.
2. Open the example image for each anchor of that phase's type from the heuristics file.
3. Compare, side by side, the exact shape of the feature under the line in your storyboard versus the example. The feature shape (e.g. "base of a rising peak" vs. "partway up the upstroke" vs. "past the peak on decay") must match the example.
4. "It looks approximately right" or "the line is near the peak" is **not sufficient**. If the feature shape does not match the example, the offset is wrong and must be refined before proceeding.

## Single-offset constraint on error direction

A single scalar offset shifts every anchor line on the plot in the same direction. Therefore, for a given candidate offset, all anchors are either:

- **all shifted too early** — every line appears to the left of where the examples put it, or
- **all shifted too late** — every line appears to the right of where the examples put it.

A failure mode where one anchor appears "too early" and another "too late" under the same offset is **impossible**. If your storyboard reading suggests that, the reading of at least one anchor is wrong — re-check against the visual examples, do not try to "compromise" the offset.

When refining, read the direction of the error from the anchor you are most confident in, then slide the offset and verify that *every* anchor of that phase's type also improves (not just the one you were focused on).

## Acceptance test at each phase

At each phase (FIXED, RELATIVE, STRIDE), the acceptance test is explicit:

> The current storyboard must match the visual examples in the heuristics file for **every** anchor of that phase's type.

If it does not, refine the offset and re-render before moving to the next phase. This test applies equally to training reps and validation reps. It is the reason all three phases are mandatory — each phase re-tests the offset against an additional set of visual examples that the previous phase did not cover.

## Two-tool refinement: storyboard for direction, `refine_snapshot.py` for fine tuning

Refinement within a phase uses **both** `Iter3/storyboard.py` and `Iter3/refine_snapshot.py`, each for a different purpose. Mixing them up is a common failure mode.

- **`storyboard.py` — coarse alignment, direction of shift.** The storyboard renders the full trimmed IMU range (tens of seconds wide). Its job is to tell you (1) whether the candidate is in the correct region of the stream at all, and (2) if it is approximately right, which direction (earlier or later) the offset needs to move. Reading the wide view is also how you avoid latching onto the wrong peak within a periodic pattern: in a rep with 4–5 stride peaks in the approach and run-out, a zoomed 2 s view cannot distinguish peak N from peak N±1, but the wide storyboard shows the anchor lines against the entire sequence and makes the correct peak identification obvious.
- **`refine_snapshot.py` — fine alignment only.** Only after the storyboard confirms the candidate is in the right region and you know the direction of any residual error, use `refine_snapshot.py` to tighten the alignment against the visual examples. The wrapper produces a zoomed per-anchor composite view (video frame + trimmed IMU plot windowed around the anchor's cursor).

Invocation:

```
python Iter3/refine_snapshot.py --dir 720sync/<rep> \
    --frame <anchor_frame> --offset <candidate_full_imu_offset_ms> \
    [--window 2.0] [--output <path>]
```

Key rules for `refine_snapshot.py`:

1. **One call per anchor, one window size: default `--window 2.0` (4 s total).** Fine alignment is performed at this single window resolution only. Do not iterate with progressively smaller windows.

2. **Do not use `--full`.** The full-range view is what the storyboard is already for. Use the storyboard to check region and direction, not `refine_snapshot.py`.

3. **Check every anchor of that phase's type with its own refinement snapshot.** Refinement is per-anchor: render one snapshot per anchor (each with `--frame` set to that anchor's video frame), compare each to the corresponding example image in the heuristics file, and use the single-offset constraint (above) to reconcile any apparent direction disagreement between anchors — do not average.

4. **Refinement snapshots are throwaway.** `refine_snapshot.py` writes to `tmp/refine/<rep>_f<F>_o<offset>.png` by default. These are intended to be cleaned up once a rep's alignment is finalized. Do **not** save them under `Results/Storyboards/`.

5. **Storyboards are the audit trail, not the refinement workspace.** Save a storyboard (via `Iter3/storyboard.py`) under `Results/Storyboards/` **only when an offset is proposed or modified as a phase endpoint** — i.e., once per FIXED-phase candidate (script output, and the accepted FIXED offset if it was refined), once at the end of the RELATIVE phase if the offset changed, once at the end of the STRIDE phase if the offset changed. Every intermediate refinement snapshot stays in `tmp/refine/` and is deleted after the rep is done. The phase-history columns in the obstacle's results CSV (`Phase1_*_Offset_ms`, `Phase2_Relative_Offset_ms`, `Phase3_Stride_Offset_ms`) record the endpoint offsets, not the in-phase refinement trajectory.

## Phase workflow summary

For each rep, the loop is now:

1. **FIXED phase.**
   a. Run the obstacle-specific aligner script to get the initial candidate offset.
   b. Render a storyboard at that candidate (`Results/Storyboards/<rep>_phase1_script.png`). **Read this storyboard to determine (i) whether the candidate is in the correct region of the IMU stream, and (ii) if not, the approximate direction and magnitude of shift needed to get into the right region.** The storyboard is the wrong-region / direction-of-shift tool; `refine_snapshot.py` is not.
   c. If the storyboard shows the candidate is in the right region and the FIXED anchor's feature shape roughly matches the example, call `refine_snapshot.py --window 2.0 --frame <FIXED_anchor_frame>` once to fine-tune the offset against the example. Do not iterate further.
   d. If the storyboard shows the candidate is in the wrong region, slide the offset coarsely (re-render the storyboard after each big shift) until it is in the right region, then run the single `refine_snapshot.py --window 2.0` call for fine tuning.
   e. Save a storyboard at the accepted FIXED offset (`Results/Storyboards/<rep>_phase1_accepted.png`).

4. **Cleanup.** Delete `tmp/refine/<rep>_*` after the rep is done. Only the endpoint storyboards and the results-CSV phase-history columns survive.
