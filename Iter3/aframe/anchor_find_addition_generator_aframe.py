"""Generate find_anchor_frames_aframe_addition.md with a cumulative set of anchor sections.

Usage:
    python anchor_find_addition_generator_aframe.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
Sections are additive in that order: each mode writes everything from the
previous modes plus its own sections.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "find_anchor_frames_aframe_addition.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


# ---------------------------------------------------------------------------
# Section templates
# ---------------------------------------------------------------------------

HEADER = """Additions to `find_anchor_frames_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

The existing anchor-frame instructions produced the right reference frames on inspection of the four training example images; no correctness fix was required. The notes below are small disambiguation cues that would help when the examples are ambiguous.
"""

SECTION_FIXED = """
## ANCHOR-APEX — procedure to avoid picking too early
The most common failure is picking the APEX frame too early — when the dog's front half has crossed the apex but the body center hasn't arrived yet. The existing warning ("don't pick too early") is not sufficient; use this procedure instead:

1. Find the frame where the dog's **front paws** first cross the apex peak.
2. **Advance at least 20–30 frames further** from that point.
3. Work **backward** from there. The correct APEX frame is where the dog's **hips/rear** are over the apex peak, not where the head or front legs are.
4. If choosing between two candidates, **always pick the later one**.

The dog's body center crosses the apex 20–40 frames after the front legs do at 240 fps. Anchoring to the rear half eliminates the early-selection bias.

## Operational notes for visual inspection
- **Use a crop** centered on the A-frame apex region (e.g. `--crop 350 100 900 420` for 720p) when the dog is small (Vivi-sized) or when body details need to be judged. Full-frame views wash out fine posture cues.
- **Handler occlusion** is common near the apex (handler runs alongside the obstacle). When the body is partially blocked, judge horizontality from the visible parts (head + spine + tail base); if only the head is visible, fall back to the "front-paws cross + 20–30 frames + work back" procedure from the reference side, rather than guessing mid-occlusion.
- **Coarse-to-fine cadence that worked** on 240 fps videos of ~1500–2400 frames: coarse every 200–300, fine every 20–25, finer every 5. The APEX lies within a ~20-frame window once the fine scan locates "body over peak".
"""

# Visual anchor detection is identical for FIXED and FIXED+IMU-ADJ modes.
# IMU-based refinement only affects the alignment procedure, not anchor finding.
SECTION_IMU_ADJ = ""

SECTION_RELATIVE = """
## ANCHOR-JUMPON — front-paw contact, not shoulder crossing
Consistent across all four training examples: the anchor frame is the **first frame with any front-paw contact** on the on-ramp surface. Do NOT wait until the dog's shoulders or center of mass reach the ramp — that is several frames later.

## ANCHOR-JUMPOFF — first ground contact off the right side
The anchor is the first frame where the dog's front paws are **clearly touching the green floor surface** to the right of the aframe — NOT the ramp. Paws on the descent ramp do not count as "ground contact." The dog must have left the ramp and landed on the floor. Do not pick when the paws are still on the ramp or in the air. The common error is picking too early (paws still on the ramp or reaching toward the floor).
"""

SECTION_STRIDE = """
## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE — "legs close together"
- FIRST-STRIDE is the **earliest** frame where the gathered-legs pose is visible in the run-up to the aframe, not just any gathered-legs frame during warmup.
- LAST-STRIDE is the **latest** gathered-legs frame after the dog has left the aframe and is running away from it; stop searching once the dog exits frame or slows to a stop.
- Prefer frames where the hind and front legs are simultaneously close, not just one pair — it avoids off-by-one stride cycle errors.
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
