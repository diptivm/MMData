"""Generate `Alignment Process.md` with a cumulative set of phase sections.

Usage:
    python alignment_process_generator.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.

Section mapping:
- HEADER (always):          everything before `## FIXED ANCHOR ALIGNMENT PHASE`
- FIXED:                    the `## FIXED ANCHOR ALIGNMENT PHASE:` block up to
                            (but not including) the "However," bullet
- FIXED+IMU-ADJ:            the remainder of the FIXED phase (from "However,"
                            through to the next `## RELATIVE` heading)
- RELATIVE:                 the `## RELATIVE ANCHOR ALIGNMENT PHASE:` block
- STRIDE:                   the `### STRIDE ALIGNMENT PHASE` block
- FOOTER (always):          the final `### SAVE RESULTS` block
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "Alignment Process.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


# ---------------------------------------------------------------------------
# Section templates (verbatim from the original file; preserve tabs/spaces)
# ---------------------------------------------------------------------------

HEADER = """This general instruction set will be called for aligning visual anchor frames to IMU points according to heuristics for every specific obstacle, whose name is referred to as {Obstacle_Name}.

The alignment process seeks to align visual anchor frames with corresponding points in the imu stream, by solving for a single offset time in ms.
For video frame f and a candidate offset o, the corresponding imu time is calculated as f*1000/240 + o. The IMU time is with respect to the full, not the trimmed IMU stream.

Note: all source videos in `720sync/` are captured at 240 fps. If in doubt, verify with `cv2.CAP_PROP_FPS` — do not assume 30 fps.

Trimmed vs. full IMU conversion: the aligner scripts operate on the trimmed CSV (`*_trimmed.csv`) and return an offset relative to the trimmed IMU origin. To convert to the full-IMU offset used in the results CSV and storyboards:
    offset_full_ms = offset_trimmed_ms + trim_start_ms
where `trim_start_ms` is the time (in ms) at which the trimmed CSV begins within the full (`*_cleaned.csv`) stream. This value is also recorded in the `IMU_Trim_Start_Time` column of the results CSV.

Iterate over each folder in @"720sync" for the dogs in the train set with name containing "_{Obstacle_Name}_"
For each such folder:
- Video frames for a given obstacle {Obstacle_Name} can be found at @Iter3/{Obstacle_Name}/Results/"{Obstacle_Name} Alignment Results.csv", in the row named after the rep currently being aligned ({dog_name}_{Obstacle_Name}_n), and under the column corresponding to the anchor name.
- IMU CSVs for a given obstacle can be found in a file {dog_name}_{Obstacle_Name}_repn_cleaned.csv.

The specific heuristics for aligning the visual anchor frames for an {Obstacle_Name} obstacle are provided in the file @Iter3/{Obstacle_Name}/alignment_heuristics_{Obstacle_Name}.md.
Below is an outline procedure for applying those instructions.

After every alignment phase, save an intermediate storyboard and **visually open/read it** before proceeding. The storyboard includes all the visual anchors considered in the phases completed so far and their IMU points under the current candidate offset. The frame numbers and offset are input to @storyboard.py.

Storyboard invocation — important: call `storyboard.py` with the **full-IMU offset** (i.e., `offset_full_ms`) and do **not** pass `--trimmed`. The storyboard's vertical lines are drawn at `frame/240*1000 + offset`; if you pass the trimmed-relative offset and/or `--trimmed`, the lines will land outside the plotted region of the IMU stream. Example:
```
python storyboard.py --dir "720sync/{dog}_{Obstacle_Name}_n" \\
    --frames f1,f2,f3,f4,f5 --offset <offset_full_ms> \\
    --output "Iter3/{Obstacle_Name}/Results/Storyboards/{rep}_phaseN.png"
```

**GT-leakage rule (validation phase):** Storyboards used to *make or refine* a candidate offset must **never** render the ground-truth line. If your storyboard generator overlays a GT marker (e.g. for after-the-fact comparison), strip that overlay for any image you will look at while choosing or shifting the offset. Otherwise the visual decision becomes a snap-to-GT operation rather than a heuristic-driven one, and the val errors are no longer informative. The correct ordering is: (1) compute script offset blind to GT, (2) inspect a GT-free storyboard, (3) refine using only the heuristic visual cues + `refine_snapshot.py`, (4) lock in the refined offset, (5) only **then** look up GT and compute errors. A separate "comparison" storyboard that overlays both the locked-in offset and GT is fine — just don't render it until step 5.

@Iter3/{Obstacle_Name}/alignment_heuristics_{Obstacle_Name}.md categorizes anchor frames with [FIXED], [RELATIVE] and [STRIDE] tags, which, if present, can be used to perform alignment in phases in that order.

"""

SECTION_FIXED = """## FIXED ANCHOR ALIGNMENT PHASE:
For all [ANCHOR] keyframes of type [FIXED]:
    - The objective is to find a single offset for which the IMU point mapping to each visual anchor in this set best satisifes the heuristics specified in alignment_heuristics_{Obstacle_Name}.md.
\t- The aligner script for the obstacle, {Obstacle_Name}_aligner.py, may be helfpul as a starting point for a candidate offset. Note, run the alignment script on the trimmed version of the IMU. The offset returned will also be relative to the trimmed IMU.
"""

SECTION_FIXED_IMU_ADJ = """\t- However, a candidate offset needs to be verified on the plot. The script is based on numerical computation on the imu stream and sometimes can fail in ways that require intelligent verification on a plot of the stream. **Render a storyboard at the script's candidate offset, open and read it, and confirm the IMU line for the FIXED anchor lands where the heuristics require before accepting it. Any subsequent refinement (e.g. Amag-snap) must also be storyboard-verified.**
        - The most common failure mode of the script is detecting features of the IMU stream in the wrong region of the plot.
        - The offset returned by the script is relative to the trimmed IMU, and note that any subsequent visual verification should also focus on the trimmed IMU region only.
        - One can solve for an offset that jointly optimizes the mapping of all visual anchors to IMU, by using the relative timestamps of the anchors as a template and sliding that template along the IMU stream (we could try visually narrow down the region intelligently rather than having to explore the full length). The only fixed constraint is the relative distances between the anchor points.
\t\t- Once a satisfactory region is found, go to the next alignment phase

"""

SECTION_RELATIVE = """## RELATIVE ANCHOR ALIGNMENT PHASE:
For all [ANCHOR] keyframes of type [RELATIVE]:
    - Relative anchors map to one occurence of a periodic feature in the IMU, and so, unlike [FIXED] anchors, they cannot be used to estimate an absolute offset. But they can be used to verify or increase confidence in a candidate offset obtained from the fixed anchors.
 \t- For the candidate offset estimated using the fixed anchors, obtain the corresponding IMU points for the visual frames corresponding to any [RELATIVE] anchors for the obstacle.
    - The IMU points will lie in the trimmed region, and visual verification should focus on the trimmed region only.
    - Depending on how the IMU points for each of the relative anchors align with their heuristics:
        - one or more are off by a large error (for ex. first contact of jump onto an obstacle aligns with a peak rather than a trough): flag this in Notes for that rep under @Iter3/Results/"{Obstacle_Name} alignment_results.csv"
        - are all close to being well-aligned: the candidate offset can be adjusted slighlty to better align with the full set of relative and fixed anchors
        - align well with their heuristics: proceed to next phase

"""

SECTION_STRIDE = """### STRIDE ALIGNMENT PHASE
For all [ANCHOR] keyframes of type [STRIDE]:
    - This is a general heuristic that applies to all obstacles, and is again a relative/ periodic heuristic that can be used to increase confidence in the candidate offset from the fixed and relative anchors.
    - For the candidate offset estimated using the fixed and relative anchors, obtain the corresponding IMU points for the visual frames corresponding to the ANCHOR-FIRST-STRIDE and ANCHOR-LAST-STRIDE for the obstacle.
    - The IMU points will lie in the trimmed region, and visual verification should focus on the trimmed region only.
    - Depending on how the IMU points for both anchors align with their heuristics:
        - one or more are off by a large error (for ex. legs gathered aligns with a trough rather than a peak): flag this in Notes for that rep under @Iter3/Results/"{Obstacle_Name} alignment_results.csv"
        - are all close to being well-aligned: the candidate offset can be adjusted slighlty to better align with the full set of stride, relative and fixed anchors
        - align well with their heuristics: end alignment

"""

FOOTER = """### SAVE RESULTS
Though IMU computation from the script and visual verification focused on the trimmed region only, record the final IMU times in Iter3/aframe/Results/Aframe Alignment Results.csv wrt. the full IMU stream. Report the final offset in the Offset (ms) column.

"""


def build_content(mode: str) -> str:
    parts = [HEADER]

    if mode in ("FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"):
        parts.append(SECTION_FIXED)

    if mode in ("FIXED+IMU-ADJ", "RELATIVE", "STRIDE"):
        parts.append(SECTION_FIXED_IMU_ADJ)

    if mode in ("RELATIVE", "STRIDE"):
        parts.append(SECTION_RELATIVE)

    if mode == "STRIDE":
        parts.append(SECTION_STRIDE)

    parts.append(FOOTER)

    return "".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES, help="Which cumulative set of phase sections to emit.")
    args = parser.parse_args()

    TARGET.write_text(build_content(args.mode))
    print(f"Wrote {TARGET} with mode={args.mode}")


if __name__ == "__main__":
    main()
