"""Generate find_anchor_frames_jump_addition.md with a cumulative set of anchor sections.

Usage:
    python anchor_find_addition_generator_jump.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "find_anchor_frames_jump_addition.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


HEADER = """Additions to `find_anchor_frames_jump.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].
"""

# FIXED-mode additions accumulate train-phase learnings about the visual anchors.
SECTION_FIXED = ""

# Visual anchor detection is identical for FIXED and FIXED+IMU-ADJ modes.
SECTION_IMU_ADJ = ""

SECTION_RELATIVE = ""

SECTION_STRIDE = ""


def build_content(mode: str) -> str:
    parts = [HEADER]

    if mode in ("FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"):
        parts.append(SECTION_FIXED)

    if mode in ("FIXED+IMU-ADJ", "RELATIVE", "STRIDE"):
        parts.append(SECTION_IMU_ADJ)

    if mode in ("RELATIVE", "STRIDE"):
        parts.append(SECTION_RELATIVE)

    if mode == "STRIDE":
        parts.append(SECTION_STRIDE)

    return "".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES, help="Which cumulative set of anchor sections to emit.")
    args = parser.parse_args()

    TARGET.write_text(build_content(args.mode))
    print(f"Wrote {TARGET} with mode={args.mode}")


if __name__ == "__main__":
    main()
