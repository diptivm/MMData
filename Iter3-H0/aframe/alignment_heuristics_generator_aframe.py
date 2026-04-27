"""Generate alignment_heuristics_aframe.md with a cumulative set of sections.

Usage:
    python alignment_heuristics_generator_aframe.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.

Section mapping:
- HEADER (always):    everything before `[ANCHOR-APEX] [FIXED]` (the general
                      intro and storyboard examples)
- FIXED:              (no additional content — at FIXED mode only visual
                      anchor picking is done; IMU heuristics do not apply yet)
- FIXED+IMU-ADJ:      the `[ANCHOR-APEX] [FIXED]` section (everything from
                      that tag line up to but not including `[ANCHOR-JUMPON]`)
- RELATIVE:           the `[ANCHOR-JUMPON] [RELATIVE]` and
                      `[ANCHOR-JUMPOFF] [RELATIVE]` sections
- STRIDE:             the `[ANCHOR-FIRST-STRIDE]` and `[ANCHOR-LAST-STRIDE]`
                      sections
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "alignment_heuristics_aframe.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


# ---------------------------------------------------------------------------
# Section templates (verbatim from the original file)
# ---------------------------------------------------------------------------

HEADER = """Read @Iter3/Alignment Process.md to understand how to align visual anchor frames to IMU points based on heuristics.
The heuristics for Obstacle_Name = "Aframe" are listed below for each anchor type.
The order of these anchors in the IMU plot should be ANCHOR-FIRST-STRIDE ->  ANCHOR-JUMPON -> ANCHOR-APEX -> ANCHOR-JUMPOFF -> ANCHOR-LAST-STRIDE
The below storyboards provide an overview of IMU anchor corerspondence to all visual anchors for a rep, in sequence:
Storyboard examples for Afame alignment (visual anchor frame to IMU point):

Each storyboard shows, from left to right, the video frames and IMU plot location for all anchor events in sequence for a single rep. Vertical red lines denote the anchor location in the IMU plot corresponding to the visual anchor frame.

- Arya_Aframe_1:
  ![Arya_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Arya_Aframe_1_storyboard.png)

- Sass_Aframe_1:
  ![Sass_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Sass_Aframe_1_storyboard.png)

- Vivi_Aframe_1:
  ![Vivi_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Vivi_Aframe_1_storyboard.png)

- Zazu_Aframe_1:
  ![Zazu_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Zazu_Aframe_1_storyboard.png)


"""

# IMU alignment heuristics only apply starting at FIXED+IMU-ADJ; pure FIXED
# mode (visual anchor picking only) has no additional content here.
SECTION_FIXED = ""

SECTION_FIXED_IMU_ADJ = """[ANCHOR-APEX] [FIXED]
The apex frame should correspond to a minimum in the pressure curve. Physically the dog is briefly near free-fall at the apex and cabin pressure bottoms out; accel magnitude also tends to be low at that instant, but the aligner does not use accel as a selection criterion.

How `aframe_aligner.py` finds this point: it calls `find_peaks` on the negated `Pressure_F` curve to enumerate local minima and returns the single deepest one (the index with the minimum `Pressure_F` value among those local minima). No acceleration gate is applied and no secondary/top-N ranking is considered.
Common failure modes:
- A deep pressure dip outside the aframe crossing (e.g. in the run-up or run-out region) can outrank the true apex dip. The trimmed IMU window is the first line of defense here; if a wrong region is still picked, flag it in the storyboard and correct in the RELATIVE/STRIDE phases.
- The deepest pressure minimum can sit up to ~200 ms off the true apex on some reps. That residual error must be caught and corrected visually in the RELATIVE (JUMPON/JUMPOFF) and STRIDE (FIRST-STRIDE/LAST-STRIDE) phases, not by numerical post-processing in the FIXED phase.
Always visually verify the returned apex point on the storyboard before accepting it.

Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-APEX/arya/Arya_Aframe_1_ANCHOR-APEX_f1131_o1065.png
Iter3/aframe/Examples/ANCHOR-APEX/sass/Sass_Aframe_1_ANCHOR-APEX_f1793_o15045.png
Iter3/aframe/Examples/ANCHOR-APEX/vivi/Vivi_Aframe_1_ANCHOR-APEX_f1203_o2700.png
Iter3/aframe/Examples/ANCHOR-APEX/zazu/Zazu_Aframe_1_ANCHOR-APEX_f1600_o7850.png

"""

SECTION_RELATIVE = """[ANCHOR-JUMPON] [RELATIVE]
The jump-on anchor frame should correspond to the base of a peak in the acceleration curve.
Examples: See position of the vertical red line in the below images:
Iter3/aframe/Examples/ANCHOR-JUMPON/arya/Arya_Aframe_1_ANCHOR-JUMPON_f952_o1065.png
Iter3/aframe/Examples/ANCHOR-JUMPON/sass/Sass_Aframe_1_ANCHOR-JUMPON_f1631_o15045.png
Iter3/aframe/Examples/ANCHOR-JUMPON/vivi/Vivi_Aframe_1_ANCHOR-JUMPON_f1029_o2700.png
Iter3/aframe/Examples/ANCHOR-JUMPON/zazu/Zazu_Aframe_1_ANCHOR-JUMPON_f1429_o7850.png


[ANCHOR-JUMPOFF] [RELATIVE]
The jump-off anchor frame should correspond to the base of a peak in the acceleration curve.
Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-JUMPOFF/arya/Arya_Aframe_1_ANCHOR-JUMPOFF_f1319_o1065.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/sass/Sass_Aframe_1_ANCHOR-JUMPOFF_f2032_o15045.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/vivi/Vivi_Aframe_1_ANCHOR-JUMPOFF_f1416_o2700.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/zazu/Zazu_Aframe_1_ANCHOR-JUMPOFF_f1803_o7850.png

"""

SECTION_STRIDE = """[ANCHOR-FIRST-STRIDE]
In the dog's running motion, the first stride frame where dog's legs are gathered close, should correspond to a peak in the acceleration plot.
The dog's strides are periodic so no absolute location for the peaks is specified.
Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/arya/Arya_Aframe_1_ANCHOR-FIRST-STRIDE_f770_o1065.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/sass/Sass_Aframe_1_ANCHOR-FIRST-STRIDE_f1493_o15045.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/vivi/Vivi_Aframe_1_ANCHOR-FIRST-STRIDE_f905_o2700.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/zazu/Zazu_Aframe_1_ANCHOR-FIRST-STRIDE_f1359_o7850.png


[ANCHOR-LAST-STRIDE]
In the dog's running motion, the last stride frame where dog's legs are gathered close, should correspond to a peak in the acceleration plot.
The dog's strides are periodic so no absolute location for the peaks is specified.
Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/arya/Arya_Aframe_1_ANCHOR-LAST-STRIDE_f1393_o1065.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/sass/Sass_Aframe_1_ANCHOR-LAST-STRIDE_f2361_o15045.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/vivi/Vivi_Aframe_1_ANCHOR-LAST-STRIDE_f1492_o2700.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/zazu/Zazu_Aframe_1_ANCHOR-LAST-STRIDE_f2029_o7850.png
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

    return "".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES, help="Which cumulative set of sections to emit.")
    args = parser.parse_args()

    TARGET.write_text(build_content(args.mode))
    print(f"Wrote {TARGET} with mode={args.mode}")


if __name__ == "__main__":
    main()
