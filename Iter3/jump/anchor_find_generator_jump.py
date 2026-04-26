"""Generate find_anchor_frames_jump.md with a cumulative set of anchor sections.

Usage:
    python anchor_find_generator_jump.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "find_anchor_frames_jump.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


# ---------------------------------------------------------------------------
# Section templates
# ---------------------------------------------------------------------------

HEADER = """Read @Iter3/find_anchor_frames_general.md to understand how to find visual anchor frames given instructions.
The instructions for Obstacle_Name = "Jump" are listed below for each visual anchor:
"""


SECTION_FIXED = """
General setup (applies to all jump anchors below):
- The dog is stationary at first, then completes the jump moving from right to left.
- Ignore the human.
- Always inspect a full frame first; dog position varies between reps. If helpful, you may inspect a crop after first checking the full frame, but do not rely on a crop alone, and do not reuse a crop region from another rep without verifying.
- The jump direction is fixed: `ANCHOR-LAUNCH` must be on the right side of the obstacle; `ANCHOR-CONTACT` and `ANCHOR-DRAWN-IN` must be on the left side (landing side).
- Obstacle-side sanity checks: if `ANCHOR-LAUNCH` is already on the left of the jump, it is wrong; if `ANCHOR-CONTACT` or `ANCHOR-DRAWN-IN` are still on the right of the jump, they are wrong. Many bad picks come from choosing all 3 frames before the dog has actually crossed the bar.
- Anchor frame numbers must increase in the order: `ANCHOR-LAUNCH < ANCHOR-CONTACT < ANCHOR-DRAWN-IN`.


[ANCHOR-LAUNCH] [FIXED]
Target visual anchor: The compressed pre-takeoff frame, just before the dog lifts off the ground.
- The best frame usually has all 4 legs drawn in and the body compressed just before lift-off.
- Prefer the earlier compressed launch posture over the already-airborne posture.
- Do not choose the later frame where the front legs are already clearly in the air unless the pre-liftoff posture is genuinely unclear.

Important notes to avoid common mistakes:
1. Do not pick an earlier running stride as the launch.
   - A launch frame can still be too early even if it is on the correct side of the obstacle.
   - The launch should happen close to the obstacle, not near the far right edge of the frame at the beginning of motion.
2. After the chosen launch frame, the dog should proceed directly into the jump sequence. If the dog still completes another clear spread-and-regather stride (legs spreading apart and then coming close again) before the actual jump, the launch is too early and should be moved later.
3. A known failure pattern is choosing the launch too early from the first visible stride on the right.

Examples: See pose of the dog in the below images:
Iter3/jump/Examples/ANCHOR-LAUNCH/arya/Arya_Jump_1_ANCHOR-LAUNCH_f1638_o2515.png
Iter3/jump/Examples/ANCHOR-LAUNCH/sass/Sass_Jump_1_ANCHOR-LAUNCH_f3088_o2550.png
Iter3/jump/Examples/ANCHOR-LAUNCH/vivi/Vivi_Jump_1_ANCHOR-LAUNCH_f556_o1889.png
Iter3/jump/Examples/ANCHOR-LAUNCH/zazu/Zazu_Jump_1_ANCHOR-LAUNCH_f1631_o131.png


[ANCHOR-CONTACT] [FIXED]
Target visual anchor: The first frame on the landing side where the dog's front paws are actually bearing weight on the turf.
- The body should usually be pitched downward (head/shoulders down as the front paws begin to bear weight), distinct from the airborne posture over the bar.
- Do not choose an earlier frame where the dog is merely descending or just about to touch.

Important notes to avoid common mistakes:
1. `ANCHOR-CONTACT` must look clearly different from any airborne frame over the bar — contact happens later on the landing side, with the front paws down and supporting weight.
2. If `ANCHOR-CONTACT` looks almost the same as an airborne frame over the bar except slightly lower, it is probably too early — wait for clear turf-bearing contact.
3. A known failure pattern is choosing `ANCHOR-CONTACT` before the dog has truly crossed to the landing side.

Examples: See pose of the dog in the below images:
Iter3/jump/Examples/ANCHOR-CONTACT/arya/Arya_Jump_1_ANCHOR-CONTACT_f1731_o2515.png
Iter3/jump/Examples/ANCHOR-CONTACT/sass/Sass_Jump_1_ANCHOR-CONTACT_f3188_o2550.png
Iter3/jump/Examples/ANCHOR-CONTACT/vivi/Vivi_Jump_1_ANCHOR-CONTACT_f654_o1889.png
Iter3/jump/Examples/ANCHOR-CONTACT/zazu/Zazu_Jump_1_ANCHOR-CONTACT_f1748_o131.png


[ANCHOR-DRAWN-IN] [FIXED]
Target visual anchor: The later post-landing recollection frame where the dog's four legs are drawn in for the next stride, after the initial landing response is over.
- Wait until the initial landing response is over and the dog has re-collected.
- Do not choose the first slight leg tuck immediately after landing.

Important notes to avoid common mistakes:
1. The landing-side anchors are commonly chosen too early. Wait even later for `ANCHOR-DRAWN-IN` than for `ANCHOR-CONTACT`.
2. Check the spacing of the landing-side pair. A reliable sequence is:
   `ANCHOR-LAUNCH -> (airborne over bar) -> ANCHOR-CONTACT -> landing/support -> ANCHOR-DRAWN-IN`.
   If `ANCHOR-CONTACT` and `ANCHOR-DRAWN-IN` are very close together, or if the gathered frame still looks like part of the same landing impact, `ANCHOR-DRAWN-IN` is too early.
3. A known failure pattern is choosing `ANCHOR-DRAWN-IN` before the dog has truly crossed to the landing side.

Examples: See pose of the dog in the below images:
Iter3/jump/Examples/ANCHOR-DRAWN-IN/arya/Arya_Jump_1_ANCHOR-DRAWN-IN_f1747_o2515.png
Iter3/jump/Examples/ANCHOR-DRAWN-IN/sass/Sass_Jump_1_ANCHOR-DRAWN-IN_f3213_o2550.png
Iter3/jump/Examples/ANCHOR-DRAWN-IN/vivi/Vivi_Jump_1_ANCHOR-DRAWN-IN_f674_o1889.png
Iter3/jump/Examples/ANCHOR-DRAWN-IN/zazu/Zazu_Jump_1_ANCHOR-DRAWN-IN_f1777_o131.png
"""


# Visual anchor detection is identical for FIXED and FIXED+IMU-ADJ modes.
# IMU-based refinement only affects the alignment procedure, not anchor finding.
SECTION_IMU_ADJ = ""


SECTION_RELATIVE = """
"""


SECTION_STRIDE = """
"""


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
