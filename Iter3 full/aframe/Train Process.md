1. Read Iter3/find_anchor_frames_general.md to understand how to find anchor frames
2. Read Iter3/aframe/find_anchor_frames_aframe.md for instructions for finding visual anchor frames specific to the Aframe obstacle
3. Read Iter3/Alignment Process.md to understand how to proceed with the alignment process. **Whenever you refer to `Alignment Process.md`, also read `Iter3/Alignment Process Additions.md` alongside it — the additions file sharpens the phased protocol and must be applied in every phase.**
4. Read Iter3/aframe/alignment_heuristics_aframe.md for alignment heuristics specific to the Aframe obstacle.
5. TRAIN PHASE: For the dogs in the train set - [Arya, Vivi, Sass, Zazu], focus on the first Aframe rep only:
    5.1 We already have the frame numbers for these first reps from the examples. If you were applying Iter3/aframe/find_anchor_frames_aframe.md to search for these frame numbers, would you make any changes to the instructions for finding visual anchors to arrive at these results? Record any helpful additions in Iter3/aframe/find_anchor_frames_aframe_addition.md. 
    5.2 We already have the IMU points for the visual anchors for these reps from the examples. Refine any constants in the Iter3/aframe/aframe_aligner.py if helpful to arrive at better starting candidate offsets. However, note than an error of 100ms is acceptable from the numerical script phase so do not overfit to the given examples if the error is satisfactory. Do not changed the logic of the aligner script; just the constants if necessary.
    5.3 If you were applying Iter3/aframe/alignment_heuristics_aframe.md to search for these IMU points, would you make any changes to the alignment heuristics to arrive at these results? Record any helpful additions in Iter3/aframe/alignment_heuristics_aframe_additions.md.  
    5.4 Any time a candidate offset is proposed or modified, save a storyboard in the Results folder under Train/ subfolder.

6. VALIDATION PHASE: Now focus on the second rep for dogs in the train set - [Arya, Vivi, Sass, Zazu]. You may use the original instruction and heuristic files, plus the additional ones created in the train process find_anchor_frames_aframe_addition.md and alignment_heuristics_aframe_additions.md. Do not modify any of the files or tuning constants for this phase. 
    6.1 First find all visual anchors, and record their frame numbers in the respective columns in Iter3/aframe/Results/Aframe Alignment Results.csv
    6.2 Then optimize for IMU points for those visual anchors and record IMU times in ms, and the Offset in the respective columns in Iter3/aframe/Results/Aframe Alignment Results.csv.  
    6.3 Only after computing the offsets, obtain the ground truth offset for each {dog_name}_Aframe_2 rep from Iter3/Ground Truth Manual Alignments. Do not look at the Ground Truth Offsets at any step before this.
    6.4 Compute and record the error in ms from the Ground Truth Offset as (offset_ms - ground truth offset).
