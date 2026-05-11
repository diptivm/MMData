"""Generate alignment_heuristics_teeter_additions.md with a cumulative set of sections.

Usage:
    python alignment_heuristics_addition_generator_teeter.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
All current addition content lives in SECTION_FIXED; later sections are
reserved for future expansion.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "alignment_heuristics_teeter_additions.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


HEADER = """Additions to `alignment_heuristics_teeter.md`. Read this file alongside the heuristics file. The notes below record empirical adjustments made during the teeter train phases.
"""


SECTION_FIXED = """
## Constant: `peak_prominence_scale` raised from 0.20 → 0.40

Default in `teeter_aligner_firstpeaktrough.detect_teeter_imu_anchors`: **0.40** (script default already reflects this).

**Why**: At 0.20 the small-dog branch picks up a low-prominence intermediate `Amag_F` bump that occurs in the brief quiet between the teeter ride and the landing impact. Raising the prominence threshold suppresses that bump so the first qualifying post-lull peak is the landing impact itself.

**How to apply**: Default of 0.40 already wired in. If you ever override `peak_prominence_scale` for a problem rep, lower values resurface stride bumps and risk picking the wrong peak.

## Large-dog branch — design notes

These notes document *why* the current large-dog logic looks the way it does. They are not action items.

- The aligner uses `Amag_F` only for both branches. Earlier `teeter_aligner.py` had a pressure-based large-dog branch (`_detect_large_dog_anchor`) that returned a `lowest_point_after_tilt` plateau. That branch is gone — pressure is no longer used.
- The large-dog branch uses **chronologically-first acceptable** lull-peak pair (not the widest-lull ranking used for small dogs). On Sass_Teeter_1 the widest-lull pair fell on the dog's post-impact quiet (~1 s after the actual board strike), pulling the anchor far past TEETER-CONTACT. The chronologically-first ranking catches the board-impact lull instead.
- The large-dog branch returns the **left-base trough** (between the lull's end and the peak), not the right-base trough used for small dogs. The visual TEETER-CONTACT moment in IMU terms sits on the rising edge into the impact peak, closer to the left-base than to the post-peak right-base.
"""


SECTION_FIXED_IMU_ADJ = """
## FIXED+IMU-ADJ additions

"""

SECTION_RELATIVE = ""

SECTION_STRIDE = ""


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
