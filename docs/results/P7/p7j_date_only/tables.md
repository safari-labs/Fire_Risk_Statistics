# P7j tables: the date-only control, learned half (E-43)

Run: `narval_results\slots_e43\20261112-1658`; R2 from `narval_results\slots_e19\20261111-0021` (same pack, folds and seeds). Reconstructed (ours).

| configuration | fits | between [95 % CI, group bootstrap] | within-year between | within (fire patches) |
|---|---|---|---|---|
| r1_date | 15 | 0.5372 [0.4859, 0.5857] | 0.5520 | 0.5000 |
| r2 | 15 | 0.8799 [0.8172, 0.9256] | 0.8460 | 0.6947 |

Fold bootstrap of r1_date's between-patch AUC (registered): 0.5372 [0.5117, 0.5628]; bar 0.60: **SUPPORTED**.
Group bootstrap: 0.5372 [0.4859, 0.5857]: SUPPORTED.
R2 - r1_date between: +0.3427 [0.2713, 0.4113], 5/5 folds.

| fold | r1_date seeds | r1_date (seeds averaged) | R2 |
|---|---|---|---|
| 0 | 0.486, 0.495, 0.497 | 0.4913 | 0.8438 |
| 1 | 0.504, 0.502, 0.525 | 0.5147 | 0.8655 |
| 2 | 0.547, 0.550, 0.549 | 0.5463 | 0.9421 |
| 3 | 0.549, 0.559, 0.556 | 0.5573 | 0.9167 |
| 4 | 0.574, 0.574, 0.580 | 0.5765 | 0.8314 |

Score against latitude, Spearman over patches (pooled across folds): +0.07.
