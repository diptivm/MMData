# Heuristics 
These are guidelines used to visually align video to real IMU data, based on known motion characteristics of the dogs and some specific properties of each obstacle.

## General 
Since we only need to find a single time offset between the video and IMU streams, it is sufficient to obtain a single (or few) high-confidence indicator(s) of alignment between the two, which we will do using heuristics that are both general to dog motion and specific to each obstacle. We are interested in returning the most high-probability alignment offset, which best matches all heuristics.

The general heuristic is derived from what the pattern of the IMU should look like with the motion/ stride of the dog. When performing a galloping gait, a dog is reaching out with her front legs, catching up with the rear while contracting her body and then thrusting with the rear to extend the body again. We expect the large peaks in the IMU graph to start growing at the thrusts from the rear legs (i.e. the base of a peak corresponds to when the rear legs are just starting to thrust). At the end of the thrust stroke with the rear legs, the meaximum of a peak is reached, after which the dog stops accelerating further. 
When the front legs start touching the ground a smaller peak can start as the body leans forward with the neck and the rear legs catch up with the front. Anytime the dog is in free fall (a jump with all 4 legs off the ground), the IMU should read close to 0 for the duration of the jump. 
See examples in the `Examples/Examples-General/` folder for visual alignment guides, particularly focusing on the dog's pose and the corresponding position indicator (white line) on the IMU plot:
- `Rear legs about to thrust off.png` — base of a peak, rear legs beginning thrust
- `Max thrust stroke of rear legs reached.png` — peak maximum, end of rear leg thrust
- `Launched in mid-air after rear leg thrust stroke.png` — dog airborne after thrust. Acceleration is decreasing.
- `First contact of front legs with ground after gallop.png` — dog continues to decelerate
- `Second contact of rear leg with ground after gallop.png` — end of the decelaration - and start of a smaller peak
- 'Max of smaller peak as rear legs catch up.png'

For every obstacle, use the relevant per-obstacle heuristics below for coarse alignment. Then, also verify fine alignment using this general heuristic of the rising and falling edges of the peaks roughly coinciding with rear legs thrusting and front legs landing, respectively, through the running motion.

In some obstacles, the dog may completely miss the obstacle and return to the start to retry. In this case, we can associate the failed attempts with some IMU peaks corresponding to running to the obstacle and running back to the start. However, we can primarily fallback to the motion characteristics of the retry segment to align the video to the IMU sequence, which should be similar to other reps.

## Obstacle specific
### Aframe
Jump over apex corresponds to near-0 reading. High peaks on the left and right correspond to jumping onto, and off, the Aframe.

See examples in `Examples/Examples-Aframe/`, particularly focusing on the dog's pose and the corresponding position indicator (white line) on the IMU plot: 
- `Start of jump to Aframe.png` - base of a large IMU peak
- `Peak acceleration in jump to Aframe-rear legs about to lift off.png` - max of IMU peak
- `Right before small jump over Aframe apex.png` - Acceleration is about to become very small for a time period as the dog is briefly airborne
- `In Jump over Aframe apex.png` - Dog in jump
- `First contact on downslope after jump over apex.png` - Acceleration magnitude is about to rise again
- `About to jump off Aframe.png` - Base of peak as Rear legs about to thrust
- `Peak acceleration in jump off Aframe - rear legs about to lift off.png` - Peak acceleration reached as the end of the rear legs' thrust stroke is reached
- `Mid air in jump off Aframe.png` - Accleration is decreasing right after the rear legs have lifted off
- `First contact after jump off Aframe.png` - Acceleration still decreasing
- `Second leg contact after jump off Aframe.png` - Min of peak
