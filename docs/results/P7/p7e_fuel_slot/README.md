# P7e: the fuel-side slots from imagery, replace forms (E-35, E-36, E-37, 2026-11-18)

> **Reference key.** Every number here is **Reconstructed (ours)**: R2 and the R3 arms. The one issued value is **ISSUED by CWFIS**: the FWI for D-1, between patches only. Within-patch results have no issued counterpart, because CWFIS grids are 2 km.

Can a satellite estimate of stand structure replace three FBP inputs and make the burn prediction better? The estimator is the ecology model (eco_v3: TinyEcologyUNet on 11 Sentinel-2 bands, raw + indices, with the sensor noise model). It ran on the fire packs as `eco_fire_v1` and replaced, inside R2:

- **E-35, fuel type** (`r3_fuel_replace`). The estimator gives a fuel family, not a type. A pixel whose family disagrees with the inventory takes the family default (A-45): C-2, D-1/D-2, M-1/M-2 50 %, O-1.
- **E-35, fuel type and % conifer together** (`r3_fuel_pc_replace`).
- **E-36, % conifer** (`r3_pc_replace`). FBP reads it only on M-1/M-2 pixels.
- **E-37, crown base height** (`r3_cbh_replace`). A-53's placeholder: ST-X-3 default × eco height ÷ the fuel's median SCANFI height, bounded 0.25–4.

Each arm has a **shuffled twin** that scores with another tile's estimate. R2 (physics + learned residual on the pre-fire SCANFI inventory) is the base.

**Run:** `narval_results/slots_e35/20261110-1901`, 9 configurations × 5 folds × 3 seeds, 135 of 135 fits on the v2 pack.

**At a glance:** [tables.md](tables.md), [T_contrasts.csv](T_contrasts.csv), [T_levels.csv](T_levels.csv), [T_by_family.csv](T_by_family.csv), [summary.json](summary.json), the phase sheet [experiments.md](experiments.md).

![fuel slot](fuel_slot.png)

## Result

| | arm − R2, within | twin − R2, within | arm − twin, within | arm − R2, between |
|---|---|---|---|---|
| **E-35** fuel type | −0.004 [−0.017, +0.010], 3/5 folds | −0.047 | +0.043 [+0.027, +0.059] | −0.003 [−0.020, +0.013] |
| **E-35** fuel type + % conifer | −0.010 [−0.023, +0.003], 1/5 | −0.172 | +0.162 [+0.138, +0.186] | −0.010 [−0.029, +0.012] |
| **E-36** % conifer, M-1/M-2 pixels (registered) | **+0.011 [−0.001, +0.025]**, 4/5 | −0.006 | +0.017 [+0.009, +0.024] | — |
| **E-36** % conifer, all pixels | +0.003 [−0.002, +0.009], 4/5 | −0.001 | +0.005 [+0.000, +0.009] | −0.001 [−0.009, +0.006] |
| **E-37** CBH from height | −0.002 [−0.009, +0.006], 3/5 | −0.002 | +0.000 [−0.007, +0.009] | +0.003 [−0.005, +0.013] |

For scale: R2 scores 0.695 within patches and 0.880 between. The FWI ISSUED by CWFIS for D-1 scores 0.857 between the same patches (P7c). 95 % CIs come from a bootstrap over fire/block groups, paired by fire.

**E-35: REFUTED.** Fuel type from imagery does not beat the inventory, alone or with % conifer. The registered falsifier, "the twin gains as much", did not fire: the twins lose 0.047 and 0.172. That shows the imagery fuel map is aligned with the ground, but not that it beats the inventory.

**E-36: REFUTED, narrowly.** On mixedwood pixels the gain over the inventory is +0.011, and its CI reaches −0.001. Imagery % conifer does beat its twin (+0.017 [+0.009, +0.024]), as the correct form did in E-57. It is the closest of the three to a positive result.

**E-37: REFUTED.** CBH from imagery height changes nothing measurable, against R2 or its twin. The registered falsifier, "CFB never engages", does not hold. P7 found CFB > 0 on 47 % of burnable pixels at the default CBH. This form lowers CBH on most pixels, which lowers the crowning threshold, so crowning can only engage more often.

## What the imagery changed

![slot change](slot_change.png)

These maps come from 30 held-out tiles (seed 0). Each arm changed its slot a lot, so none of the nulls is for want of change.

- **Fuel family changed on 53 % of pixels.** On the whole packs, `eco_fire_v1` reports 55–58 %. Most of the change goes to O, open ground fuelled as O-1:
  - 67 % of the inventory's D pixels. The fire pack's CFS tree codes open ground as D, while the estimator was trained on labels that split open ground out (ecology_v3, A-44). Much of this is a difference in labelling, not a disagreement about trees.
  - 26 % of C pixels.
  - 36 % of M pixels, while another 62 % of M became C. eco_v3's known weakness: mixedwood recall 0.30 (P6a-v3).
- **% conifer on M-1/M-2 pixels** rose by a median 13.7 points (IQR −9.4 to +29.2). The inventory's codes give 35, 50 or 65; the estimate is continuous.
- **CBH:** the median ratio to the ST-X-3 default is 0.66. CBH was lowered on 72 % of C and M pixels and raised on 25 %; 18 % sit at the 0.25 bound and none at the 4 bound.

Per-experiment tile views: [E-35](qual_E-35_fuel.png), [E-36](qual_E-36_pc_replace.png), [E-37](qual_E-37_cbh_replace.png).

## What it means

- **Refreshing FBP's structure inputs from orbit is not, on this outcome, a reason to fly the imager.**
  - None of the three slots beats the pre-fire inventory, within or between patches.
  - This joins E-45 (no ignition gain) and R4 against R2 in P7: on the burn outcome, imagery adds little beyond the CFFDRS inputs once a model learns from them.
  - The band decision (E-46) therefore carries no fuel-slot weight. E-35 was the last piece of evidence it waited on.
- **% conifer is the one to watch.** It is the only slot whose imagery estimate beats its twin in both forms (E-57 and here). Its gain sits where it should, on mixedwood pixels, and in 4 of 5 folds. A better mixedwood estimator might clear the bar; eco_v3 calls most mixedwood conifer.
- **The twins answer a narrower question than they appear to.** A twin scores with another tile's map, including its lakes and non-fuel. It would lose even if the imagery simply copied the inventory. So "beats its twin" means the map is aligned with the ground, and "beats R2" is the test of value.

## Limits

- **Learned model, not unlearned FBP.** Under R2 the residual can absorb fuel errors: in P7, swapping CWFIS 2019 for SCANFI cost 0.048 under R0 but only 0.007 under R2. These numbers are what each slot is worth to a learned model, not the physics-only effect. That effect would need an R0 arm with the imagery fuel.
- **Development patches only:** 83 fire patches of 194, ~14–18 per fold. This is not a final-test score.
- **One estimator.** eco_v3 sees 11 Sentinel-2 bands (B1 and B9 included), not the Mantis set. This tests the slots with the best estimator we have, not with the CubeSat's bands.
- **Two placeholders:**
  - A-45's family-to-fuel defaults, including O-1 for shrub and bryoid ground.
  - A-53's CBH ratio, whose real form is unknown.
- **The twins' saved maps are not what they scored with (P7e-M1).** `run_slots.sample_maps` saves the fuel and slot maps from the unpermuted batch. A twin's saved fuel map equals its arm's, so twin maps are not drawn or summarised here. The metrics, and each twin's score map, do use the permuted inputs. The same holds for the twins' correction maps in P7 and P7c.

## Reproduce

```bash
python scripts/make_results_package.py --phase P7e --run narval_results/slots_e35/20261110-1901
python scripts/make_experiment_qual.py --only E-35 E-36 E-37
python scripts/make_phase_docs.py --phase P7e
```

<!-- qual:start -->
## Qualitative view per experiment

- **E-35** Fuel-type slot (tiles): [qual_E-35_fuel.png](qual_E-35_fuel.png), [slot_change.png](slot_change.png)
- **E-36** Percent-conifer slot (tiles): [qual_E-36_pc_replace.png](qual_E-36_pc_replace.png)
- **E-37** Crown-base-height slot (tiles): [qual_E-37_cbh_replace.png](qual_E-37_cbh_replace.png)
<!-- qual:end -->
