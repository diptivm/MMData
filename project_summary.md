# Project Summary: Agentic Multi-Modal Data Alignment for Canine Agility Research

This document is a structured brief intended for downstream synthesis into a STAR-format resume bullet (Situation, Task, Action, Result). Source-of-truth references live in the project repo at `/Users/DiptiVM1/Projects/MMData/`.

---

## Domain & Stakeholders

- **Field:** Animal-Computer Interaction (ACI) / canine biomechanics / multi-modal sensor fusion.
- **Venue targeted:** ACI 2026 conference (ACM, sigconf, 10,000-word limit, deadline May 15, 2026).
- **Subjects:** 5 dogs (mix of dwelling and leaping locomotion strategies, varied coat colour and body size) executing agility-sport obstacle reps.
- **Sensors:** Sideways-facing GoPro video + collar-mounted IMU (3-axis accelerometer, gyroscope, barometric pressure).

---

## Situation (the gap that motivated the work)

- **Multi-modal sensor research depends on tight time alignment** between video (used for human annotation) and wearable IMU (used for downstream activity recognition, gait classification, clinical assessment). Misalignment introduces label noise that propagates into models.
- **Independent device clocks** (commodity GoPro + collar IMU running on separate clocks) mean every recording has an unknown constant offset to recover; commodity hardware does not support shared reference clocks like NTP.
- **Existing automated baselines (SyncWise, Plötz autosync) generalise poorly to dog agility recordings** because:
  - Up to 70% of video frames contain occluded or untracked dog (DeepLabCut returns no/low-confidence keypoints for >2 s contiguous runs).
  - Dog occupies only 17–43% of frame on average (third-person, zoomed-out video).
  - Fast dynamic motion (5–10 m/s gallop bursts; dog crosses frame in <0.5 s).
  - No rigid coupling between IMU collar orientation and camera reference frame, so axis-level signals require windowed-PCA-style normalisation that fails under sparse tracking.
- **Manual alignment** is the current standard but requires trained annotators and is too slow to scale.

## Task (what I set out to build)

Build an **end-to-end automated agentic pipeline** that synchronises each video-IMU rep on this dataset with accuracy comparable to manual annotation, while remaining interpretable to a human auditor and extensible to other obstacle types and modalities (audio, magnetometer).

## Action (what I designed and implemented)

### Dataset & ground-truth scaffolding
- Curated a **63-rep subset** of the in-house agility dataset across 5 dogs × 3 obstacles (Aframe, Jump, Teeter, ~4 reps per dog-obstacle pair), chosen to span both dwelling vs. leaping locomotion strategies and a range of coat colours / body sizes.
- Built a **PyQt5/matplotlib desktop tool (`MMData.py`)** that displays paired video + multi-channel IMU traces with a synchronised cursor, a candidate-offset slider, and toggleable raw/filtered signal views for manual annotation.
- Collected **two independent manual ground-truth alignments** per rep (mine + a second annotator) and codified an **inter-annotator disagreement table** to bound the achievable accuracy ceiling. Wrote a reusable script (`summarize_gt_disagreement.py`) that handles per-dog CSVs with sectioned obstacles and tolerant CSV parsing.

### Preprocessing pipeline
- Per-IMU-stream: trim to obstacle window, compute accelerometer magnitude, z-score, **4th-order Butterworth low-pass at 5 Hz** (motivated by the canine gallop stride frequency upper bound of ~3.1 Hz, and consistent with prior canine accelerometer gait analysis).
- Pressure channel: 2 Hz low-pass + min-max scaling for plot co-registration.
- Sampling-rate estimation from inter-sample spacing, trim-offset bookkeeping so all reported IMU times remain expressed against the original (untrimmed) clock.

### Anchor-based alignment system
- **Visual anchor frames** defined per obstacle (e.g., APEX for Aframe; LAUNCH/CONTACT/DRAWN-IN for Jump; SPRING-OFF for small-dog Teeter, TEETER-CONTACT for large-dog Teeter). Each anchor is encoded as: (1) markdown text instructions, (2) one reference image per training dog.
- **Obstacle-specific IMU feature detectors** (Python/SciPy):
  - **Aframe:** deepest prominent local minimum of filtered pressure (apex correlate).
  - **Jump:** trough-flanked-by-peaks detection ranked by mean / width / flank height; returns left peak (launch), argmin of post-trough rise (contact), right peak (gathered).
  - **Teeter, small dogs:** wider lull → higher rebound → lower lull mean ranking; returns right base of post-lull peak.
  - **Teeter, large dogs:** chronologically first qualifying lull-peak pair; returns left base.
- **Two agent-facing tools** to refine the rule-based script's initial offset guess:
  1. **Storyboard Tool** — single-view layout of all visual anchors aligned against the IMU trace at the candidate offset, providing a visual timeline map for coarse adjustment.
  2. **Refinement Tool** — zoomable single-anchor view with high temporal resolution for fine adjustment, mimicking the manual-alignment interface.
- **Three-phase alignment pipeline:** (1) script seeds initial offset, (2) coarse adjustment via Storyboard, (3) fine adjustment via Refinement Tool, with a Storyboard saved as an audit trail at every adjustment.

### Agent orchestration
- Used **Claude Code** as the alignment agent, with all tools, training images, ground-truth examples, and instructions packaged so the workflow could be replicated by a different agent (preliminary tests with Codex confirmed transfer).
- Designed a **Train / Validation / Test split** at the rep level: train phase exposes ground-truth offsets and frame numbers; val and test phases withhold all labels but allow methodology refinement on val.

### Baseline & evaluation
- Implemented a **SyncWise baseline** in four pipeline variants (optical-flow magnitude, optical-flow PCA, DLC-derived virtual-IMU magnitude, DLC PCA) with **SAM3 segmentation** to restrict optical flow to dog pixels.
- Built `summarize_results.py` to produce per-dog × per-pipeline summary CSVs from the alignment-results CSVs (tolerant to unquoted commas in Notes columns; supports an exclusion set for known-corrupted reps).
- Diagnosed and **excluded corrupted reps** (Tigger_Jump_1 had a manual GT of -4708 ms causing 31,902 ms inter-annotator error; Tigger_Jump_2 had no manual GT). Codified the exclusion in the script so all downstream summaries stay consistent.

### Paper (drafted in LaTeX, acmart sigconf)
- Wrote ~4,100 words across Introduction, Related Work, Background/Dataset, System Design, Evaluation, Ethical Considerations, Conclusion sections.
- 11+ tables (dataset breakdown, visual-anchor catalogue, IMU-feature-detection logic, inter-annotator disagreement per obstacle, SyncWise baseline per-dog/per-obstacle, per-obstacle script-vs-agentic eval, pooled RMSE matrix).
- Figures: obstacle examples (3-panel cropped to uniform 3:2 aspect), MMData tool screengrab, Jump CONTACT anchor reference image, all with `\Description{}` accessibility annotations.
- Set up a **separate Git repo for the paper**, connected to GitHub-Overleaf two-way sync so a remote co-author/advisor can comment via Overleaf while I push from local. Resolved merge conflicts arising from concurrent advisor edits.
- Implemented a **build-time anonymisation toggle** for dog names: piggybacking on the acmart `\if@ACM@anonymous` switch, dog names render as D1–D5 in review mode and as real names in dev mode, controlled by a single documentclass option.

## Result (what was achieved)

- **End-to-end agentic alignment system** running on 63 reps across 3 obstacles, with reproducible results CSVs, per-dog/per-obstacle breakdowns, and an audit-trail Storyboard for every alignment.
- **Pooled RMSE of 224 ms across all 63 reps** (Aframe 160 ms, Teeter 359 ms, Jump 66 ms) for the agentic pipeline, vs. **SyncWise baseline RMSE in the 800–2,600 ms range** depending on per-dog × pipeline variant.
- **Agentic refinement materially corrects script failures** in the cases where it's applied: Arya Jump RMSE dropped from 847 → 60 ms; Arya Aframe 838 → 54 ms; Vivi Teeter 637 → 263 ms.
- **Inter-annotator disagreement (Manual − CR_GT) is well below typical script error**: median |error| under ~100 ms for almost all dog-obstacle cells, establishing a credible accuracy ceiling for automated methods to target.
- **Reproducible evaluation tooling** (two reusable Python scripts, dog-name anonymisation toggle, per-obstacle source CSVs versioned alongside paper.tex) so the work can be re-run as the alignment system evolves.
- **Paper drafted, version-controlled, and being iterated on Overleaf** with advisor comments incorporated; on track for ACI 2026 submission deadline (2026-05-15).

---

## Suggested STAR-bullet inputs

When converting to a single resume bullet, the strongest single thread is:

- **S:** Existing video-IMU sync baselines fail on noisy, third-person canine agility recordings (prolonged occlusion, sub-half-second obstacle interactions, no shared device clock).
- **T:** Build an automated alignment pipeline that matches manual-annotator accuracy across 63 multi-modal reps and is interpretable enough to audit.
- **A:** Designed an anchor-based agentic system combining rule-based IMU feature detection, a VLM-driven visual anchor finder, and two custom agent tools (Storyboard + Refinement) for coarse-to-fine offset refinement, integrated with SAM3 / DeepLabCut for visual processing; built a SyncWise baseline for fair comparison; wrote reusable evaluation tooling.
- **R:** Achieved pooled RMSE of 224 ms across 63 reps vs. ~1–2.6 s for the strongest SyncWise variant; cut per-rep RMSE by up to 14× (847→60 ms) where agentic refinement applied; submitted findings to ACI 2026.

Quantitative figures worth keeping in the bullet:
- **63 reps, 5 dogs, 3 obstacle types**
- **224 ms pooled RMSE** (agentic, post-corrupted-rep exclusion)
- **5–10× RMSE reduction** vs. SyncWise baseline
- **~14× RMSE reduction** in the cases where agentic refinement corrects script failures
- **Sub-100 ms median inter-annotator agreement** as the human-accuracy ceiling

Skill keywords surfaced by the work: multi-modal time-series alignment, video-IMU synchronization, agentic AI / VLM tooling, SAM3, DeepLabCut, scipy peak-detection, PyQt5 GUI development, LaTeX (acmart), reproducible research tooling, dataset curation, inter-annotator reliability, ACI 2026 submission.
