Iterate over each folder in @"720sync" with name containing "_Aframe_".

In each such folder:
- Find the video named like @"repn_aframe_name_full_720p.mp4".
- Take screenshots at candidate frame numbers. You may use @view_video_frame.py if helpful.
- Return the frame number where the dog is jumping over the Aframe apex.
- Save the screenshot for the selected frame number.

Use @Examples/Examples-Aframe/In Jump over Aframe apex.png as the main visual reference.

Target visual anchor:
- The dog is in jump over the Aframe.
- The dog's body is nearly horizontal.
- The center of the dog's body is approximately above the center of the Aframe obstacle.
- Ignore the human.

Important notes to avoid common mistakes:

1. The most common failure is choosing the frame too early.
- In many corrected reps, the selected frame underestimated the true apex frame.
- If the dog is still clearly rising into the jump, the frame is too early.

2. Prefer the nearly horizontal body posture.
- The best apex frame is usually slightly later than the first plausible airborne frame.
- Wait until the dog's torso looks level or close to level over the apex.

3. The body center should be over the apex, not just the front half.
- Do not choose a frame where only the head or front legs have reached the apex area.
- The jump anchor should correspond to the dog's main body mass crossing the apex.

4. Avoid frames that are still on the upslope side.
- If the dog still looks biased toward the ascending side of the Aframe, move later.
- The correct frame is often one of the next few frames.

5. Slightly late is often better than clearly early.
- Review corrections showed that early picks were the dominant error source.
- A frame where the body is horizontal and centered is preferable to an earlier frame with a steeper upward body angle.

6. Pressure-dip alignment is often already close if the video frame is corrected.
- In many reps, the main offset error came from the visual frame rather than the pressure dip.
- So visual frame choice should prioritize the true horizontal-over-apex posture.

Helpful examples from corrected reps:
- `Arya_Aframe_3`: corrected apex frame around `1119`
- `Arya_Aframe_4`: corrected apex frame around `1020`
- `Sass_Aframe_1`: corrected apex frame around `1780`
- `Tigger_Aframe_1`: corrected apex frame around `1646`
- `Vivi_Aframe_1`: corrected apex frame around `1188`
- `Zazu_Aframe_4`: corrected apex frame around `1175`
