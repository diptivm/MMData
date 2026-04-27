Read @Iter3/find_anchor_frames_general.md to understand how to find visual anchor frames given instructions.
The instructions for Obstacle_Name = "Teeter" are listed below for each visual anchor:

General setup (applies to all jump anchors below):
- The dog is stationary at first, then completes the teeter moving from right to left.
- Ignore the human.
- Always inspect a full frame first; dog position varies between reps. If helpful, you may inspect a crop after first checking the full frame, but do not rely on a crop alone, and do not reuse a crop region from another rep without verifying.

[ANCHOR-LOWEST-POINT] [FIXED]
Target visual anchor: The first frame where all four of the dog's legs have touched the ground, after the dog has descended on the other side of the teeter.
- All 4of the dog's legs should be off the teeter obstacle
- The target frame will be preceeded by frames in which the dog's rear legs are mid-air, in the process of landing on the ground from a jump off the teeter.
- The target frame must come after the frame in which the dog's front legs have made contact with the ground

Examples: See pose of the dog in the below images:
Iter3/teeter/Examples/ANCHOR-LOWEST-POINT/arya/Arya_Teeter_1_ANCHOR-LOWEST-POINT_f1955_o2535.png
Iter3/teeter/Examples/ANCHOR-LOWEST-POINT/sass/Sass_Teeter_1_ANCHOR-LOWEST-POINT_f2377_o15295.png
Iter3/teeter/Examples/ANCHOR-LOWEST-POINT/vivi/Vivi_Teeter_1_ANCHOR-LOWEST-POINT_f2016_o1696.png
Iter3/teeter/Examples/ANCHOR-LOWEST-POINT/zazu/Zazu_Teeter_1_ANCHOR-LOWEST-POINT_f2514_o3387.png

[ANCHOR-SPRING-OFF] [FIXED]
Target visual anchor: The frame where the dog's rear legs just lift off the teeter, after having completed the teeter obstacle
- Rear legs should be just off the teeter obstacle
- The front legs may either be in the air, or may already be touching the ground
- The target frame must come after the frame in which the front legs have taken off the teeter/ lost contact with the teeter

Examples: See pose of the dog in the below images:
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Arya_Teeter_1_ANCHOR-SPRING-OFF_f1912_o2535.png
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Sass_Teeter_1_ANCHOR-SPRING-OFF_f2346_o15295.png
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Vivi_Teeter_1_ANCHOR-SPRING-OFF_f1968_o1695.png
Iter3/teeter/Examples/ANCHOR-SPRING-OFF/Zazu_Teeter_1_ANCHOR-SPRING-OFF_f2489_o3387.png



