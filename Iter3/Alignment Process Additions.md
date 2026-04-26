Additions to `Alignment Process.md`. Read this file whenever you read `Alignment Process.md` — the rules below sharpen the phased protocol and must be applied in every phase of every rep.

## Every visual anchor must be picked visually

All anchor frame numbers — FIXED, RELATIVE, and STRIDE — must be derived by visually inspecting the video using the obstacle-specific instructions (`Iter3/find_anchor_frames_general.md`, `Iter3/{Obstacle_Name}/find_anchor_frames_{Obstacle_Name}.md`, and any companion additions file) and by reference to the provided example images in those files. Do **not** substitute template-based estimates from another rep's anchor spacing, even as a starting point. If a frame cannot be picked visually (e.g. severe handler occlusion), flag it explicitly in the Notes column; do not silently fill it from a template.

4. **Cleanup.** Delete `tmp/refine/<rep>_*` after the rep is done. Only the endpoint storyboards and the results-CSV phase-history columns survive.
