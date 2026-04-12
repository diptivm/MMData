## Improvement points:
* IMU detection
    * tune params
    * give plotting tool
* Visual anchor detection : 
    * give in-distribution training examples: one rep per dog-obstacle
* Refine correspondence of visual anchors to IMU anchors (esp. jump)
* **More heuristics for finer alignment : ex. stride phase**
* **Virtual IMU as a tool (for a deterministic script)**

## Full Dataset:
Total Unique Dogs:              23
Total Unique Obstacles:          7
Total Samples:                 682

Small: Arya, Cayenne, Delta, Jyn, Vivi \
Medium: Aeros, Derby, Goose, Jax, Kahlua, Nico, Raina, Rockett, Sass, Tigger, Zazu \
Large: Chester, Dolphin, Izzy, Noodle, Pizza, Revv, Rumchata 

Assume: 
1. DVM GT offset as good as CR (i.e. GT offset for any video is available). 
2. Human annotator's detection of visual anchor frames is perfect, and hence the translation from offset to {video_frame, row_idx} pair is correct

## Train Data
### Heuristics
Per obstacle, in some cases split by dog class
- Visual anchor (example frames and text description)
- IMU anchor ([example plot image showing corresponding alignment of visual anchor, and text description] -> script)

### Dog-wise distribution
* Dogs (6/23): Arya (black), Vivi (brown; unique gait), Sass (white), Tigger (black), Izzy (black), Dolphin (grey)
* 1 example (of 1-7) per obstacle (upto 7)

For each visual anchor:
Frame number for anchor

For each IMU anchor:
IMU index (through GT offset)

## Learning, from high to low level:
- Type of visual anchor used 
- Refine description for given visual anchor
- Refine correspondence of visual anchor to IMU anchor
- Detection of corresponding IMU anchor:
    - specific signal streams
    - anchor detection algorithm
    - weights for anchor detection
        - peaks found are a complex, non-linear function of the weights: trial and error

### Ideal (eventual):
- For a fixed set of visual anchors, and refined text description:
 - Learn weights for a VLM model to identify visual anchor frame among candidate frames in a contrastive-style approach; output a full set of visual anchor frames for a given video


## Test:
-  Other reps of same dogs
- All reps of other dogs