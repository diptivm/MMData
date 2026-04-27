"""Generate find_anchor_frames_teeter_addition.md with a cumulative set of anchor sections.

Usage:
    python anchor_find_addition_generator_teeter.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
All current addition content lives in SECTION_FIXED; later sections are
reserved for future expansion.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "find_anchor_frames_teeter_addition.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


HEADER = """Additions to `find_anchor_frames_teeter.md`. Read this file alongside the base file. The notes below sharpen the visual anchor instructions and must be applied when picking the corresponding anchors.
"""


SECTION_FIXED = """
## [ANCHOR-LOWEST-POINT] additions

The original instruction states: "the first frame where all four of the dog's legs have touched the ground, after the dog has descended on the other side of the teeter." After verifying against examples for Arya/Vivi/Sass/Zazu Teeter rep 1, the instruction is correct as written. Helpful clarifications:

- **The teeter is on the right side of the frame.** The dog runs across, the teeter tilts, and the dog dismounts to the left. ANCHOR-LOWEST-POINT is therefore the frame where the dog has cleared the teeter (all 4 paws on the floor, to the left of the teeter pivot/base).
- **Dog scale matters for "off the teeter"**. For small dogs (Arya, Vivi) the dog dismounts close to the teeter base — the gap between the dog and the teeter at the anchor frame may be small (a few body widths). For large dogs (Sass, Zazu) the dismount jump carries them further from the teeter.
- **The frame just *before* the anchor** typically shows the rear paws still slightly off the ground (mid-landing). Confirm by stepping back 1–3 frames; you should see at least one rear paw airborne. If the previous frames show the dog already standing motionless, you've picked too late.
- **Front paws land first; rear paws follow within ~5–10 frames at 240 fps.** ANCHOR-LOWEST-POINT is the frame where the *rear* paws have completed their landing — i.e. all four paws are in ground contact for the first time after descent. Don't confuse it with the earlier "front paws first contact" moment.
- **Walking after landing is fine to ignore.** Once all 4 paws have touched down, subsequent frames may show the dog stepping forward (one paw lifting again) — that doesn't change the anchor; the anchor is the *first* all-4-down frame, not the last.

### Sanity check

For a quick visual sanity check, sample frames at ±10 around your candidate; the anchor frame should sit at the boundary between "rear paw still airborne" and "all 4 paws planted, dog upright". Anchor frames found this way for the four train reps (Arya 1955, Vivi 2016, Sass 2377, Zazu 2514) match the examples exactly when extracting at the documented frame numbers.

## [ANCHOR-SPRING-OFF] additions

ANCHOR-SPRING-OFF is the airborne "leap" frame — the dog is in mid-air just after pushing off the teeter, body extended forward, before any paw has touched the ground on the dismount side. After re-deriving the four train anchors independently from the videos and reconciling against the example images, the following clarifications help avoid common mistakes.

### What the anchor looks like

- **Body fully extended forward, horizontal**, in a frozen-leap pose. Legs may be trailing or tucked but **all 4 paws are visibly off the teeter board** and not touching the ground yet.
- The dog's torso is **past the leftmost end of the teeter base** — i.e. the dog has cleared the board, not just lifted off it.
- Visually it's the moment that looks like a "stretched-out jumping snapshot" — recognizable even without context.

### How it relates in time to other landmarks

- It is **earlier** than ANCHOR-LOWEST-POINT. For the train reps the gap was roughly **30–50 frames at 240 fps (~125–210 ms)**. If you've already located LOWEST-POINT, look ~30–50 frames before it.
- It is **after** the dog's last visible foot contact with the teeter board. The frame immediately preceding the anchor often shows the dog at the very edge of the board with body crouched/loaded forward (about to launch).
- It is **before** the front-paw landing. The frame immediately following often shows the front paws low, descending toward the ground.

### Common mistakes to avoid

1. **Too early — still on the board.** If you can see any paw still in contact with the teeter board (even toes), the dog has not yet sprung off. Step forward a few frames.
2. **Too late — already landing.** If the front paws are in contact with the ground (or visibly grazing it) and the body is starting to compress vertically, you're in the mid-landing phase, past the anchor.
3. **The peak of the leap arc** (highest point of the body) is a useful proxy but not the strict definition. Either side of the apex by a few frames is acceptable as long as all 4 paws are clearly airborne and the dog has cleared the board.
4. **Don't confuse "spring off" with "stepped off"**. "Stepped off" is when the rear paws leave the board (a moment of contact transition). "Spring off" is the airborne moment that follows — the dog is committed to the leap.

### Refinement workflow

Coarse: sample frames at step ~30 across the dismount window (often 100–200 frames after the teeter has tilted). Find the airborne stretch.

Fine: narrow to step 4–5 around the airborne window. The anchor is the frame where the body looks most stretched and is fully airborne, just past the teeter base.

For the four train reps the anchors found by this workflow are:
- Arya_Teeter_1: 1910 (matches example f1912 within 2 frames)
- Vivi_Teeter_1: 1974 (vs example f1968 — within ~6 frames; either side of leap apex is acceptable)
- Sass_Teeter_1: 2329 (vs example f2346 — within ~17 frames; large dogs travel further so the airborne window is wider)
- Zazu_Teeter_1: 2467 (vs example f2489 — within ~22 frames; chose the early-airborne pose over the apex)

Selecting any frame in the **fully-airborne** window of the leap is acceptable. The IMU correlate is robust to a few frames of variation as long as the anchor is unambiguously airborne.

## [ANCHOR-TEETER-CONTACT] additions

ANCHOR-TEETER-CONTACT (large dogs only) is the **first frame where the teeter board's left (descending) end touches the ground** after the dog has run across and the board has tilted counter-clockwise. After re-deriving anchors from the Sass and Zazu train reps and reconciling against the example images (Sass f2086, Zazu f2210), the following clarifications help avoid common mistakes.

### What the anchor looks like

- The **left end of the teeter board is in contact with the floor** — no visible gap between the board tip and the ground.
- The teeter has finished its counter-clockwise rotation; on the next frame and a few subsequent ones, the board does not visibly move further (it has settled).
- The **dog is typically still on or right beside the board** at this moment (the dog has not yet fully dismounted). Don't wait for the dog to leave — the anchor is a property of the *board*, not the dog.
- The teeter base/pivot stays in place; only the right (raised) end and left (descending) end change height as the board rotates.

### How it relates in time to other landmarks

- Earlier than ANCHOR-LOWEST-POINT (which requires the dog to have all 4 paws planted on the floor away from the teeter).
- Often within ±10 frames of ANCHOR-SPRING-OFF if applied to the same dog (though for large dogs we use TEETER-CONTACT, not SPRING-OFF).
- The frames **immediately preceding** the anchor show the left end still slightly suspended (small visible gap to ground). The frames **immediately following** show the board stationary on the ground.

### Common mistakes to avoid

1. **Too early — left end still hovering.** If a thin gap is visible between the left tip and the floor, step forward 1–3 frames. Side-by-side comparison with the next sample frame (step 2–4) usually disambiguates.
2. **Too late — looking at the dog instead of the board.** Once the board is settled, several subsequent frames look identical at the board level. Don't let dog motion lure you forward; lock onto the board edge.
3. **Wrong pivot side.** The teeter's *right* end (the side the dog ran from) lifts up as the dog descends; the *left* end is what touches down. Mis-identifying the pivot direction on a flipped/rotated rep would invert which side to watch.

### Refinement workflow

Coarse: sample every 4–6 frames across the dismount window (typically 80–150 frames after the dog crests the pivot). Find the transition between "left end above ground" and "left end on ground".

Fine: narrow to step 2 across the transition window. The anchor is the **first** frame with no visible gap between the board's left tip and the floor.

For the two train reps, the anchors derived this way are:
- Sass_Teeter_1: f2086 (matches example exactly)
- Zazu_Teeter_1: f2210 (matches example exactly; f2206 still shows clear gap, f2210 contact)

### Val-phase additions: pick FIRST contact, not post-bounce

After the val pass on Sass_T2/3/4 and Zazu_T2/3/4, the following extra rules emerged from user feedback:

1. **First contact, not the second contact after a bounce.** The board often bounces up briefly after first impact, then settles. If you pick the post-bounce frame, you can be off by 100–300 ms (5–15 frames at 240fps) — a *much larger* error than guessing slightly early. On Sass_T4 the second-contact pick was off by −1287 ms; the first-contact pick (occluded by handler — best-guessed) was within +4 ms.

2. **When the contact point is occluded by the handler, do NOT wait until you can see the contact directly.** Instead, focus on the **board angle**: pick the first frame where the board is *clearly tilted downward* on the dismount side. It's far better to guess earlier (with a small error) than to wait for visible contact and accidentally capture a post-bounce frame. Per user: *"its really difficult to have detected the first contact because the handler was occluding it, but it's better to guess at where the first contact may have occurred from previous frames (with a smaller error than if we return the second contact a lot later)."*

3. **Reversed camera angles exist.** The base instructions assume the teeter is on the right side of the frame and the dog moves right→left. Some reps have the camera flipped (dog moves left→right, teeter on left). In those cases the *descending end* is the **right** end, not the left. Identify the dismount side per-rep by watching which end goes down as the dog crosses the pivot — don't blindly assume "left = descending".

4. **Don't pick frames where the dog is obviously still on the rising side of the board.** If the dog is still on the high side near the entry end, the board hasn't yet flipped and contact hasn't happened. The dog should at minimum have reached/crossed the pivot by the contact frame.

### Refinement workflow (revised)

Coarse: sample step ~10–20 across a wide window (~200 frames around the expected dismount). Identify the transition from "board horizontal/in-transition" to "board clearly tilted downward on dismount side". The board pose may stay tilted for many frames after contact — that's the post-contact settled state; you want the *earliest* fully-tilted frame.

Fine: step 2–5 around the transition. Anchor at the **earliest** frame with the board clearly tilted downward, ideally just as the descending tip is visible at or near the floor. If the tip is occluded, pick the earliest clearly-tilted frame anyway — accept a small early error rather than risking a post-bounce capture.

### Val-rep anchors (after re-derivation per the rules above)

- Sass_Teeter_2: f1878 (within 500 ms of GT)
- Sass_Teeter_3: f1664 (handler occluded; residual error appears IMU-side, not visual)
- Sass_Teeter_4: f1850 (reversed camera; first contact best-guessed under occlusion; +4 ms error)
- Zazu_Teeter_2: f1575 (handler occluded; picked at clearly-tilted board moment)
- Zazu_Teeter_3: f2025 (within 100 ms of GT)
- Zazu_Teeter_4: f1760 (within 500 ms of GT)
"""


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
