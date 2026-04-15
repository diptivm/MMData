Additions to `find_anchor_frames_aframe.md` learned during the Train phase on first-rep examples for [Arya, Sass, Vivi, Zazu].

The existing anchor-frame instructions produced the right reference frames on inspection of the four training example images; no correctness fix was required. The notes below are small disambiguation cues that would help when the examples are ambiguous.

## ANCHOR-APEX — stricter definition of "body center over apex"
The existing rule ("nearly horizontal body, body center over apex") is correct but can be satisfied by a small range of consecutive frames in a 240 fps video. To pick one frame consistently:
- Use the dog's **shoulder-to-hip midpoint** (approximate center of mass) as the reference point, not the overall silhouette centroid — the tail and legs add noise.
- Of the frames where the midpoint is directly above the apex peak, prefer the one whose torso tilt is **closest to horizontal**, breaking ties by the earlier frame.

## ANCHOR-JUMPON — front-paw contact, not shoulder crossing
Consistent across all four training examples: the anchor frame is the **first frame with any front-paw contact** on the on-ramp surface. Do NOT wait until the dog's shoulders or center of mass reach the ramp — that is several frames later.

## ANCHOR-JUMPOFF — first ground contact off the right side
Symmetric to JUMPON: **first frame with any front-paw ground contact** on the right side of the aframe. In some videos the dog lands with both front paws nearly simultaneously (Arya, Zazu) and in others the leading paw touches clearly first (Sass, Vivi). Either way, the anchor is the first-contact frame.

## ANCHOR-FIRST-STRIDE / ANCHOR-LAST-STRIDE — "legs close together"
- FIRST-STRIDE is the **earliest** frame where the gathered-legs pose is visible in the run-up to the aframe, not just any gathered-legs frame during warmup.
- LAST-STRIDE is the **latest** gathered-legs frame after the dog has left the aframe and is running away from it; stop searching once the dog exits frame or slows to a stop.
- Prefer frames where the hind and front legs are simultaneously close, not just one pair — it avoids off-by-one stride cycle errors.
