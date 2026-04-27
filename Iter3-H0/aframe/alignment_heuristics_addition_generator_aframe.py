"""Generate alignment_heuristics_aframe_additions.md with a cumulative set of sections.

Usage:
    python alignment_heuristics_addition_generator_aframe.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.

Section mapping:
- HEADER (always):    file intro line
- FIXED:              (no additional content — IMU-alignment additions do
                      not apply at pure-visual FIXED mode)
- FIXED+IMU-ADJ:      `## ANCHOR-APEX residual error and visual-cue sanity check`
- RELATIVE:           `## ANCHOR-JUMPON / ANCHOR-JUMPOFF (RELATIVE)`
- STRIDE:             `## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE (STRIDE)`
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "alignment_heuristics_aframe_additions.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


# ---------------------------------------------------------------------------
# Section templates (verbatim from the original file)
# ---------------------------------------------------------------------------

HEADER = """Additions to `alignment_heuristics_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

"""

# IMU-alignment additions only apply starting at FIXED+IMU-ADJ.
SECTION_FIXED = ""

SECTION_FIXED_IMU_ADJ = """## ANCHOR-APEX residual error and visual-cue sanity check

`aframe_aligner.find_apex_dip` returns the deepest local minimum of the filtered pressure curve in the trimmed window. On the four training examples, that pressure-min index can sit up to ~190 ms off the true apex:

| Rep            | Script pressure-min (full s) | Example apex IMU time (s) | Δ (ms) |
| -------------- | ---------------------------- | ------------------------- | ------ |
| Arya_Aframe_1  | 5.819                        | 5.777                     | +42    |
| Sass_Aframe_1  | 22.371                       | 22.516                    | −145   |
| Vivi_Aframe_1  | 7.527                        | 7.713                     | −186   |
| Zazu_Aframe_1  | 14.545                       | 14.517                    | +28    |

Do NOT apply any numerical refinement (no accel gate, no top-N rescanning, no Amag-snap window search) at the FIXED phase. Accept the script's deepest-pressure-min offset as-is and let the RELATIVE and STRIDE phases catch and correct any residual apex mis-localization visually.

**Visual cue from the phased walkthrough:** on all four training reps the APEX IMU point sits in the quiet region *between two distinct `Amag_F` clusters* — the first cluster is the ascent-side stride/foot impulses, the second is the descent-side impulses. If the candidate APEX line lands inside either cluster rather than in the quiet gap between them, the FIXED offset is wrong.

"""

SECTION_RELATIVE = """## ANCHOR-JUMPON / ANCHOR-JUMPOFF (RELATIVE)

The original heuristic says JUMPON/JUMPOFF "should correspond to the **base of a peak** in the acceleration curve." The base is the foot of the peak — the transition point where the Amag starts to rise. Refer to the example images in `alignment_heuristics_aframe.md` for the canonical position.

"""

SECTION_STRIDE = """## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE (STRIDE)

The original heuristic says FIRST-STRIDE/LAST-STRIDE should correspond to a **peak** in the acceleration curve. The line should land at or near the peak itself, not at the base. The anchor order FIRST-STRIDE < JUMPON < APEX < JUMPOFF < LAST-STRIDE must hold.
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
