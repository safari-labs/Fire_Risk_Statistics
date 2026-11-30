# P7e tables: the fuel-side slots from imagery (E-35, E-36, E-37)

Run: `narval_results\slots_e35\20261110-1901`, 15/15 fits for each of 9 configurations. Every number is **Reconstructed (ours)** unless marked **ISSUED by CWFIS**. Within-patch results have no issued counterpart (CWFIS grids are 2 km).

## Levels

| configuration | within-patch AUC | between-patch AUC | within-year between | fits |
|---|---|---|---|---|
| r2 | 0.695 [0.668, 0.721] | 0.880 [0.817, 0.926] | 0.846 | 15 |
| r3_fuel_replace | 0.691 [0.663, 0.719] | 0.877 [0.813, 0.923] | 0.829 | 15 |
| r3_fuel_replace_shuffled | 0.648 [0.623, 0.675] | 0.878 [0.813, 0.927] | 0.818 | 15 |
| r3_fuel_pc_replace | 0.685 [0.656, 0.713] | 0.869 [0.808, 0.919] | 0.807 | 15 |
| r3_fuel_pc_replace_shuffled | 0.523 [0.509, 0.537] | 0.869 [0.806, 0.920] | 0.796 | 15 |
| r3_pc_replace | 0.698 [0.672, 0.724] | 0.878 [0.817, 0.927] | 0.838 | 15 |
| r3_pc_replace_shuffled | 0.693 [0.668, 0.720] | 0.879 [0.814, 0.926] | 0.839 | 15 |
| r3_cbh_replace | 0.693 [0.666, 0.721] | 0.883 [0.824, 0.929] | 0.847 | 15 |
| r3_cbh_replace_shuffled | 0.692 [0.665, 0.720] | 0.883 [0.823, 0.930] | 0.847 | 15 |
| *ISSUED by CWFIS: FWI for D-1 (P7c, same patches and folds)* | — | *0.857* | | |

## Paired contrasts (95 % CI, fire/block-group bootstrap)

| exp | arm | pixels | arm − R2, within | twin − R2, within | arm − twin, within | folds won vs R2 (within) | arm − R2, between | arm − twin, between |
|---|---|---|---|---|---|---|---|---|
| E-35 | Fuel type from imagery | all | -0.004 [-0.017, 0.010] | -0.047 [-0.064, -0.028] | +0.043 [0.027, 0.059] | 3/5 | -0.003 [-0.020, 0.013] | -0.001 [-0.018, 0.012] |
| E-35 | Fuel type + % conifer from imagery | all | -0.010 [-0.023, 0.003] | -0.172 [-0.195, -0.148] | +0.162 [0.138, 0.186] | 1/5 | -0.010 [-0.029, 0.012] | +0.000 [-0.014, 0.019] |
| E-36 | % conifer from imagery, M-1/M-2 pixels | M | +0.011 [-0.001, 0.025] | -0.006 [-0.017, 0.007] | +0.017 [0.009, 0.024] | 4/5 | — | — |
| E-36 | % conifer from imagery, all pixels | all | +0.003 [-0.002, 0.009] | -0.001 [-0.006, 0.004] | +0.005 [0.000, 0.009] | 4/5 | -0.001 [-0.009, 0.006] | -0.000 [-0.007, 0.006] |
| E-37 | CBH from imagery height | all | -0.002 [-0.009, 0.006] | -0.002 [-0.006, 0.002] | +0.000 [-0.007, 0.009] | 3/5 | +0.003 [-0.005, 0.013] | +0.001 [-0.010, 0.009] |

## By fuel family, arms that leave the fuel type alone (reported, not predicted)

| arm | family | minus R2, within | fire patches |
|---|---|---|---|
| r3_pc_replace | C | -0.0009 [-0.0098, +0.0076] | 83 |
| r3_pc_replace | D | -0.0117 [-0.0235, +0.0006] | 83 |
| r3_pc_replace | M | +0.0111 [-0.0014, +0.0248] | 83 |
| r3_pc_replace_shuffled | C | -0.0081 [-0.0177, +0.0018] | 83 |
| r3_pc_replace_shuffled | D | -0.0100 [-0.0217, +0.0018] | 83 |
| r3_pc_replace_shuffled | M | -0.0056 [-0.0171, +0.0065] | 83 |
| r3_cbh_replace | C | -0.0057 [-0.0150, +0.0041] | 83 |
| r3_cbh_replace | D | +0.0052 [-0.0044, +0.0144] | 83 |
| r3_cbh_replace | M | -0.0066 [-0.0169, +0.0037] | 83 |
| r3_cbh_replace_shuffled | C | -0.0009 [-0.0071, +0.0054] | 83 |
| r3_cbh_replace_shuffled | D | +0.0006 [-0.0048, +0.0059] | 83 |
| r3_cbh_replace_shuffled | M | +0.0003 [-0.0055, +0.0060] | 83 |

## What the imagery changed (30 held-out tiles, seed 0)

- Fuel family changed on **52.8%** of valid pixels. On the whole fire packs eco_fire_v1 reports 57.8% (train), 55.3% (val).
- % conifer on M-1/M-2 pixels, imagery minus inventory: median +13.7 points (IQR -9.4 to +29.2), 371,380 pixels.
- CBH ratio (A-53 form / ST-X-3 default):
  - C and M: median 0.66 (IQR 0.34-1.03); lowered on 72%, raised on 25%; at the 0.25 bound 18%, at the 4 bound 0%; 1,470,521 pixels
  - C: median 0.69 (IQR 0.37-1.04); lowered on 71%, raised on 26%; at the 0.25 bound 15%, at the 4 bound 0%; 1,099,141 pixels
  - M: median 0.55 (IQR 0.26-0.99); lowered on 74%, raised on 23%; at the 0.25 bound 25%, at the 4 bound 0%; 371,380 pixels

Fuel family transitions (rows: inventory, columns: imagery; share of row):

| inventory | C | D | M | O | S | NF | WA | pixels |
|---|---|---|---|---|---|---|---|---|
| C | 71% | 0% | 1% | 26% | 0% | 0% | 1% | 1,099,141 |
| D | 21% | 1% | 0% | 67% | 0% | 3% | 6% | 346,535 |
| M | 62% | 0% | 0% | 36% | 0% | 1% | 1% | 371,380 |
| WA | 1% | 0% | 0% | 1% | 0% | 0% | 98% | 139,476 |
