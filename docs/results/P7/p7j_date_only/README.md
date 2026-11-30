# P7j: the date-only control, learned half (E-43, 2026-11-12)

E-43 guards the fire-date design (A-24): fires are dated by their NBAC start, and negatives get matched or pseudo dates. If day of year and latitude alone could separate fire from non-fire patches, every arm could read that shortcut. P3 tested this with single features (day of year 0.55, latitude 0.53). This run tests whether a learner can combine them.

**r1_date** is R1 with `date_only`: a small network on day of year (sin, cos) and latitude, with no rasters and no weather. It gives one value per patch. It ran on the v2 pack with the slot sweeps' 5 folds × 3 seeds.

**Runs:**
- `narval_results/slots_e43/20261112-1658`, 15 of 15 fits;
- a duplicate submission, `20261112-1649`, which matches it fit for fit (the seeding is deterministic);
- R2, for scale, from `slots_e19/20261111-0021`, on the same pack, folds and seeds. Every patch sits in the same fold in both runs (checked).

All values are Reconstructed (ours).

**At a glance:** [tables.md](tables.md), [T_date_only_folds.csv](T_date_only_folds.csv), [summary.json](summary.json).

![date_only](date_only.png)

## Result

The prediction, registered 2026-11-12 before the run: r1_date's between-patch AUC has a 95 % CI reaching below 0.60. It is wrong if the CI lies wholly above 0.60.

| | Between-patch AUC | Within-year between | Within patches |
|---|---|---|---|
| r1_date, fold bootstrap (registered) | **0.537 [0.512, 0.563]** | 0.552 | 0.500 (one value per patch) |
| r1_date, group bootstrap | 0.537 [0.486, 0.586] | | |
| R2 | 0.880 [0.817, 0.926] | 0.846 | 0.695 |
| R2 − r1_date | +0.343 [+0.271, +0.411], 5/5 folds | | |

**E-43: SUPPORTED.** The whole CI lies below 0.60 under either bootstrap. Both halves of E-43 now agree: dates and latitude alone sit near chance.

**What it means:**
- **The pseudo-date rule is not a shortcut a learner can use to any useful degree.** Day of year and latitude together reach 0.54. The single features reached 0.55 and 0.53 in P3, so combining them adds nothing.
- **There is a small real signal.** The fold-bootstrap CI excludes 0.5, and the folds rise from 0.49 to 0.58. At most it is about a tenth of R2's margin over chance (0.04 of 0.38). This bounds what a date shortcut could contribute; it does not show that R2 uses one.
- **What the network learned is weak and not latitudinal.** Its patch scores span only 0.25–0.35, and their rank correlation with latitude is +0.07.
- **The year confound stays a separate matter.** In P3, year alone gave 0.87. r1_date never sees the year, and its within-year score (0.55) matches its pooled one. The fire-date design's remaining risk is the year, not the pseudo-dates.

## Limits

- Development patches only: 194, of which 83 are fire patches (14–18 per fold, 31–47 patches per fold). Not a final-test score.
- r1_date sees day of year and latitude only. Longitude and year were left out by design, so a region or year shortcut is not tested here.
- Between-patch AUC is computed per fold and averaged, because scores from different folds' models are not on one scale. The right panel of the figure pools them for display only.

## Reproduce

```bash
python scripts/make_results_package.py --phase P7j --run narval_results/slots_e43/20261112-1658
python scripts/make_phase_docs.py --phase P7j
```

<!-- qual:start -->
## Qualitative view per experiment

- **E-43** Date-only control (existing): [date_only.png](date_only.png)
<!-- qual:end -->
