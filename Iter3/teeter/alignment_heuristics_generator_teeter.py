"""Generate alignment_heuristics_teeter.md with a cumulative set of sections.

Usage:
    python alignment_heuristics_generator_teeter.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE
All current heuristics content lives in SECTION_FIXED; later sections are
reserved for future expansion.
"""

import argparse
from pathlib import Path


TARGET = Path(__file__).parent / "alignment_heuristics_teeter.md"

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


HEADER = """Read @Iter3/Alignment Process.md to understand how to align visual anchor frames to IMU points based on heuristics.
The heuristics for Obstacle_Name = "Teeter" are listed below for each anchor type.

The current production aligner is `teeter/teeter_aligner_firstpeaktrough.py`. It supersedes the earlier `teeter_aligner.py` and `teeter_aligner_second_lull_peak.py` variants. Use it for all teeter alignment.

"""


SECTION_FIXED = """## [ANCHOR-SPRING-OFF] (small dogs)

The visual ANCHOR-SPRING-OFF (the airborne "leap" frame just after the dog pushes off the teeter) corresponds in the IMU stream to the **right-base trough after the first qualifying acceleration peak following the lull** — i.e. the brief acceleration dip just after the impact spike that follows the teeter ride.

Pattern in the IMU (small dogs, `Amag_F`):

1. **Pre-teeter**: low signal as the dog approaches.
2. **Teeter ride**: cluster of medium-amplitude `Amag_F` oscillations as the dog walks the plank and the plank tilts.
3. **Lull**: a brief quiet (0.25 s+) immediately before the dismount-impact peak.
4. **Impact peak**: the sharp `Amag_F` spike from the dog's push-off / paw landing forces transmitted through the body.
5. **Right-base trough**: the local minimum immediately after the impact peak — this is the IMU correlate of the airborne SPRING-OFF moment (deceleration phase relative to the impact).
6. **Post-landing strides** (optional): smaller follow-up peaks as the dog walks/runs away.

### Detection (small dogs)

Use `teeter_aligner_firstpeaktrough.py` with `strategy="small"` (or `"auto"` for `Arya`, `Vivi`, `Chester`, `Delta`, `Jyn`, `Kahlua`). The aligner finds all `(lull, first-peak-after)` pairs, ranks them lexicographically by `(-low_width, -rebound_height, low_mean)`, and takes the **top-ranked pair**. The returned `hind_legs_leave_teeter` anchor is the right-base trough immediately after that peak.

## [ANCHOR-TEETER-CONTACT] (large dogs)

The visual ANCHOR-TEETER-CONTACT (the first frame where the descending end of the teeter board touches the ground, after counter-clockwise tilt) corresponds in the IMU stream to the **left-base trough preceding the first qualifying acceleration peak following the first lull** — i.e. the dip just before the board-impact spike, when the dog has unloaded the high end and the descending end is about to slam down.

Pattern in the IMU (large dogs, `Amag_F`):

1. **Pre-teeter** + **Teeter ride**: as above.
2. **First lull**: brief quiet just before the board strikes the ground.
3. **Left-base trough**: the local minimum between the end of the lull and the next acceleration peak — this is the IMU correlate of TEETER-CONTACT (the moment the board is committed to the strike but the impact spike has not yet registered).
4. **Impact peak**: the `Amag_F` spike as the board hits the ground.
5. **Post-impact peaks**: dog dismount and stride peaks.

### Detection (large dogs)

Use `teeter_aligner_firstpeaktrough.py` with `strategy="large"` (or `"auto"` for `Sass`, `Tigger`, `Zazu`). The aligner finds all `(lull, first-peak-after)` pairs and selects the **chronologically-first acceptable pair** (the first lull in time that has a qualifying peak after it — *not* the widest-lull pick used for small dogs). The returned `hind_legs_leave_teeter` anchor is the left-base trough between that lull's end and the peak.

Why the chronologically-first ranking: the widest-lull pair often falls on a later quiet between the dog's dismount and its first stride, which is too late for TEETER-CONTACT. The first qualifying lull-peak pair captures the board-impact event itself.

### Tunable constants used (`teeter_aligner_firstpeaktrough.detect_teeter_imu_anchors`)

| Constant | Default | Train value | Reason |
|---|---|---|---|
| `low_quantile` | 0.25 | 0.25 | (default) |
| `min_low_s` | 0.25 | 0.25 | (default) |
| `peak_distance_s` | 0.12 | 0.12 | (default) |
| `peak_prominence_scale` | 0.40 | **0.40** | Inherited from earlier `teeter_aligner.py` train phase. Suppresses small intermediate `Amag_F` bumps so the first qualifying post-lull peak is the impact event itself. Applied uniformly to small and large strategies. |
| `right_base_window_s` | 0.45 | 0.45 | (default) |

All other behaviour follows the script defaults — no per-dog overrides.

## Strategy auto-resolution

The aligner's `strategy="auto"` mode resolves the dog-size branch from the rep folder's first underscore-separated token:

- `KNOWN_SMALL_DOGS = {Arya, Vivi, Chester, Delta, Jyn, Kahlua}` → `"small"`
- `KNOWN_LARGE_DOGS = {Sass, Tigger, Zazu}` → `"large"`

Pass `strategy="small"` or `strategy="large"` explicitly for unknown dogs.
"""


SECTION_FIXED_IMU_ADJ = """
## FIXED+IMU-ADJ heuristics


### [ANCHOR-SPRING-OFF] (small dogs)

Common failure modes:
- A smaller peak occuring in the same lull region can outrank the true spring-off peak, or a lull-peak pair can be selected from a completely different region of the IMU. If a wrong region is picked, flag it in the storyboard and correct it visually.
- The residual error must be caught and corrected visually in the storyboard and subsequent refinement, not by numerical post-processing in the FIXED phase. Always visually verify the returned IMU point on the storyboard before accepting it.

Examples: See position of vertical red line in below images.
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Arya_Teeter_1_ANCHOR-SPRING-OFF_f1912_o2535.png
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Vivi_Teeter_1_ANCHOR-SPRING-OFF_f1968_o1695.png

### [ANCHOR-TEETER-CONTACT] (large dogs)

Common failure modes:
- A smaller peak occuring in the same lull region can outrank the true teeter-contact peak, or a lull-peak pair can be selected from a completely different region of the IMU. If a wrong region is picked, flag it in the storyboard and correct it visually.
- The residual error must be caught and corrected visually in the storyboard and subsequent refinement, not by numerical post-processing in the FIXED phase. Always visually verify the returned IMU point on the storyboard before accepting it.

Examples: See position of vertical red line in below images.
Iter3/teeter/Examples/ANCHOR-TEETER-CONTACT/Sass_Teeter_1_ANCHOR-TEETER-CONTACT_f2086_o15295.png
Iter3/teeter/Examples/ANCHOR-TEETER-CONTACT/Zazu_Teeter_1_ANCHOR-TEETER-CONTACT_f2210_o3387.png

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
