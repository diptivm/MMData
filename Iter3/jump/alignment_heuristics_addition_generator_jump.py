"""Generate alignment_heuristics_jump_additions.md with a cumulative set of sections.

Usage:
    python alignment_heuristics_addition_generator_jump.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "alignment_heuristics_jump_additions.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


HEADER = """Additions to `alignment_heuristics_jump.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].
"""

# IMU-alignment additions only apply starting at FIXED+IMU-ADJ.
SECTION_FIXED = ""

SECTION_FIXED_IMU_ADJ = ""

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
