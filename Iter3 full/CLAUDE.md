This file provides guidance to Claude when working with code in this repository.

## Project Overview
Tool for automated time-synchronization of video to IMU sensor data for dog agility sport recordings.

## Development Guidelines
If more theoretical project context is needed, read the theoretical background of this repo, in research_context.md.
See dataset_summary_720sync.txt for information on dogs x obstacles x reps for which we need to perform alignment.
1. For all visual anchor feature detection use your own intelligence to apply instructions provided and do not rely on image processing scripts (for ex. using opencv) to analyze the images.
d3. Do not look at "Ground Truth Manual Alignments" at any point in visual anchor feature detection or alignment.
2. Each IMU stream is trimmed to focus on the region of activity, so "trimmed" csv files are used for all our analyses rather than full (prefer_trimmed=true in obstacle_aligner). However, IMU times reported in the results are wrt the full IMU stream.
3. Only access the ground truth alignments for comparison in the final step. Calculate the error as (offset_ms - ground truth offset)
4. Ground truth sync log files under `Iter3/Ground Truth Manual Alignments/` (one per dog, named `{Dog}_sync_log_charles.csv`): In all files, the first three columns are always `Timestamp, Directory, Offset_ms`; read the GT offset as the third column (index 2) and ignore any subsequent columns.