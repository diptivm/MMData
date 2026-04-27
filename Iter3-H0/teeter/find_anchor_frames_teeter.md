Read @Iter3/find_anchor_frames_general.md to understand how to find visual anchor frames given instructions.
The instructions for Obstacle_Name = "Teeter" are listed below for each visual anchor:

General setup (applies to all jump anchors below):
- The dog is stationary at first, then completes the teeter moving from right to left.
- Ignore the human.
- Always inspect a full frame first; dog position varies between reps. If helpful, you may inspect a crop after first checking the full frame, but do not rely on a crop alone, and do not reuse a crop region from another rep without verifying.


[ANCHOR-SPRING-OFF] [FIXED]
This anchor is only applicable to small dogs.
Target visual anchor: The frame where the dog's rear legs just lift off the teeter, after having completed the teeter obstacle
- Rear legs should be just off the teeter obstacle
- The front legs may either be in the air, or may already be touching the ground
- The target frame must come after the frame in which the front legs have taken off the teeter/ lost contact with the teeter

Examples: See pose of the dog in the below images:
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Arya_Teeter_1_ANCHOR-SPRING-OFF_f1912_o2535.png
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Vivi_Teeter_1_ANCHOR-SPRING-OFF_f1968_o1695.png


[ANCHOR-TEETER-CONTACT] [FIXED]
This anchor is only applicable to large dogs.
Target visual anchor: The first frame where the teeter has first made contact with the ground, after tilting counter-clockwise.
- This should be preceeded by frames in which the teeter is still suspended, with the left end hovering slightly above the ground
- After this frame, the teeter typically does not tilt/ move any further.

Examples: See pose of the teeter in the below images:
Iter3/teeter/Examples/ANCHOR-TEETER-CONTACT/Sass_Teeter_1_ANCHOR-TEETER-CONTACT_f2086_o15295.png  
Iter3/teeter/Examples/ANCHOR-TEETER-CONTACT/Zazu_Teeter_1_ANCHOR-TEETER-CONTACT_f2210_o3387.png

