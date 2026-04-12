Find the anchor frame corresponding to the dog stepping off the teeter obstacle. A teeter obstacle rep consists of the dog jumping on the teeter and walking across it from right to left to climb it. Once the dog crosses the tipping point, the teeter tilts from pointing upwards to horizontal to pointing downwards and hitting the ground.

Use two different visual-anchor strategies depending on dog size:

1. Small dogs like Arya and Vivi:
Find the 3 jump-off anchors:
- `4` = dog about to jump off teeter
- `5` = dog stepped off teeter
- `6` = hind legs leave teeter

2. Large dogs like Sass, Tigger, and Zazu:
Do not use the 3 jump-off anchors as the main alignment target. Instead, find a single anchor:
- `lowest point after tilt` = the lowest point of the dog's head after the teeter has fully tilted and hit the ground. The front paws may already be slightly off the teeter.

See the below progression on example frames:
Arya:
Arya-1 - Dog reached highest point on teeter, just before teeter tilt
Arya-2-Dog on horizontal teeter
Arya-3-Teeter finished tilting, dog facing downwards
Arya-4-Dog about to jump off teeter
Arya-5-Dog stepped off teeter
Arya-6-Hind legs leave teeter

Delta:
Delta-1-Dog reached highest point on teeter, just before teeter tilt
Delta-2-Dog on horizontal teeter
Delta-3-Teeter finished tilting, dog facing downwards
Delta-4-Dog about to jump off teeter
Delta-5-Dog stepped off teeter
Delta-6-Hind legs leave teeter

Izzy:
Izzy-1-Dog reached highest point on teeter, just before teeter tilt
Izzy-2-Dog on horizontal teeter
Izzy-3-Teeter finished tilting, dog facing downwards
Izzy-4-Dog about to jump off teeter
Izzy-5-Dog stepped off teeter
Izzy-6-Hind legs leave teeter

In the above examples we are primarily interested in finding `6` for small dogs, but it is also useful to mark `5` and `4`. It is also useful to roughly identify the region from `1-3` (dog reaches highest point just before teeter tilt to teeter finished tilting).

Note that frames 1-5 must happen in that order.

Important notes to avoid common mistakes:

1. Early false starts are common.
For both small and large dogs, do not lock onto the first frame where the dog merely looks lower or more forward. A dog may appear ready to leave the teeter and then continue riding it for many more frames.

2. Small-dog `about to jump off` must be the last frame with all four legs still on the teeter.
After this frame, the front legs lift off and the body leans forward. If there is still another full support phase on the board after your chosen frame, your anchor is too early.

3. Small-dog `stepped off` must show the front paws on the ground and bearing weight.
This is not just the first moment the paws brush the ground. The frame should show clear support on the ground.

4. Small-dog `hind legs leave teeter` must be later than you first think.
Choose the frame where the hind legs are no longer supported by the teeter. The hind legs may be in the air or already on the ground, but they should no longer be planted on the board.

5. For small dogs, accuracy matters more than frame-precision.
A frame within about `+-5` to `+-10` frames of the true event is acceptable if it captures the correct physical phase. Avoid picking a precise but systematically early frame.

6. Large dogs should usually use a single `lowest point after tilt` anchor.
For Sass, Tigger, and Zazu, the dog is often already almost off the teeter once it has fully tipped. The most stable visual anchor is the lowest point of the dog's head after tilt completion, not the 3 jump-off anchors.

7. `Lowest point after tilt` should be after the board has fully tipped and hit the ground.
This anchor is usually close to the point where the teeter has just bottomed out. The dog's head is at its lowest visible point, and the front paws may be partly or fully off the board.

8. Use frames 1-3 only as context, not as alignment anchors.
They define the approach to the post-tilt region and help avoid choosing a frame from too early in the teeter cycle.

9. Large dogs may dwell at the bottom of the teeter before stepping off.
The `lowest point after tilt` anchor may not be the lowest point of the head on the teeter itself, but rather the lowest point of the head/neck after the dog has committed to leaving. If the dog dwells at the bottom, the step-off frame and lowest neck height may occur much later than the initial lowest-on-teeter moment.

10. Large dogs sometimes lower their head while still on the teeter base.
This head-dip can look like a post-tilt anchor but is actually a pre-exit posture. The true anchor should capture the lowest neck point closer to when the dog actually steps off or has just stepped off.

Reference corrections learned from reviewed reps:

Small dogs:
- `Vivi_Teeter_1`: the original 3 anchors were too early; a better sequence is around `1940, 1990, 2020`.
- `Vivi_Teeter_2`: a better sequence is around `1110, 1140, 1190`.
- `Arya_Teeter_2`: original video anchors much too early. Corrected: `[2390, 2410, 2440]`.
- `Arya_Teeter_3`: the earlier sequence was too early; a better sequence is around `2060, 2090, 2120`.
- `Arya_Teeter_5`: the later jump-off region is the correct one; a better sequence is around `500, 530, 560`. Original was much too early; corrected: `[2980, 3000, 3020]` (note: the `500, 530, 560` reference above was from an earlier correction round; `2980, 3000, 3020` is the final verified correction).

Large dogs:
- `Sass_Teeter_1`: an apparent earlier jump-off region was a false start; dog lowers head while at teeter base. Corrected `lowest point after tilt` anchor: `2230`.
- `Sass_Teeter_2`: original video frame too early. Corrected: `1930`.
- `Sass_Teeter_3`: original video frame too early. Corrected: `1600`.
- `Sass_Teeter_4`: dog lowers head while at teeter base; lowest height around frame `1940`. Corrected: `1940`.
- `Tigger_Teeter_1`: dog dwells on teeter then jumps off later. Corrected: `2060`.
- `Tigger_Teeter_2`: slightly too early. Corrected: `1650`.
- `Tigger_Teeter_3`: close as-is.
- `Tigger_Teeter_4`: close as-is; pressure trough detected slightly late.
- `Zazu_Teeter_1`: close as-is.
- `Zazu_Teeter_2`: close as-is.
- `Zazu_Teeter_3`: video frame much too early. Corrected: `2070`.
- `Zazu_Teeter_4`: dog dwells at bottom; step-off frame is `1930`, lowest neck height around `1990`. Corrected: `1990`.
