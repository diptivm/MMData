This general instruction set will be called for finding visual anchor frames for every specific Obstacle, whose name is referred to as {Obstacle_Name}. 
The specific instructions for finding those visual anchor frames for the {Obstacle_Name} obstacle are provided in the file @Iter3/{Obstacle_Name}/find_anchor_frames_{Obstacle_Name}.md.
The set of instructions for each such visual anchor is denotated with a tag [ANCHOR-NAME] where NAME refers to the name of the anchor, for ex, ANCHOR-APEX.

Iterate over each folder in @"720sync" for the dogs in the train set with name containing "_{Obstacle_Name}_"
In each such folder:
- Find the target video named like @"repn_{Obstacle_Name}_{dog_name}_full_720p.mp4".
- For each [ANCHOR-NAME] in @Iter3/{Obstacle_Name}/find_anchor_frames_{Obstacle_Name}.md, find the visual frame number using the procedure below: 
    - Study the example images in @Iter3/{Obstacle_Name}/Examples/ANCHOR-NAME/{dog_name} as the visual reference:
        - The example images are named {dog_name}_{Obstacle_Name}_n_ANCHOR-NAME_fxxx
        - "_fxxx_" in the filename corresponds to the exact frame number
    - In the target video, take screenshots at candidate frame numbers. You may use @view_video_frame.py if helpful.
    - Find the frame number where the dog's image most closely matches the instructions and examples for [ANCHOR_NAME].
    - Save the selected frame number in @Iter3/{Obstacle_Name}/Results/{Obstacle_Name} Alignment Results.csv, in the column [ANCHOR_NAME]

General helpful notes:
- Ignore the human; focus on the dog pose for all visual anchors
- Example filenames follow the pattern `{dog_name}_{Obstacle_Name}_n_ANCHOR-NAME_fxxx_oyyy.png`, where `_oyyy_` encodes the ground-truth offset that was used to generate that example image. This `_o` value is GT-derived. Do NOT read or use it during the anchor-finding phase — only the `_fxxx_` (frame number) is relevant here. The GT offset is accessed only in the final comparison step of the alignment pipeline.