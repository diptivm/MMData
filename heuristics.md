# Heuristics 
These are guidelines used to visually align video to real IMU data, based on known motion characteristics of the dogs and some specific properties of each obstacle.

## General 
Since we only need to find a single time offset between the video and IMU streams, it is sufficient to obtain a single (or few) high-confidence indicator(s) of alignment between the two, which we will do using heuristics that are both general to dog motion and specific to each obstacle. We are interested in returning the most high-probability alignment offset, which best matches all heuristics.

The general heuristic is derived from what the pattern of the IMU should look like with the motion/ stride of the dog. When performing a galloping gait, a dog is reaching out with her front legs, catching up with the rear while contracting her body and then thrusting with the rear to extend the body again. We expect the peaks in the IMU graph to start growing at the thrusts from the rear legs (i.e. the base of a peak corresponds to when the rear legs are just starting to thrust), whereas the deceleration should start when the front legs start touching the ground (i.e. the front legs act to brake the motion, so the maximum of the peak should be when a front leg touches the ground). Anytime the dog is in free fall (a jump with all 4 legs off the ground), the IMU should read close to 0 for the duration of the jump. 

For every obstacle, use the relevant per-obstacle heuristics below for coarse alignment. Then, also verify fine alignment using this general heuristic of the rising and falling edges of the peaks roughly coinciding with rear legs thrusting and front legs landing, respectively, through the running motion.

In some obstacles, the dog may completely miss the obstacle and return to the start to retry. In this case, we can associate the failed attempts with some IMU peaks corresponding to running to the obstacle and running back to the start. However, we can primarily fallback to the motion characteristics of the retry segment to align the video to the IMU sequence, which should be similar to other reps.

## Obstacle specific
### Aframe
Jump over apex corresponds to near-0 reading. High peaks on the left and right correspond to jumping onto, and off, the Aframe.
Example:


