Read @Iter3/Alignment Process.md to understand how to align visual anchor frames to IMU points based on heuristics.
The heuristics for Obstacle_Name = "Aframe" are listed below for each anchor type.
The order of these anchors in the IMU plot should be ANCHOR-FIRST-STRIDE ->  ANCHOR-JUMPON -> ANCHOR-APEX -> ANCHOR-JUMPOFF -> ANCHOR-LAST-STRIDE
The below storyboards provide an overview of IMU anchor corerspondence to all visual anchors for a rep, in sequence:
Storyboard examples for Afame alignment (visual anchor frame to IMU point):

Each storyboard shows, from left to right, the video frames and IMU plot location for all anchor events in sequence for a single rep. Vertical red lines denote the anchor location in the IMU plot corresponding to the visual anchor frame.

- Arya_Aframe_1:
  ![Arya_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Arya_Aframe_1_storyboard.png)

- Sass_Aframe_1:
  ![Sass_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Sass_Aframe_1_storyboard.png)

- Vivi_Aframe_1:
  ![Vivi_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Vivi_Aframe_1_storyboard.png)

- Zazu_Aframe_1:
  ![Zazu_Aframe_1_storyboard.png](Iter3/aframe/Examples/Storyboard/Zazu_Aframe_1_storyboard.png)


[ANCHOR-APEX] [FIXED]
The apex frame should correspond to a minima in the pressure curve, that also coincides with a very low-acceleration period, since the dog is in free fall at a height.

How `aframe_aligner.py` finds this point: it calls `find_peaks` on the negated `Pressure_F` curve to enumerate local minima, sorts them by depth (deepest first), and takes the top 3. For each candidate in depth order, it checks whether the filtered accel magnitude `Amag_F` at that index is below `mean(Amag_F) - 0.5 * std(Amag_F)` — the "much lower than average accel" criterion. The first candidate that satisfies this is returned; if none do, it falls back to the deepest pressure dip.
Common failure mode: a deep pressure dip elsewhere in the trimmed window can out-rank the true apex dip. Always visually verify that the returned apex point sits where you'd expect it in the activity sequence.

Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-APEX/arya/Arya_Aframe_1_ANCHOR-APEX_f1131_o1065.png
Iter3/aframe/Examples/ANCHOR-APEX/sass/Sass_Aframe_1_ANCHOR-APEX_f1793_o15045.png
Iter3/aframe/Examples/ANCHOR-APEX/vivi/Vivi_Aframe_1_ANCHOR-APEX_f1203_o2700.png
Iter3/aframe/Examples/ANCHOR-APEX/zazu/Zazu_Aframe_1_ANCHOR-APEX_f1600_o7850.png

[ANCHOR-JUMPON] [RELATIVE]
The jump-on anchor frame should correspond to the base of a peak in the acceleration curve.
Examples: See position of the vertical red line in the below images:
Iter3/aframe/Examples/ANCHOR-JUMPON/arya/Arya_Aframe_1_ANCHOR-JUMPON_f952_o1065.png
Iter3/aframe/Examples/ANCHOR-JUMPON/sass/Sass_Aframe_1_ANCHOR-JUMPON_f1631_o15045.png
Iter3/aframe/Examples/ANCHOR-JUMPON/vivi/Vivi_Aframe_1_ANCHOR-JUMPON_f1029_o2700.png
Iter3/aframe/Examples/ANCHOR-JUMPON/zazu/Zazu_Aframe_1_ANCHOR-JUMPON_f1429_o7850.png


[ANCHOR-JUMPOFF] [RELATIVE]
The jump-off anchor frame should correspond to the base of a peak in the acceleration curve.
Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-JUMPOFF/arya/Arya_Aframe_1_ANCHOR-JUMPOFF_f1319_o1065.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/sass/Sass_Aframe_1_ANCHOR-JUMPOFF_f2032_o15045.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/vivi/Vivi_Aframe_1_ANCHOR-JUMPOFF_f1416_o2700.png
Iter3/aframe/Examples/ANCHOR-JUMPOFF/zazu/Zazu_Aframe_1_ANCHOR-JUMPOFF_f1803_o7850.png

[ANCHOR-FIRST-STRIDE]
In the dog's running motion, the first stride frame where dog's legs are gathered close, should correspond to a peak in the acceleration plot.
The dog's strides are periodic so no absolute location for the peaks is specified.
Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/arya/Arya_Aframe_1_ANCHOR-FIRST-STRIDE_f770_o1065.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/sass/Sass_Aframe_1_ANCHOR-FIRST-STRIDE_f1493_o15045.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/vivi/Vivi_Aframe_1_ANCHOR-FIRST-STRIDE_f905_o2700.png
Iter3/aframe/Examples/ANCHOR-FIRST-STRIDE/zazu/Zazu_Aframe_1_ANCHOR-FIRST-STRIDE_f1359_o7850.png
    

[ANCHOR-LAST-STRIDE]
In the dog's running motion, the last stride frame where dog's legs are gathered close, should correspond to a peak in the acceleration plot.
The dog's strides are periodic so no absolute location for the peaks is specified.
Examples: See position of vertical red line in below images.
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/arya/Arya_Aframe_1_ANCHOR-LAST-STRIDE_f1393_o1065.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/sass/Sass_Aframe_1_ANCHOR-LAST-STRIDE_f2361_o15045.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/vivi/Vivi_Aframe_1_ANCHOR-LAST-STRIDE_f1492_o2700.png
Iter3/aframe/Examples/ANCHOR-LAST-STRIDE/zazu/Zazu_Aframe_1_ANCHOR-LAST-STRIDE_f2029_o7850.png