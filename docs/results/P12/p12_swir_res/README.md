# P12g: SWIR band placement and spectral resolution (E-24, E-25, 2026-11-12)

Two fixed-set contrasts on AVIRIS-NG (`aviris_v4`, SCANFI labels), with hs_v4's folds and seeds, at 64 × 2 (the size every band search used). Every set carries the custom VNIR block (490, 560, 665, 705, 740, 865 nm):

| Set | SWIR content | Inputs | Parameters |
|---|---|---|---|
| `sensor_mantis_vnir6` | none (the floor) | 17 | 6.0 k |
| `sensor_mantis_ms_plus_swir` | 1240/20, 1550/40, 1610/40, 1680/40 (the configured slots) | 25 | 6.5 k |
| `e24_slots_1210` | **1210/20**, 1550/40, 1610/40, 1680/40 | 25 | 6.5 k |
| `e25_vnir6_swir_all` | 99 rule-7-clean 5 nm channels, 1005–1695 nm | 120 | 12.8 k |

**Run:** `narval_results/hs_e24_e25/20261111-1848`, 15 of 15 tasks (5 outer folds × 3 seeds), with and without sensor noise.

**Anchor:** the two sets shared with `sensors_fixed` reproduce it exactly on every task (max difference 0.0). Labels are SCANFI and the sensor noise is a placeholder (A-37). All values are Reconstructed (ours).

**At a glance:** [T_predictions.csv](T_predictions.csv), [T_sets.csv](T_sets.csv), [T_contrasts.csv](T_contrasts.csv) (every contrast × head, with and without noise), [summary.json](summary.json).

![swir_res](swir_res.png)

## Registered predictions (2026-11-11, before the run)

| Prediction | Result (with noise) | Verdict |
|---|---|---|
| E-24: 1210 − 1240 lies within ±0.005. Wrong if the 95 % CI lies wholly outside. | +0.0014 [−0.0037, +0.0065], 2/5 folds | **SUPPORTED** |
| E-25: 99 channels within one paired SE of the 4 bands. Wrong if they win with a CI excluding 0. | +0.0078 [−0.0105, +0.0260], SE 0.0093, 4/5 folds | **SUPPORTED** |

The E-24 CI's upper end (+0.0065) passes +0.005. The data do not refute equivalence, but they do not prove it either.

## Each set

| Set | Skill (noise) | Skill (noise-free) | Conifer RMSE (pts) | Closure RMSE (pts) | Height RMSE (m) | Family bal. acc. |
|---|---|---|---|---|---|---|
| no SWIR | 0.269 | 0.279 | 24.6 | 15.9 | 3.83 | 0.48 |
| 1240 + 3 SWIR1 | 0.285 | 0.289 | 24.7 | 15.1 | 3.74 | 0.49 |
| 1210 + 3 SWIR1 | 0.287 | 0.291 | 24.3 | 15.1 | 3.80 | 0.49 |
| 99 SWIR channels | **0.293** | 0.291 | 23.6 | 15.1 | 3.82 | 0.50 |

## Per head (with noise)

| Contrast | % conifer | Closure | Height | Fuel family |
|---|---|---|---|---|
| E-24: 1210 − 1240 | +0.016 [−0.009, +0.042] | +0.001 | **−0.014 [−0.025, −0.003]**, 0/5 folds | +0.002 |
| E-25: 99 channels − 4 bands | **+0.038 [+0.008, +0.068]** | +0.000 | −0.019 [−0.064, +0.026] | +0.012 [−0.003, +0.026] |
| 4 SWIR bands − none | −0.005 | **+0.034 [+0.003, +0.065]** | +0.020 [−0.002, +0.043] | **+0.015 [+0.002, +0.029]** |
| 99 SWIR channels − none | **+0.033 [+0.003, +0.064]** | **+0.034 [+0.015, +0.054]** | +0.001 | **+0.027 [+0.016, +0.038]** |

## What it means

- **E-24: 1210 and 1240 nm tie on combined skill.** Each centre wins a different head:
  - 1240 is better for canopy height in every fold;
  - 1210 leans towards % conifer, but not significantly.
  The hypothesis expected 1240 to win on water. Height is the head where that shows up, which fits canopy water scaling with biomass, but this run does not test the mechanism.
- **E-25: 99 SWIR channels buy little over 4 well-placed bands.** The combined gain is +0.008, within one SE. Almost all of it is in % conifer (+0.038, significant). Closure and height gain nothing.
- **The SWIR spectral resolution question now matches the VNIR one.** For VNIR, E-66 found all 81 HS channels +0.004 [−0.005, +0.014] over the 6-band block. For SWIR, the HS endpoint is +0.008 over 4 bands. In both chains, a few well-placed bands capture most of what the spectrum offers to this model.
- **The 99-channel model is less stable.** Its SE over folds is 0.026, against 0.017 for the 4-band set. Without noise its gain shrinks to +0.003. Doubling the parameters on 120 inputs at 64 × 2 may be under-sized or under-trained. That limits how far the "buys little" reading goes.
- **SWIR still earns its place over no SWIR.** The configured 4 bands add +0.016 [+0.004, +0.029] (5/5 folds), as in E-66's fixed-set result.

**Options for P12 (A-49).** Cost does not rank them (A-41).

| Option | Pros | Cons |
|---|---|---|
| 1240/20 (configured, Gao's NDWI band) | best height (+0.014 over 1210, every fold); index heritage (NDWI_Gao) | the band edge sits about 20 nm from the 1270 nm O2 band (centre + FWHM/2), so filter centre shift tolerance is tighter (rule 7) |
| 1210/20 (WorldView-3's centre) | ties on combined skill; about 50 nm of O2 margin; leans towards % conifer | worse height in every fold |
| 4 broad SWIR bands | captures nearly all the SWIR value; 25 inputs, 6.5 k parameters | % conifer 0.038 below the HS endpoint |
| SWIR hyperspectral, 99 channels | best % conifer (+0.038); best combined point estimate | +0.008 combined is not shown; 120 inputs and twice the parameters and MACs per pixel; less stable across folds; far larger downlink or onboard reduction |

## Limits

- One model size (64 × 2). The HS endpoint might gain more from a larger network: E-67 found the VNIR + SWIR camera's best size was 256 × 2. That would need a ladder run.
- The 1210/1240 swap was tested only with the configured SWIR1 slots, not with DFA's catalogue filters (L4 is 1213/83).
- The O2 margin is from nominal centre and FWHM, not from a measured SRF or an atmosphere model.
- AVIRIS-NG lines and SCANFI labels; the sensor noise is a placeholder (A-37). Not a final-test score.

## Reproduce

```bash
python scripts/make_e24_e25_package.py --run narval_results/hs_e24_e25/20261111-1848
python scripts/make_phase_docs.py --phase P12g
```

<!-- qual:start -->
## Qualitative view per experiment

- **E-24** 1209 vs 1240 nm (existing): [swir_res.png](swir_res.png)
- **E-25** Spectral resolution: HS vs MS (existing): [swir_res.png](swir_res.png)
<!-- qual:end -->
