# Iter3 Alignment — How to Run

## Run the alignment process for a new dog/obstacle

Each obstacle has a `*Train Process.md` that walks through the full per-rep
procedure (visual anchor read, IMU detection, alignment, storyboard,
optional GT comparison). To align a new set of reps, work through the
respective file end-to-end:

| Obstacle | Train process file |
| --- | --- |
| Aframe | `aframe/Train Process.md` |
| Jump   | `jump/Jump Train Process.md` |
| Teeter | `teeter/Teeter train process.md` |

The val phase of each `*Train Process.md` is the same flow with GT
comparison deferred until the final step.

## Regenerate the instruction and heuristic markdown files

The `find_anchor_frames_*.md` (visual anchor instructions) and
`alignment_heuristics_*.md` (IMU-side heuristics) are built cumulatively
across modes `FIXED → FIXED+IMU-ADJ → RELATIVE → STRIDE`. To rebuild any
of them, run its generator with the target mode:

| Output | Generator | Example |
| --- | --- | --- |
| `aframe/find_anchor_frames_aframe.md`           | `aframe/anchor_find_generator_aframe.py`                  | `python aframe/anchor_find_generator_aframe.py STRIDE` |
| `aframe/find_anchor_frames_aframe_addition.md`  | `aframe/anchor_find_addition_generator_aframe.py`         | `python aframe/anchor_find_addition_generator_aframe.py STRIDE` |
| `aframe/alignment_heuristics_aframe.md`          | `aframe/alignment_heuristics_generator_aframe.py`         | `python aframe/alignment_heuristics_generator_aframe.py STRIDE` |
| `aframe/alignment_heuristics_aframe_additions.md`| `aframe/alignment_heuristics_addition_generator_aframe.py`| `python aframe/alignment_heuristics_addition_generator_aframe.py STRIDE` |
| `jump/find_anchor_frames_jump.md`                | `jump/anchor_find_generator_jump.py`                       | `python jump/anchor_find_generator_jump.py STRIDE` |
| `jump/find_anchor_frames_jump_addition.md`       | `jump/anchor_find_addition_generator_jump.py`              | `python jump/anchor_find_addition_generator_jump.py STRIDE` |
| `jump/alignment_heuristics_jump_additions.md`    | `jump/alignment_heuristics_addition_generator_jump.py`     | `python jump/alignment_heuristics_addition_generator_jump.py STRIDE` |
| `teeter/find_anchor_frames_teeter.md`            | `teeter/anchor_find_generator_teeter.py`                   | `python teeter/anchor_find_generator_teeter.py STRIDE` |
| `teeter/find_anchor_frames_teeter_addition.md`   | `teeter/anchor_find_addition_generator_teeter.py`          | `python teeter/anchor_find_addition_generator_teeter.py STRIDE` |
| `teeter/alignment_heuristics_teeter.md`          | `teeter/alignment_heuristics_generator_teeter.py`          | `python teeter/alignment_heuristics_generator_teeter.py STRIDE` |
| `teeter/alignment_heuristics_teeter_additions.md`| `teeter/alignment_heuristics_addition_generator_teeter.py` | `python teeter/alignment_heuristics_addition_generator_teeter.py STRIDE` |
| `Alignment Process.md` (cross-obstacle)          | `alignment_process_generator.py`                           | `python alignment_process_generator.py STRIDE` |
| `Alignment Process Additions.md`                 | `alignment_process_additions_generator.py`                 | `python alignment_process_additions_generator.py STRIDE` |

## Latest artifacts

### Results CSVs
- `aframe/Results/Aframe Alignment Results.csv` — original 6 dogs (Train+Val baseline)
- `aframe/Results/Aframe Alignment Results_Rockett.csv` — Rockett-only val
- `aframe/Results/Aframe Alignment Results_rem_dogs.csv` — Rockett + 15 rem_dogs val (60 reps)
- `aframe/Results/Aframe Shifted Alignment Results.csv` — shift-test results
- `jump/Results/Jump Alignment Results.csv` — original 6 dogs baseline
- `jump/Results/Jump Alignment Results_Rockett.csv` — Rockett-only val
- `jump/Results/Jump Alignment Results_rem_dogs.csv` — Rockett + 15 rem_dogs val (108 reps)
- `jump/Results/Jump Shifted Alignment Results.csv` — shift-test results
- `teeter/Results/Teeter Alignment Results.csv` — original 6 dogs baseline
- `teeter/Results/Teeter Alignment Results_Rockett.csv` — Rockett-only val
- `teeter/Results/Teeter Alignment Results_rem_dogs.csv` — Rockett + 15 rem_dogs val (70 reps)
- `teeter/Results/Teeter Shifted Alignment Results.csv` — shift-test results

### Storyboards
- `aframe/Results/Storyboards/Train/`, `Val/`, `Rockett_val/`, `rem_dogs_val/`, `Shifted_nanpad/`
- `jump/Results/Storyboards/Train/`, `Val/`, `Rockett_val/`, `rem_dogs_val/`, `Shifted_nanpad/`, `Amag/`
- `teeter/Results/Storyboards/Rockett_val/`, `rem_dogs_val/`

### Shift tests
- `aframe/Shifts/aframe_shifts.csv` + `aframe_nanpad_results.csv` + `*_nanpad_shift{1,2,3}.csv` per rep
- `jump/Shifts/jump_shifts.csv` + `jump_nanpad_results.csv` + `*_nanpad_shift{1,2,3}.csv` per rep
- `teeter/Shifts/teeter_shifts.csv` + `remaining_nanpad_results.csv` + `*_nanpad_shift{1,2,3}.csv` per rep
- `ablation_nanpad_shift_summary.md` — cross-obstacle ablation writeup

### Difficulty notes
- `jump/jump difficulties.txt` — per-rep visual-anchor caveats from the rem_dogs val phase
- `teeter/teeter difficulties.txt` — per-rep visual-anchor caveats from the rem_dogs val phase
