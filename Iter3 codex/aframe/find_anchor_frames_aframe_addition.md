Additions to `find_anchor_frames_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

The existing anchor-frame instructions produced the right reference frames on inspection of the four training example images; no correctness fix was required. The notes below are small disambiguation cues that would help when the examples are ambiguous.

## ANCHOR-APEX — procedure to avoid picking too early
The most common failure is picking the APEX frame too early — when the dog's front half has crossed the apex but the body center hasn't arrived yet. The existing warning ("don't pick too early") is not sufficient; use this procedure instead:

1. Find the frame where the dog's **front paws** first cross the apex peak.
2. **Advance at least 20–30 frames further** from that point.
3. Work **backward** from there. The correct APEX frame is where the dog's **hips/rear** are over the apex peak, not where the head or front legs are.
4. If choosing between two candidates, **always pick the later one**.

The dog's body center crosses the apex 20–40 frames after the front legs do at 240 fps. Anchoring to the rear half eliminates the early-selection bias.

Additional cue from blind re-picking on the four train reps:
- After filtering out early frames, there is often a short 2-4 frame band where the torso looks nearly horizontal around the peak.
- Within that band, pick the frame where the **rear half has just reached the apex** while the dog is **not yet clearly descending down the right ramp**.
- This avoids the two remaining failure modes:
  - still too early: front half centered but hips not yet at the peak
  - too late: body already biased onto the downslope side

## ANCHOR-JUMPON — front-paw contact, not shoulder crossing
Consistent across all four training examples: the anchor frame is the **first frame with any front-paw contact** on the on-ramp surface. Do NOT wait until the dog's shoulders or center of mass reach the ramp — that is several frames later.

## ANCHOR-JUMPOFF — first ground contact off the right side
The anchor is the first frame where the dog's front paws are **clearly touching the green floor surface** to the right of the aframe — NOT the ramp. Paws on the descent ramp do not count as "ground contact." The dog must have left the ramp and landed on the floor. Do not pick when the paws are still on the ramp or in the air. The common error is picking too early (paws still on the ramp or reaching toward the floor).

## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE — "legs close together"
- FIRST-STRIDE is the **earliest** frame where the gathered-legs pose is visible in the run-up to the aframe, not just any gathered-legs frame during warmup.
- LAST-STRIDE is the **latest** gathered-legs frame after the dog has left the aframe and is running away from it; stop searching once the dog exits frame or slows to a stop.
- Prefer frames where the hind and front legs are simultaneously close, not just one pair — it avoids off-by-one stride cycle errors.
