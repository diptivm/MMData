"""Generate alignment_heuristics_jump.md with a cumulative set of sections.

Usage:
    python alignment_heuristics_generator_jump.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.

Section mapping:
- HEADER (always):    general intro (and storyboard examples, once available)
- FIXED:              (no additional content — at FIXED mode only visual
                      anchor picking is done; IMU heuristics do not apply yet)
- FIXED+IMU-ADJ:      the four `[ANCHOR-LAUNCH]`, `[ANCHOR-MIDAIR]`,
                      `[ANCHOR-CONTACT]`, `[ANCHOR-DRAWN-IN]` FIXED sections
- RELATIVE:           any [RELATIVE] anchor sections (none defined yet)
- STRIDE:             any [STRIDE] anchor sections (none defined yet)
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "alignment_heuristics_jump.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


# ---------------------------------------------------------------------------
# Section templates
# ---------------------------------------------------------------------------

HEADER = """Read @Iter3/Alignment Process.md to understand how to align visual anchor frames to IMU points based on heuristics.
The heuristics for Obstacle_Name = "Jump" are listed below for each anchor type.
The order of these anchors in the IMU plot should be ANCHOR-LAUNCH -> ANCHOR-MIDAIR -> ANCHOR-CONTACT -> ANCHOR-DRAWN-IN

"""

# IMU alignment heuristics only apply starting at FIXED+IMU-ADJ; pure FIXED
# mode (visual anchor picking only) has no additional content here.
SECTION_FIXED = ""

SECTION_FIXED_IMU_ADJ = """[ANCHOR-LAUNCH] [FIXED]


[ANCHOR-MIDAIR] [FIXED]


[ANCHOR-CONTACT] [FIXED]


[ANCHOR-DRAWN-IN] [FIXED]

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
