Additions to `find_anchor_frames_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

The existing anchor-frame instructions produced the right reference frames on inspection of the four training example images; no correctness fix was required. The notes below are small disambiguation cues that would help when the examples are ambiguous.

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

