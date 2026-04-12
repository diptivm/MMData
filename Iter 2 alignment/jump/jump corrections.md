Arya:
1. Good video and IMU anchors
   <details><summary>Image</summary>

   ![Arya_Jump_1](../../Verif2/jump/Arya/Arya_Jump_1_anchor_pairs.png)

   </details>
2. Video frame is a stride too early. Therefore, launch is followed by a stride before the actual jump which shouldn't be. The "midair" frame shows the dog very close to the ground rather than above the jump obstacle. First contact and gathered frames are still to the right of the obstacle. They should both be on the left side of the obstacle. [Corrected Video Frame: ]
   <details><summary>Image</summary>

   ![Arya_Jump_2](../../Verif2/jump/Arya/Arya_Jump_2_anchor_pairs.png)

   </details>
3. Good video and IMU anchors.
   <details><summary>Image</summary>

   ![Arya_Jump_3](../../Verif2/jump/Arya/Arya_Jump_3_anchor_pairs.png)

   </details>
4. [IMU anchor misleading] Good video anchors. IMU anchor found the trailing edge of the signal
   <details><summary>Image</summary>

   ![Arya_Jump_4](../../Verif2/jump/Arya/Arya_Jump_4_anchor_pairs.png)

   </details>
5. Launch video anchor is correct but the remaining 3 video anchors are too early. IMU anchors are good.
   <details><summary>Image</summary>

   ![Arya_Jump_5](../../Verif2/jump/Arya/Arya_Jump_5_anchor_pairs.png)

   </details>
6. [IMU anchor misleading] Good video anchors. IMU anchor found the trailing edge of the signal
   <details><summary>Image</summary>

   ![Arya_Jump_6](../../Verif2/jump/Arya/Arya_Jump_6_anchor_pairs.png)

   </details>

Sass:
1. Launch frame is slightly late; IMU anchor would be close to correct for corrected launch frame. Remaining video anchor frames and IMU frames are good.
   <details><summary>Image</summary>

   ![Sass_Jump_1](../../Verif2/jump/Sass/Sass_Jump_1_anchor_pairs.png)

   </details>
2. Launch frame is slightly late; IMU anchor would be close to correct for corrected launch frame. Midair video anchor frame and IMU frame are good. First contact and gathered video anchor frames are too late, but IMU anchors are good.
   <details><summary>Image</summary>

   ![Sass_Jump_2](../../Verif2/jump/Sass/Sass_Jump_2_anchor_pairs.png)

   </details>

Tigger:
1. [IMU too short] Launch, midair frames are good. First contact and gathered frames are slighlty late.
   <details><summary>Image</summary>

   ![Tigger_Jump_1](../../Verif2/jump/Tigger/Tigger_Jump_1_anchor_pairs.png)

   </details>
2. [IMU too short] Visual anchor frames are good. 
   <details><summary>Image</summary>

   ![Tigger_Jump_2](../../Verif2/jump/Tigger/Tigger_Jump_2_anchor_pairs.png)

   </details>
3. [IMU anchor misleading] Launch, midair frames are good. First contact and gathered frames are slighlty late. IMU anchor found leading edge of signal.
   <details><summary>Image</summary>

   ![Tigger_Jump_3](../../Verif2/jump/Tigger/Tigger_Jump_3_anchor_pairs.png)

   </details>
4. [IMU anchor misleading] Video frames are good.IMU anchor found leading edge of signal.
   <details><summary>Image</summary>

   ![Tigger_Jump_4](../../Verif2/jump/Tigger/Tigger_Jump_4_anchor_pairs.png)

   </details>
5. [IMU anchor misleading] Launch, midair frames are good. First contact and gathered frames are slighlty late.
   <details><summary>Image</summary>

   ![Tigger_Jump_5](../../Verif2/jump/Tigger/Tigger_Jump_5_anchor_pairs.png)

   </details>
6. Launch, midair frames are good. First contact and gathered frames are slighlty late. IMU frames are good.
   <details><summary>Image</summary>

   ![Tigger_Jump_6](../../Verif2/jump/Tigger/Tigger_Jump_6_anchor_pairs.png)

   </details>

Vivi:
1. Good video and IMU anchors
   <details><summary>Image</summary>

   ![Vivi_Jump_1](../../Verif2/jump/Vivi/Vivi_Jump_1_anchor_pairs.png)

   </details>
2. [IMU anchor misleading] Launch video frame is close to correct but remaining frames are much too early. Midair frame is selected as before launch frame which is impossible. First contact and gathered frames are on the far right of the obstacle. They should be on the left after the dog has already crossed the osbtacle. IMU found the traiiling edge of the signal.
   <details><summary>Image</summary>

   ![Vivi_Jump_2](../../Verif2/jump/Vivi/Vivi_Jump_2_anchor_pairs.png)

   </details>
3. Launch and midair video frames are a stride too early. The remianing video frames are close. IMU anchors are all good.
   <details><summary>Image</summary>

   ![Vivi_Jump_3](../../Verif2/jump/Vivi/Vivi_Jump_3_anchor_pairs.png)

   </details>
4. Launch and midair video frames are half a stride too early. The remianing video frames are just slightly late. IMU anchors are all good.
   <details><summary>Image</summary>

   ![Vivi_Jump_4](../../Verif2/jump/Vivi/Vivi_Jump_4_anchor_pairs.png)

   </details>
5. [IMU anchor misleading] Launch video frame is a stride too early. The remianing video frames are close. IMU anchors are good except the gathered anchor which seems to be closer to the second peak after the trough perhaps due ot the averaging of IMU and Gyro signals.
   <details><summary>Image</summary>

   ![Vivi_Jump_5](../../Verif2/jump/Vivi/Vivi_Jump_5_anchor_pairs.png)

   </details>
6. Launch video frame is a stride too early. The remianing video frames are close. IMU anchors are all good.
   <details><summary>Image</summary>

   ![Vivi_Jump_6](../../Verif2/jump/Vivi/Vivi_Jump_6_anchor_pairs.png)

   </details>

Zazu:
1. Launch and midair video frames are good. First contact frame is slightly too early and gathered frame is much too early. IMU anchors are all good
   <details><summary>Image</summary>

   ![Zazu_Jump_1](../../Verif2/jump/Zazu/Zazu_Jump_1_anchor_pairs.png)

   </details>
2. Launch frame is late, closer to midair. Midair frame is good. First contact and gathered frames are slightly late?? IMU anchors are good
   <details><summary>Image</summary>

   ![Zazu_Jump_2](../../Verif2/jump/Zazu/Zazu_Jump_2_anchor_pairs.png)

   </details>
3. Launch frame is much too late, closer to midair. Midair, first contact and gathered frames are slightly too late. IMU anchors are good 
   <details><summary>Image</summary>

   ![Zazu_Jump_3](../../Verif2/jump/Zazu/Zazu_Jump_3_anchor_pairs.png)

   </details>
4. Video frames are good; launch frame could be slightly earlier. IMU frames are good.
   <details><summary>Image</summary>

   ![Zazu_Jump_4](../../Verif2/jump/Zazu/Zazu_Jump_4_anchor_pairs.png)

   </details>
5. Launch frame is late, closer to midair. Midair frame is good. First contact and gathered frames are slightly late?? IMU anchors are good
   <details><summary>Image</summary>

   ![Zazu_Jump_5](../../Verif2/jump/Zazu/Zazu_Jump_5_anchor_pairs.png)

   </details>
6. Launch frame is late, closer to midair. Midair frame is good. First contact and gathered frames are slightly late?? IMU anchors are good
   <details><summary>Image</summary>

   ![Zazu_Jump_6](../../Verif2/jump/Zazu/Zazu_Jump_6_anchor_pairs.png)

   </details>

 


 
 
 
