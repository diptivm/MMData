Read @Iter3/find_anchor_frames_general.md to understand how to find visual anchor frames given instructions.
The instructions for Obstacle_Name = "Aframe" are listed below for each visual anchor:

[ANCHOR-APEX] [FIXED]
Target visual anchor:
- The dog is in jump over the Aframe.
- The dog's body is nearly horizontal.
- The center of the dog's body is approximately above the center of the Aframe obstacle.

Important notes to avoid common mistakes:
1. The most common failure is choosing the frame too early.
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
- A frame where the body is horizontal and centered is preferable to an earlier frame with a steeper upward body angle.

Examples: See pose of the dog in the below images:
Iter3/aframe/Examples/ANCHOR-APEX/arya/Arya_Aframe_1_ANCHOR-APEX_f1131_o1065.png
Iter3/aframe/Examples/ANCHOR-APEX/sass/Sass_Aframe_1_ANCHOR-APEX_f1793_o15045.png
Iter3/aframe/Examples/ANCHOR-APEX/vivi/Vivi_Aframe_1_ANCHOR-APEX_f1203_o2700.png
Iter3/aframe/Examples/ANCHOR-APEX/zazu/Zazu_Aframe_1_ANCHOR-APEX_f1600_o7850.png

[ANCHOR-JUMPON] [RELATIVE]
Target visual anchor:
- One or both of the dog's front paws have made contact with the Aframe on-ramp for the first time, at the end of the jump onto the Aframe
- The dog is approaching the Aframe from the left, with body angled slightly upward in the jump

Examples: See pose of the dog in the below images:
Iter3/aframe/Examples/ANCHOR-JUMPON/arya/Arya_Aframe_1_ANCHOR-JUMPON_f952_o1065.png
Iter3/aframe/Examples/ANCHOR-JUMPON/sass/Sass_Aframe_1_ANCHOR-JUMPON_f1631_o15045.png
Iter3/aframe/Examples/ANCHOR-JUMPON/vivi/Vivi_Aframe_1_ANCHOR-JUMPON_f1029_o2700.png
Iter3/aframe/Examples/ANCHOR-JUMPON/zazu/Zazu_Aframe_1_ANCHOR-JUMPON_f1429_o7850.png

[ANCHOR-JUMPOFF] [RELATIVE]
Target visual anchor:
- One or both of the dog's front paws have made contact with the ground on the right side of the Aframe for the first time, at the end of the descent off of the Aframe
- The dog has finished crossing the Aframe and is descending off it, with body angled slightly downward 

Examples: See pose of the dog in the below images:
Iter3/aframe/Examples/ANCHOR-JUMPOFF/arya/Arya_Aframe_1_ANCHOR-JUMPOFF_f1319_o1065.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/sass/Sass_Aframe_1_ANCHOR-JUMPOFF_f2032_o15045.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/vivi/Vivi_Aframe_1_ANCHOR-JUMPOFF_f1416_o2700.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/zazu/Zazu_Aframe_1_ANCHOR-JUMPOFF_f1803_o7850.png

[ANCHOR-FIRST-STRIDE] [STRIDE]
Target visual anchor: The first frame in which the dog's legs appear close together.
Examples: See pose of the dog in the below images:
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/arya/Arya_Aframe_1_ANCHOR-FIRST-STRIDE_f770_o1065.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/sass/Sass_Aframe_1_ANCHOR-FIRST-STRIDE_f1493_o15045.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/vivi/Vivi_Aframe_1_ANCHOR-FIRST-STRIDE_f905_o2700.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/zazu/Zazu_Aframe_1_ANCHOR-FIRST-STRIDE_f1359_o7850.png


[ANCHOR-LAST-STRIDE] [STRIDE]
Target visual anchor: The last frame in which the dog's legs appear close together.

Examples: See pose of the dog in the below images:
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/arya/Arya_Aframe_1_ANCHOR-LAST-STRIDE_f1393_o1065.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/sass/Sass_Aframe_1_ANCHOR-LAST-STRIDE_f2361_o15045.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/vivi/Vivi_Aframe_1_ANCHOR-LAST-STRIDE_f1492_o2700.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/zazu/Zazu_Aframe_1_ANCHOR-LAST-STRIDE_f2029_o7850.png