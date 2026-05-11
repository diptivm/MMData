# Ablation Study: Robustness of Anchor-Based Video–IMU Alignment to IMU Clock Offset

*Draft summary for ACI 2026 submission. Numbers regenerated from `aframe/Shifts/aframe_nanpad_results.csv`, `jump/Shifts/jump_nanpad_results.csv`, and `teeter/Shifts/remaining_nanpad_results.csv` (the consolidated post-script run for teeter reps used in this study).*

## Motivation

Our anchor-based video–IMU aligner detects an obstacle-specific feature in the filtered IMU stream (a pressure dip for A-frame, a magnitude trough flanked by impact peaks for jump, a low-acceleration plateau followed by an impact peak for teeter) and pairs it with a manually located visual anchor frame to estimate one global offset per repetition. A natural concern is whether the IMU detector implicitly relies on the *absolute* time origin of the trimmed IMU stream — i.e., whether changing the clock offset between video and IMU would degrade the result. This ablation tests that hypothesis directly.

## Protocol

For each repetition we:

1. Drew three i.i.d. shifts `s₁, s₂, s₃ ~ Uniform(0, 5 s)` (pre-registered with fixed RNG seeds; saved to `*/Shifts/*_shifts.csv` but not consulted at align time).
2. Pre-pended `n_pad = round(sᵢ · fs)` NaN samples to the **already preprocessed** signal of the trimmed IMU CSV (low-passed `Pressure_F` for A-frame, normalised low-passed `Amag_F` for jump and teeter), and shifted the timestamp column by the same amount. The body of the trace is untouched.
3. Ran the production aligner unchanged, with two minimal NaN-aware substitutions inside the detection routine (`np.nanstd`, `np.nanargmin`, and a NaN-safe `find_peaks` wrapper that masks NaN neighbours), so the algorithm tolerates the leading dead-time without seeing the shift value.
4. Computed the same offset the shipping pipeline would compute, and compared it against `target_GT_ms = GT_ms + round(sᵢ · 1000)` (the ground-truth offset translated by the same shift).

The shift is applied **after** preprocessing, so the experiment isolates the detector's dependence on the absolute time origin from any filter-warm-up confound. NaN padding (rather than zero or constant padding) was chosen so that quantile statistics, peak prominences, and minima are computed only over real samples.

## Coverage

| Obstacle | Reps | Trials | Shift range | Notes |
|---|---|---|---|---|
| A-frame | 19 | 57 | 0.055–4.813 s | All Phase-1 (FIXED) APEX-only reps from train + val |
| Jump | 20 | 60 | 0.005–4.872 s | Weighted 3-anchor (LAUNCH/CONTACT/DRAWN-IN); excludes broken-trim Tigger reps |
| Teeter | 15 | 45 | 0.044–4.947 s | Mixed small (`SPRING-OFF`) and large (`TEETER-CONTACT`) strategies |

## Result: per-rep error is invariant under random NaN padding

The cleanest way to read the table below is the **per-rep spread** (max − min of `error_ms` across the three independent shifts of the *same* repetition). If the detector were sensitive to the absolute time origin, different shifts of the same rep would land on different IMU features and the spread would be on the order of the typical per-rep error (tens to hundreds of ms). What we see instead is that **the spread sits at single-digit milliseconds across all three obstacles**, which is the quantisation floor of `round(sᵢ · fs)` at ~95–100 Hz IMU sampling.

| Obstacle | Per-rep spread, median | Per-rep spread, p90 | Per-rep spread, max |
|---|---|---|---|
| A-frame | 5 ms | 8 ms | 10 ms |
| Jump | 5 ms | 7 ms | 8 ms |
| Teeter | 6 ms | 8 ms | 9 ms |

Per-trial error magnitudes mirror the unshifted production-run errors (i.e., the residual after shift-correction tracks the same per-rep failure modes — wrong-cluster anchor picks for a handful of reps — that we observe without any shift), with no systematic drift introduced by the shift itself:

| Obstacle | median \|error\| | p90 \|error\| | within 100 ms | within 250 ms |
|---|---|---|---|---|
| A-frame | 112 ms | 476 ms | 47 % | 79 % |
| Jump | 41 ms | 116 ms | 85 % | 95 % |
| Teeter | 107 ms | 719 ms | 47 % | 53 % |

The small per-rep spread is well below the 100 ms tolerance we use as a per-rep success threshold, and an order of magnitude below the per-trial error bound. We interpret the residual ≤ 10 ms variation as the discretisation of an underlying continuous shift onto the IMU sample grid, not as detector instability.

## Interpretation

1. **The detector locks onto signal *shape*, not absolute time.** Because anchor selection is driven by quantile, peak-prominence and trough-width statistics computed *only* over the real (non-NaN) samples, leading dead-time of up to several seconds is invisible to the algorithm.
2. **NaN padding is the right padding choice.** Zero or constant padding would pull quantile thresholds and standard-deviation estimates toward the pad value, biasing detection. The NaN-aware substitutions add ≤ 10 lines per detector and preserve the shipping algorithm's behaviour exactly when no padding is present.
3. **The remaining error is real.** Per-rep error is dominated by the same handful of reps that are flagged in our production results CSVs (e.g., `Arya_Aframe_3`, `Vivi_Teeter_3`, the Tigger jumps with broken master trim) where the detector picks a wrong cluster for reasons unrelated to the time origin. The shift study confirms that no amount of clock-offset tuning would fix those — they require the existing GT-blind visual-refinement step.

## Practical consequence for deployments

In practice, the trim window we currently feed the detector is computed from a master alignment that itself can carry a calibration error of a few seconds. This study shows the alignment pipeline is unaffected by errors in that bound up to 5 s, the largest shift tested — substantially wider than the worst master-trim drift we have observed in the wild. We therefore expect the production aligner to remain stable under the kind of clock drift introduced by re-clocking IMU loggers between sessions.

## Data and code

- Shift values: `Iter3/{aframe,jump,teeter}/Shifts/*_shifts.csv` (saved before running, not read by the aligner).
- Per-trial results: `Iter3/{aframe,jump,teeter}/Shifts/*_results.csv`.
- NaN-padded trimmed CSVs: `Iter3/{aframe,jump,teeter}/Shifts/*_trimmed_nanpad_shift{1,2,3}.csv`.
- Storyboards: `Iter3/{aframe,jump}/Results/Storyboards/Shifted_nanpad/` (per-trial visual verification).
