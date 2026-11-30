# Open questions for James

Seeded from section 9 of the brief. None of these block Phase 0; each names
what is currently assumed instead, and what it blocks downstream.

Answer format: edit the **Answer** line, change **Status** to ANSWERED, and
update the matching entry in [ASSUMPTIONS.md](ASSUMPTIONS.md).

---

### Q1 — Priority weights across targets T1–T4

**Status:** OPEN
**Blocks:** the combined (weighted) ranking in Phase 4. Per-target rankings are
unaffected.
**Assumed meanwhile:** equal weights, per the brief's instruction, with
per-target results always reported separately.

T1 live foliar/canopy moisture · T2 curing / NPV · T3 mortality and defoliation
· T4 fuel type and percent conifer.

**Answer:**

---

### Q2 — Orbit altitude, local overpass time, target GSD and swath

**Status:** OPEN
**Blocks:** Phase 2 radiometry, Phase 5 SNR requirements.
**Assumed meanwhile:** A-4 — 550 km sun-synchronous, 10:30 local, 30 m GSD,
60 km swath.

Overpass time is not just an engineering parameter: it sets solar zenith angle,
and the spring high-SZA case at 45–60° N is the hardest retrieval case in the
study.

**Answer:**

---

### Q3 — Optics: aperture, f-number, transmission; integration time; TDI

**Status:** OPEN
**Blocks:** Phase 2 radiometry, Phase 5 SNR requirements.
**Assumed meanwhile:** A-3 — 70 mm aperture, f/4, 0.75 transmission, 4 ms, no TDI.

**Answer:**

---

### Q4 — Candidate detectors with datasheets

**Status:** OPEN — the most consequential of these
**Blocks:** every SNR number, and therefore every noisy retrieval result.
Rule 6 requires noise in every evaluation, so Phase 4 wrapper results are
provisional until this lands.
**Assumed meanwhile:** A-2 — representative COTS values for silicon CMOS,
standard InGaAs and extended InGaAs.

Needed per part: QE curve, dark current at operating temperature, read noise,
full well, pixel pitch, TEC capability.

The extended-InGaAs numbers matter most, because the A/B/C trade turns on what
the SWIR2 band actually costs in dark current and cooling.

**Answer:**

---

### Q5 — Filter architecture

**Status:** OPEN
**Blocks:** Phase 5 co-registration requirements.
**Assumed meanwhile:** A-3 — unset; separate VNIR and SWIR chains assumed.

Strip filters on one area array, filter wheel, or separate cameras? This drives
band-to-band registration, already flagged as an engineering risk at snow/forest
boundaries. It is also the reason configuration B is attractive: sharing a focal
plane with SWIR1 adds no new cross-chain registration problem.

**Answer:**

---

### Q6 — Cost/SWaP proxies for configurations A, B and C

**Update (James, 2026-10-30; A-41):** bands are chosen on performance, disregarding cost, so this no longer blocks the choice. Cost is still reported with every band option, and rough relative numbers would replace the classes in those tables.

**Status:** OPEN
**Blocks:** ranking bands by marginal retrieval value *per marginal cost*,
which the brief asks for explicitly. Without this the study can only report
marginal value.
**Assumed meanwhile:** nothing quantitative. The qualitative ordering from the
brief is used: VNIR bands are cheap, standard InGaAs is moderate, extended
InGaAs is the main cost/SWaP driver.

Even rough relative numbers (2×, 5×, 10×?) would make the ranking decision-ready.

**Answer:**

---

### Q7 — Accuracy targets per variable

**Status:** OPEN
**Blocks:** the "traced to a target accuracy" column of the Phase 5
requirements table.
**Assumed meanwhile:** none. Full error distributions are reported instead, per
brief section 7.

The brief's principle: tie each target's required accuracy to a CFFDRS threshold
that changes a fire-behaviour prediction. FBP crown-fire initiation depends on
foliar moisture, which is the natural hook for T1.

**Answer:**

---

### Q8 — Priority regions and fuel types

**Status:** OPEN
**Blocks:** nothing yet; shapes Phase 1 scenario priors and Phase 6 data choices.
**Assumed meanwhile:** the full fuel type list from brief section 4, with the
snowmelt-to-green-up window first.

**Answer:**

---

### Q9 — Confirmation of the three-stage architecture

**Status:** OPEN
**Blocks:** nothing in Stage 1. Asked because Stage 1's scope depends on it.
**Assumed meanwhile:** the proposed architecture (1 band design, 2 retrieval,
3 danger synthesis) holds, and this repo is Stage 1 only.

**Answer:**

---

## Raised during implementation

### Q10 — Is PROSPECT-PRO required, or is PROSPECT-D enough for Phase 1?

**Status:** OPEN
**Blocks:** Phase 1 scope.

The Python `prosail` package implements PROSPECT-5 and PROSPECT-D, not
PROSPECT-PRO (verified, see A-7). PROSPECT-PRO's contribution is splitting dry
matter into proteins and carbon-based constituents — which is directly relevant,
because the conifer spring dip is a dry-matter signal (Jolly et al. 2014) and
hypothesis H1 is about resolving Cm.

Using it would mean porting from Féret's R `prospect` package or calling R from
Python. Worth the effort, or start with PROSPECT-D and revisit?

**Answer:**

### Q11 — How should Phase 2 atmospheric modelling run on Windows?

**Status:** OPEN
**Blocks:** Phase 2.

Py6S needs the 6S Fortran executable built separately; libRadtran is effectively
Linux-only. Options: WSL, a container, or precomputed look-up tables. Worth
settling before Phase 2 is planned. See A-8.

**Answer:**

### Q12 — Is the 400–1750 nm ceiling final, given it cannot test H2?

**Status:** OPEN — scope decision already taken, consequence worth confirming
**Blocks:** nothing; shapes what the empirical arm can conclude.

The empirical band pool stops at 1750 nm, i.e. the standard-InGaAs cutoff
(configurations A and B). That deliberately excludes **B12 at 2190 nm**.

The consequence: **hypothesis H2 — "SWIR2 is necessary for curing and 1240 nm
is not a substitute" — cannot be tested empirically** with this data. Neither
can the SWIR1/SWIR2 contrast behind NMDI and NDTI. H2 remains a simulation
question, and the empirical arm can speak only to what configurations A and B
can do.

B12 is free to add to the Sentinel-2 download (it is a band S2 actually
measures, so rule 2 permits it) even though no SAFARI configuration under
consideration carries it. That would let the data say what the extended-InGaAs
detector would buy, which is the main cost/SWaP decision of the whole study.

**Answer:**

---

### Q13 — Does the Sentinel-2 download record its composite window per patch?

**Status:** OPEN — affects the sharpest leakage guard in the covariate set
**Blocks:** correctness of the FWI codes, not just their precision.

The FWI recursion needs the acquisition date to know where to stop, and
`compute_fwi_series` refuses a series extending past it. The assembly script
currently assumes **30 June**, matching the April–June pre-fire composite.

If the real composite end varies per patch and is later than assumed, the
spin-up window would reach into the fire period and the fire's own weather
would propagate forward into its own predictor. The guard only protects against
what it is told.

Is the composite window recorded anywhere per patch, or can the download be
changed to record it? See A-14.

**Answer:**

---

### Q14 — Which patches get the spectral FMC estimate, and from what?

**Status:** OPEN — blocks the MEASURED and AUGMENT arms
**Blocks:** two of the three foliar-moisture arms.

The BASELINE arm works today: FBP's equation from elevation, latitude/longitude
and date. The MEASURED and AUGMENT arms need an actual spectral estimate of
foliar moisture per patch, and nothing currently produces one.

Options, roughly in increasing effort: a published LFMC index from the
available bands; a regression trained on Globe-LFMC 2.0 (which the brief notes
has **no Canadian sites**, with US jack and red pine the nearest analogues); or
the simulation-trained retrieval this repo's Phases 1–4 are meant to build.

The last is the scientifically right answer and the slowest. Which one feeds
the empirical arm?

**Answer:**

---

### Q15 — Do B8 and B8A both stay in the candidate pool?

**Status:** OPEN — flagged automatically by the validator
**Blocks:** nothing; affects how the ranking should be read.

`safari-bands validate` flags two near-duplicate pairs in the Sentinel-2
candidate set: **B7/B8** (59 nm apart, mean FWHM 68) and **B8/B8A** (23 nm
apart). That is not a defect in the configuration — S2's B8 is a broad 115 nm
NIR band that genuinely overlaps both the narrow B8A and B7.

It matters because near-duplicate bands are exactly the Kanyini failure mode
the rules exist to avoid: its importance rankings picked VIIRS I2 and M7, which
share 846–885 nm. A greedy selection over this pool will face the same
situation honestly rather than by construction, but the result needs reading
with it in mind — "B8 or B8A" may be close to arbitrary.

Keep both and let the nested ranking choose, or drop B8 in favour of the
narrow B8A up front?

**Answer:**

---

### Q16 — Can a later SCANFI time step be wired in?

**Status:** OPEN
**Blocks:** isolating the vintage explanation in the fuel-type comparison, and
the staleness of every SCANFI-derived attribute.

`_select_time_step` returns 2020 for every patch year, though SCANFI v2
publishes 5-year steps to 2025. That pins the comparison against the 2024 fuel
layer to a fixed four-year gap and makes the vintage explanation untestable —
the clean experiment is to re-run SCANFI at the layer's own vintage and watch
the disagreement collapse, and that cannot currently be run.

Is 2020 a deliberate choice (the only step validated, or the only one the
ecology model was trained against), or just the step that was wired first? If
the latter, the remote reader already builds filenames by time step, so adding
2025 may be close to free.

Note it is not purely free scientifically: changing the step changes what the
ecology model was distilled from, so Stage 1 labels and any existing checkpoint
would need re-examining.

**Answer (2026-10-23, measured):** yes, and it is done. All nine steps
(1985-2025) are hosted; `scanfi.py` now takes `time_step=` (a year, or
`"pre_fire"` = latest step strictly before the fire year), writes
`*_scanfi_v2_<year>.npy` beside the untouched legacy file, and keeps 2020 as
the default so the ecology labels and checkpoints are unchanged. Measured on
the fire patches (`scanfi_vintage_leakage.py`): the 2020 step already shows
the 2019 and 2020 fires, is clean for 2021-2023 (90 of 99 fire patches), and
2025 shows every fire. See [ASSUMPTIONS.md](ASSUMPTIONS.md) A-16 and A-25.

---

### Q17 — Should fuel-type agreement be scored on unburned patches only?

**Status:** OPEN — provisional answer already acted on
**Blocks:** the threshold calibration, which is running on unburned only.

On fire and confuser patches the derived and published fuel types describe
different ground, because the patch burned between SCANFI's 2020 and the
layer's 2024. Calibrating thresholds there would tune them against
disturbance rather than against the derivation's error, so the calibration run
is restricted to unburned patches.

That is almost certainly right, but it has a cost worth naming: unburned
patches are, by selection, stable forest. Thresholds fitted there may not
transfer to the recently disturbed and regenerating stands that carry the most
fire interest — and those are exactly the stands the mission exists to watch.

Accept the restriction, or find a disturbance mask that lets burned patches be
included with their post-fire state properly accounted for?

**Answer:**

---

### Q18 — Port the FBP behaviour equations, or compare against FWI only?

**Status:** OPEN — decides how far the CFFDRS comparison reaches
**Blocks:** one rung of the comparison ladder, not the ladder itself.

The study now compares our rating against CFFDRS rung by rung: the raw weather
inputs, each FWI code individually, the FWI subsystem output, each FBP input
individually, the FBP subsystem output, and then our model with and without
those covariates.

Every rung but one is free. `src/data/fwi.py` already emits FFMC, DMC, DC, ISI,
BUI and FWI; `src/data/fbp.py` emits the FBP *inputs* (foliar moisture, wind
direction, percent slope, aspect). The **FBP subsystem outputs** — rate of
spread, head fire intensity, crown fraction burned, fire type — are **not
implemented**, and there is no Python package for them; only the CRAN `cffdrs`
R package covers both systems.

Porting means the fuel-type-specific rate-of-spread coefficients plus the
crown-fire and intensity equations. Sizeable but bounded, and the reference
implementation is open (GPL-2 -- not MPL-2.0 as first written here; checked 2026-10-23 from the installed package. The port therefore implements the published equations and uses the package only for reference outputs).

The question is whether head fire intensity is worth that, or whether FWI as
the operational danger rating is a sufficient baseline. FWI is what a duty
officer actually reads; HFI is what FBP predicts. Note also the NRCan warning
recorded in [ASSUMPTIONS.md](ASSUMPTIONS.md): **FWI2025 must not be used with
FBP1992**, so a port has to pair with the classic Van Wagner codes `fwi.py`
already implements, not with `cffdrs-ng`.

**Answer (James, 2026-10-23):** port it. FBP's own outputs (ROS, HFI, CFB,
TFC) plus the published sustained-ignition relationships become the
non-learned "CFFDRS as is" baseline (R0) that every imagery slot is measured
against; validated against the `cffdrs` R package. Paired with Van Wagner
1987 codes (A-26, which also records the NRCan warning this question cites --
it was not in fact in ASSUMPTIONS until now).

---

### Q19 — Which framing is the headline for the CFFDRS comparison?

**Status:** OPEN — affects what the study claims, not what it runs.
**Blocks:** nothing; both framings are computed either way.

Scored unconditionally ("did this pixel burn"), CFFDRS is at a structural
disadvantage: FWI and FBP predict fire *behaviour given ignition*, not where
fire starts. That is FOP, which is out of scope by decision. A low CFFDRS score
there is evidence the comparison is mis-specified, not that the operational
system is poor — and it would be easy to write up as the latter.

Scored **within fire** (given this burned, how severely), ignition is
conditioned out and CFFDRS is asked the question it was built for. That is the
fair comparison and the defensible headline.

The catch is that within-fire severity means CanLaBS, which is itself
NBR-derived and so reintroduces SWIR circularity — the reason it was kept out
of scope in the first place. Is there a severity measure that is not a
spectral index?

**Answer:**

---

### Q20 — How is the polygon product defined and scored?

**Status:** OPEN — the largest gap between the report and the experiments
**Blocks:** substantiating the mission's stated PRIMARY product.

The report names wildfire-risk polygons as the primary scientific and
operational product. Every metric in this study is per-pixel: `auc_px`, AP,
IoU, ECE. Nothing in any of the three repos produces a polygon or scores one —
the only polygon code reads NBAC perimeters *in*.

That matters because the two can diverge. A model can score well on `auc_px`
and still fragment into hundreds of unusable slivers, and no current metric
would catch it. The reverse also holds: a model that is mediocre per-pixel but
produces clean, correctly-placed polygons may be the better operational
product.

What has to be decided before it can be measured:

- **Extraction.** Threshold then contour, or something smarter? The threshold
  choice is already flagged as operational rather than statistical
  (`stage-a.md`: fix an acceptable false-alarm rate and take the best recall).
- **Metrics.** Polygon-level precision and recall against NBAC perimeters,
  plus a fragmentation measure (count and size distribution for a given burned
  area) and boundary agreement.
- **Minimum useful size.** A 20 m-grid polygon of a few pixels is noise, not a
  product. What is the floor?

**Answer:**

---

### Q21 — Measure the downlink budget rather than asserting it?

**Status:** OPEN — easy to do and easy for a reviewer to check
**Blocks:** nothing; strengthens a quantified report claim.

The report claims polygons of "a few kilobytes" replacing scenes of "hundreds
of megabytes", a reduction of "several orders of magnitude". The arithmetic
supports it: at the placeholder 30 m GSD with 9 surface bands, a 100 km scene
is ~150 MB at 12 bits, and 20 polygons of 30 vertices is ~5 KB, which is about
10^4-10^5.

But that is a calculation, not a measurement, and it is the claim a reviewer
can most easily check. Once polygons exist (Q20), the real product size should
be measured from real model output across the scene types, and reported as a
distribution rather than a single figure — a fire-heavy scene produces more
polygons than an unburned one, and the worst case is what sizes a downlink.

Note the GSD and swath are still placeholders pending **Q2**, so the scene-size
half of the ratio moves with that answer.

**Answer:**

---

### Q22 — Which Essential Climate Variables, specifically?

**Status:** OPEN
**Blocks:** a secondary claim in the report, with nothing behind it yet.

The report offers preprocessed imagery for "mapping multiple Essential Climate
Variables". No ECV is currently named, produced or validated anywhere in the
project.

The nearest existing material is the SCANFI-distilled ecology head, which
already predicts above-ground biomass, canopy height and crown closure — all
ECV-adjacent (GCOS lists Above-Ground Biomass and Land Cover among the
terrestrial ECVs). Framing one or two of those as the ECV claim would make it
concrete and is largely work already done.

Which variables, and against what reference would they be validated?

**Answer:**

---

### Q23 — Is a SWIR band above 1700 nm worth an extended detector, for NDLI?

James set the terms: the 1750 nm top of the Chameleon SWIR envelope is
nominal, and a band above 1700 is **only consequential if there are relevant
indices that need it**. So: there is exactly one, and it is not a minor one.

**NDLI, the Normalized Difference Lignin Index, uses 1680 and 1754 nm.**

That matters because lignin is the curing signal. The brief routes T2 (curing
/ NPV fraction) through cellulose and lignin absorption near 2100 nm, and
hypothesis H2 says SWIR2 is *necessary* for it. SWIR2 is not on offer — the
sensor stops at 1750 and extended InGaAs is outside the two-sensor decision
(A-18). NDLI is therefore the **only in-range route to the curing target**.
Without it, T2 is unreachable by this payload at all, and the study's answer
on T2 reduces to "we cannot measure it".

What else lives up there, for completeness:

| Index | Bands | In range? |
|---|---|---|
| NDNI (nitrogen) | 1510, 1680 | **yes**, both comfortably inside |
| NDLI (lignin) | 1680, **1754** | 1754 is past both 1700 and the nominal 1750 |
| CAI (cellulose) | 2000 / 2100 / 2200 | no — needs SWIR2 |

So the question is narrow and answerable: **is T2 worth a detector that
responds at 1754 nm?**

The cost side. Standard InGaAs is ~0.40 QE at 1700 in our modelled curve
(A-19) and falls steeply beyond, so 1754 means either a part with a longer
cutoff — a 1.9 µm extended variant, cheaper than the 2.2 µm part configuration
C would have needed, but still extended, with deeper cooling and higher dark
current — or accepting a band with very low and thermally unstable response.

Three ways this could go, and the study can inform all three:

1. **Drop it.** Four bands inside 1000–1700, T2 declared out of scope for the
   payload, and the results note says so plainly rather than implying curing
   is covered.
2. **Take it on standard InGaAs anyway** and measure what the low QE costs.
   The sensor model exists to answer exactly this: convolve a 1754 band
   against the falling QE curve, propagate the SNR, and see whether NDLI
   still separates cured from green grass. If it does at realistic SNR, the
   band is nearly free.
3. **Extended detector.** Only justified if (2) fails AND NDLI turns out to
   carry T2 well in hyperspectral data where the band is noise-free.

**Note the ordering.** (2) and (3) both need an NDLI-versus-curing result
first, and no curing label exists anywhere in the current data — the ecology
set is eight treed and wetland classes with no grassland at all. So this
question cannot be settled empirically until there is either a curing label
or hyperspectral data with one. It should not block the VNIR decision, which
is independent.

**Answer:**

---

### Q24 — Use WorldView-3 for BOTH halves, not just the SWIR?

James's plan is to use WorldView-3 data to supply the SWIR bands Sentinel-2
lacks, so the Mantis SWIR mode can be analysed. That works — WV-3's four
in-range SWIR bands (1209, 1572, 1661, 1730 nm) are real measurements, which
is what rule 2 requires of a multispectral archive.

**But WV-3 also carries eight VNIR bands**, and that changes the better plan:

| | WorldView-3 | Mantis |
|---|---|---|
| VNIR | 8 bands, 400–1040 nm, 1.24 m | 6 bands, 400–1000 nm |
| SWIR in range | 4 bands, 1209–1730 nm, 3.7 m | 4 bands, 1000–1750 nm |

So WV-3 alone is a **12-band co-registered analogue of Mantis MS+SWIR** — and
co-registered in exactly the way the dichroic design is (A-20): one platform,
one instant, one geometry.

Pairing WV-3 SWIR with Sentinel-2 VNIR would instead introduce a cross-
platform registration and timing mismatch that the real instrument does not
have. It would measure a harder problem than the one being designed, and a
poor combined-mode result could be an artifact of the pairing rather than a
property of the bands.

**Recommendation:** use WV-3 for both halves when evaluating the combined
mode, and keep Sentinel-2 for the VNIR-only question, where its ten in-range
bands and wall-to-wall free coverage are the better instrument.

### Q25 — Is a 2023-burn-only lead time enough for the SWIR evidence?

**The situation.** The AVIRIS-NG pool that is both pre-fire and published is
42 lines (A-21), and 35 of them precede a burn in 2023 alone. So the
dominant design is "imaged in 2022, burned in 2023": a one-season lead time,
measured once.

**Why it matters.** The SWIR bands exist to sense fuel moisture and dry
matter, both of which vary within a season. A one-year lead says whether the
spectrum before a fire differs from the spectrum before no fire; it does not
say how far ahead that difference is readable, which is the question a
monitoring mission actually faces. The 2018 lines (12 of the 42, with burns
in 2019-2023) are the only multi-year lead available, and twelve lines is
thin for a curve.

**What we would do about it, in order of cost:**
1. Accept the one-season design and say so plainly in the Phase 6 note. The
   band-placement answer does not need a lead-time curve.
2. Add post-fire lines (`--all-lines`) for severity and recovery, which is a
   different question but uses data already paid for.
3. Extend NBAC past 2023 as perimeters are published; every new fire year
   turns some of the 143 published 2022 Canadian lines into pre-fire ones.
   This is the cheapest real improvement and needs no new imagery.

**For James:** is a single-season lead acceptable evidence for the SWIR
specification, or does the spec need the multi-year read that only option 3
can eventually give?

### What to check before committing

1. **Coverage and cost.** WV-3 is commercial. Archive holdings over boreal
   Canada — and specifically over our 292 fire and 279 ecology patches — are
   unlikely to be dense, and tasking is expensive. This is the binding
   constraint, not the science.
2. **Resolution ratio.** WV-3 is 1.24 m VNIR against 3.7 m SWIR, a 3× ratio;
   Mantis has them equal. Aggregating VNIR to 3.7 m is honest downsampling
   and matches the instrument being designed.
3. **Band placement differences.** WV-3's VNIR set is not Mantis's — it has a
   yellow band, two NIRs and one red edge, where the S2-derived candidate
   pool has three red edges. It is an analogue, not a replica, so it answers
   "does SWIR add over VNIR" better than it answers "which six VNIR bands".
4. **Labels are not the blocker.** SCANFI and NBAC are national rasters, so
   any Canadian WV-3 footprint can be labelled with the same machinery
   already running on the Sentinel-2 patches.

**The division this suggests**

| Question | Instrument |
|---|---|
| Which 6 VNIR bands | Sentinel-2 — 10 in-range bands, free, wall to wall |
| MS vs HS *reach* (B1, B9) | Sentinel-2 |
| Which 4 SWIR bands | WorldView-3 (4 real in-range), or hyperspectral to tune centres |
| Does SWIR add over VNIR | WorldView-3, both halves co-registered |
| What 96 HS bands buy over 6 | hyperspectral only — AVIRIS-NG, EnMAP, PRISMA |

**Answer:**

---

### Q26 — Library access for the two paywalled ignition papers?

**Status:** OPEN
**Blocks:** the ignition branch of R0 (plan P1), not the spread or intensity
branches.

The ignition receptivity branch needs exact coefficients from
Beverly & Wotton (2007), *IJWF* 16:161-173, doi:10.1071/WF06072 (logistic
P(sustained flaming) from FWI components by fuel category) and
Wotton & Beverly (2007), *IJWF* 16:463-472, doi:10.1071/WF06087 (FFMC adjusted
to litter moisture by forest type, season and stand density -- the canopy-
closure slot). Both are behind the CSIRO paywall. The third source,
Wotton & Wheatley (2025), *IJWF* WF24164 (DMC and lightning ignition), is open
access. Can ÉTS library supply the two PDFs, so the coefficients come from the
papers rather than from memory?

**Status (2026-10-24): PARTLY ANSWERED.**

**Answer:**
- **Beverly & Wotton (2007): obtained** from James. The Table 6 coefficients are implemented in `Fire_Risk_Model/src/data/ignition.py`, and the tests reproduce the paper's own worked probabilities (A-30).
- **Wotton & Beverly (2007): requested** by James. `instand_ffmc` keeps refusing to run until it arrives.
- **Wotton & Wheatley (2025): read.** It publishes only shape-constrained GAM curves (Figs 2–3). The table of estimates per integer DMC is "available from the authors". The paper also finds no support for the operational DMC = 20 threshold. Until the authors' table is in hand, lightning ignition stays on the GLC-X-42 DMC classes. **Optional follow-up:** James could ask Mike Wotton for that table.

---

### Q27 — Unpack NBAC 2024/2025 for the 13 unmatched confusers?

**Status:** OPEN — the zips are held (downloaded 2026-10-23)
**Blocks:** fire dates for 13 of 108 confusers.

Thirteen confusers precede fires dated 2022-2026 with no NBAC polygon at
their location in the years matched so far; most need NBAC 2024 or 2025.
Unpack them into `data/nbac/` and re-run `nbac_fire_dates.py`, or drop those
confusers from the fire-date design?

**Answer (James, 2026-10-23): unpack.** Done -- and it did not help: none of
the 13 has an NBAC polygon at its location in 2022-2025 (three would need
2026, which NBAC does not yet cover). They are most likely NFDB sites whose
fires were too small or off-centre for NBAC to map at the patch. They take
latitude-band pseudo-dates like the other negatives (A-24); the Stage C NFDB
fetch can recover their real dates.

---

### Q28 — Process weights and the hardware budgets for the CubeSat decision

**Status:** OPEN — placeholders written into A-29 so the rules exist before
results do
**Blocks:** nothing until plan P12; the rules are pre-registered regardless.

The decision synthesis (A-29) combines evidence across ignition, spread and
intensity (equal weights until set -- Q1 restated per process) and picks the
board against a per-scene latency budget and a power budget that are not yet
known. What latency per scene and what orbit-average power can the onboard
model have?

**Answer (James, 2026-10-23):** derive them from
`CubeSat_Sensors_and_Lenses.xlsx`; meet the latency, then minimise power.
Derived: <= 91 s per 1000 x 1000 x 6-band scene (buffered, 500 km),
real-time 4.6 s reported as a bonus, no processor power cap. Process weights
stay equal (Q1). Recorded in A-29.

**Follow-up (James, 2026-10-29):** the placeholder budgets are accepted, and the
sensor noise stays the placeholder. The SWIR-camera case is added to A-29 from the
same sheet: the latency budget is unchanged (<= 91 s per joint scene); storage
grows to 2.1-3.1 GB per orbit; neither SWIR camera in the sheet reaches SWIR2.

**Latency rechecked (James, 2026-10-29):** the required budget is now <= 44 s per
1000 x 1000 px scene (a 2,560 km boreal pass, processing in sunlight only), not 91 s;
the camera keeps the sheet's geometry and is assumed to carry the bands P12 selects.
Table in A-29.


---

### Q29 — Three design choices before the second slot sweep

**Status:** OPEN (raised by P7, 2026-10-26)
**Blocks:** a meaningful E-38, and any imagery-correction result that is more than a recalibration.

1. **Curing on CWFIS fuel.** The SCANFI fuel tree assigns no O-1 pixel, so `r3_curing` changed nothing: its delta was exactly 0. CWFIS 2019 fuel has O-1b on 4.6 % of pixels. Should the curing run, and its twin, move to CWFIS fuel? This adds two configurations and leaves SCANFI as the fuel source everywhere else.
2. **Corrections that carry only a shift.** Every bounded correction learned a near-uniform shift toward less crown fire and sat near its bound (P7-C1). The shuffled twin learned the same shift, so nothing spatial reached the score.
   - Proposed: give each slot a learned, imagery-free offset, so the imagery head models only the deviation from it, and widen the bound or move it off the tanh's flat part.
   - This changes what "correct form" means for E-36 and E-37, so it would be registered as a new arm, not swapped in.
3. **R2's within-patch gap to R1** (−0.025). R2's residual is the same network as R1, so capacity is not the difference. What differs is the zero start and the physics terms alongside it, so R2 settles in a worse place inside patches. Should a variant try warm-starting the residual from R1, or a higher learning rate for the residual? Or is the gap the cost of keeping the physics, to be reported as such?

---

### Q30 — The CWFIS archive: as issued, or reprocessed? And is older FBP held anywhere?

**Status:** OPEN (raised 2026-10-26, with E-55 and E-56)
**Blocks:** how E-55 is read; whether E-56 needs a new 2024–2025 cohort at all.

The CWFIS GeoServer (`cwfis.cfs.nrcan.gc.ca/geoserver`, WCS, `time=YYYY-MM-DD`) archives these daily 2 km grids:

| Grid | Archived from |
|---|---|
| FWI (`public:fwi`) | 2018-01-01 |
| Fire danger class (`public:fdr`) | 2018-01-01 |
| FFMC, DMC, DC, ISI, BUI | 2024-01-01 |
| HFI, ROS, CFB, SFC, TFC, FMC, fuel type | 2024-01-01 |
| Green-up, grass curing | 2024 |

Two things the documentation does not say:

1. Are the archived grids the values CWFIS published on the day, or later reprocessing (for example, with late station reports or a changed interpolation)? E-55 compares against "what operations used", which only the as-issued values are.
2. Does CWFIS or the CFS hold FBP grids before 2024 that are not served? If so, E-56 could run on the existing 2019–2023 cohort instead of a new one.

Both are questions for CWFIS (cwfisitnotify-scifvtinotification@nrcan-rncan.gc.ca, from their data-services guide).

**Answer (James, 2026-10-26):**
1. **Curing:** add the CWFIS-fuel curing configurations. Done: `r3_curing_cwfis` and its twin, against `r2_cwfis`, scored on O-1 pixels (E-38's runner).
2. **Offset:** add `r3_pc_offset` alongside the existing arms. Registered as E-57, with its shuffled twin. The offset is a learned imagery-free constant in units of the bound.
3. **R2 gap:** register a variant that starts R2's residual from a trained R1, or gives it a higher learning rate. Registered as E-58, with both arms:
   - `r2_warm`: R1 is trained first within the same fit;
   - `r2_lr10`: the residual trains at 10× the learning rate.
   R1 and R2 rerun in the same sweep for pairing.

**Note (2026-11-22), part 2, for FMC only:** yes. The CFS sent 2019–2023 daily FMC grids (`Fire_Risk_Model/data/FMC/forJames`, arrived 2026-11-16) that GeoServer does not serve. They are issued FBP FMC, not measurement; see A-58. Other FBP outputs (ROS, HFI, fuel type) before 2024 are still not in hand. Part 1 stays open. (The answer block above appears to address a different question's arms, not Q30's two parts; check where it belongs.)

---

### Q31 — P7d: standard and foundation models as fire danger rating

**Status:** OPEN (raised 2026-10-27). Deferred by James: "make sure the model experiments are written somewhere so we can address them later, please focus on P6".
**Blocks:** nothing now.

James asked whether standard models could take the CFFDRS inputs and give a more accurate fire danger rating, naming TESSERA, AlphaEarth Foundations and Prithvi. The proposal is in [`docs/P7D_FOUNDATION_MODELS.md`](P7D_FOUNDATION_MODELS.md): seven models (adding Galileo, Presto, DOFA and gradient-boosted trees), leakage rules, arms, metrics and draft predictions. To decide when P6 allows:

1. Approve or amend the model list.
2. Run it alongside or after P6.
3. Accept ~35 GB of embedding sidecars and a B12 fire repack.

Predictions are registered only after approval and before any data is fetched.

---

### Q32 — E-60's reference conflicts with rule 3: what should snow-off dates be judged against?

**Status:** OPEN (raised 2026-10-27, before any P6c code or data)
**Blocks:** P6c (snow-off estimator) and E-60.

As registered, E-60 judges a visible/NIR-only snow-off date against the **NDSI-based** date. That makes an index threshold the reference truth, which rule 3 forbids: NDSI is one of the candidates under test, not ground truth.

Options:

1. **Station snow on ground** *(recommended)*. The CWFIS `fwi_obs` exports we hold carry `sog` (snow on ground) per station-day: a measurement, independent of any index. Both Sentinel-2 dates (NDSI and VNIR-only) would be judged against the station's snow-off date, for patches within a set distance of a reporting station.
   - E-60 would be amended before any data: "within 7 days of the station snow-off date, as close as NDSI".
2. **Downstream skill only (E-18).** No date truth. Compare the fire-skill change from each date source through the FWI start-up. Clean under rule 3, but it says nothing directly about date accuracy.
3. **Both 1 and 2.**

ERA5-Land snow is a model, so it's another candidate source, not truth. MODIS snow products are NDSI-based too, so they don't escape rule 3.

**Answer (James, 2026-10-27): option 1, station snow on ground.** E-60 is amended before any data. NDSI is now one candidate among the snow indices, not the truth.

---

### Q33 — CWFIS "snow on ground" is mostly a gridded analysis, not a measurement

**Status:** OPEN (raised 2026-10-27, after Q32's answer and before any P6c result)
**Blocks:** P6c and E-60.

Q32 chose the CWFIS stations' snow on ground (`sog` in `fwi_obs`) as E-60's truth. Checked before use, it isn't a measurement for most stations:

- **Fractional values.** Values come in fractional centimetres (0.15, 9.49, 10.72). Of ~1,400 stations reporting snow, only 4–6 report whole centimetres throughout. ~900 report mostly fractional values, every year 2010–2026.
- **Neighbours track each other.** Neighbouring stations track each other day by day (Discovery Island and Esquimalt Harbour, Victoria: 9.49 and 8.91 cm on 2 April 2024).
- **Implausible values.** It reports ~9–10 cm of snow at sea level in Victoria through April 2024.

That is the signature of a gridded snow analysis sampled at station points, a model product like ERA5, which Q32 already ruled out as truth.

Options:

1. **ECCC climate-station observations** *(recommended)*. Environment and Climate Change Canada's historical daily climate data report "Snow on Grnd (cm)" observed at climate stations, in whole centimetres. It's free, through the bulk climate-data download, and is a genuine measurement. Station counts and coverage for 2018–2024 still need checking.
2. **Downstream skill only (E-18).** No date truth.
3. **Use the CWFIS analysis anyway,** labelled as an analysis, not truth. Not recommended: it repeats the rule-3 problem in another form.

The Sentinel-2 extraction at stations (`build_snow_obs.py`) works with any station truth; only the truth module changes.

**Answer (James, 2026-10-27): option 1, ECCC climate stations.** `Fire_Risk_Model/scripts/python/fetch_eccc_snow.py` reads daily snow on ground from the MSC GeoMet API. A 60-station check found observed whole centimetres, with flags T (trace) and E (estimated); 50 of 60 stations report it. Flag E is dropped and T counts as no measurable snow.

---

### Q34 — Rule 7 narrows E-61's registered SWIR windows

**Status:** ANSWERED (2026-10-30)
**Answer (James, 2026-10-30):** Keep rule 7 as encoded (option 1). The grid in A-40 stands, and no aircraft-window arm is added.

E-61 registered candidate SWIR centres in 1003–1359, 1414–1749 and 1970–2400 nm. Those are the gaps in AVIRIS-NG's own bad-band list (A-22), which describe an airborne sensor. Rule 7, as `atmospheric_windows.yaml` encodes it, also forbids:

- **1262–1288 nm**, O2. This is why the brief puts the moisture band at 1230–1250.
- **1330–1359 and 1414–1490 nm**, water vapour. This includes the 1450 nm leaf-water feature, which is unusable from orbit.
- **1970–1980 nm.**

The standard InGaAs config (a placeholder, Q4) also cuts off at 1700 nm, not E-61's 1750. The exported grid therefore has no standard-arm candidate above 1690 nm and none in the regions above. The forbidden-region edges are themselves placeholders (A-1), awaiting a 6S/libRadtran transmittance run.

Options:

1. **Keep rule 7 as encoded** *(recommended; what runs now)*. The CubeSat flies above the whole water column, so airborne usability is not orbital usability.
2. **Add a flagged sensitivity arm** with the registered airborne windows, reported beside the rule-7 arm and never used for the specification.
3. **Move the forbidden-region edges** once a transmittance run exists (A-1). That changes the config, not this experiment.

---

### Q35 — What the ecology labels can and cannot say about bands

**Status:** PARTLY ANSWERED (2026-10-30; A-44)
**Answer so far (James, 2026-10-30):** Point 1: use independent labels; the lidar and ground-plot searches are built (A-44), and James is requesting exact NFI coordinates. Point 2: split open ground into the existing grass, slash and non-fuel classes rather than add a new one. James, 2026-11-01: shrub goes to grass (O), and fetch a harvest layer for slash; built into `aviris_v3` (A-44). James, 2026-11-01: slash stays at 5 years, bryoids are fuel (O), and the ecology pack takes the same labels. Built into `aviris_v4` and `ecology_v3` (A-44); eco_v2 reruns on Nibi.
**Result on point 1, 2026-11-02 (`docs/results/P6/p6a_external_labels`):** SWIR holds up against labels not mapped from Landsat. On 14,232 ground plots, SWIR1 lowers percent conifer RMSE by 1.51 % [1.25, 1.70] and height by 0.33 m [0.22, 0.40] over six VNIR bands, in 5 of 5 folds. Lidar height agrees in direction and size with SCANFI height, on a partial pack. SWIR is second, not first, on plots, but plots are forest only. Open: why percent conifer gains 8 % on plots and nothing on AVIRIS-NG against SCANFI.
**Blocks:** nothing now. It shapes how P12 weighs the P6a rankings, and the next ecology run.

Two things about the SCANFI labels limit what the P6a band rankings mean (`docs/results/P6/p6a_ecology`).

1. **SCANFI is mapped from Landsat, SWIR included.** E-22 found SWIR first in 13 of 15 searches. Some of that may be the labels favouring the bands they were mapped from, the circularity the brief warns about (section 8). It is not rule 3's case (no CFFDRS output or index threshold), but the SWIR ranking is not independent evidence either. The ground check is NFI plot data or the Globe-LFMC sites, where structure and species are measured, not mapped.
2. **The fuel family target's D class is mostly open ground.** The CFS tree gives every pixel under 10 % closure the D-1/2 code (A-11), so 82 % of D pixels are tundra, rock or glacier. The family head mostly separates forest, open ground and water.

Options for the next ecology run:

1. **Add an open class** *(recommended)*. Closure under 10 % becomes "open" in the estimator's family target only. The fire-side fuel slot keeps the CFS tree. The class comes from SCANFI closure, so no new label source is needed.
2. **Score family on forest pixels only** (closure ≥ 10 %), and report open ground separately.
3. **Keep as is,** with the caveat stated wherever family skill is quoted.

For point 1: weigh the P6a rankings against the AVIRIS-NG search (same labels, but bands not tied to Landsat's) and, when available, against plot-measured structure.

---

### Q36 — The issued CWFIS grass curing starts in 2024: how should E-38 meet it?

**Status:** OPEN (raised 2026-10-29, at the start of P6b)
**Blocks:** E-38's comparison with the operational curing source. P7c's comparison with the 80 % FBP default stands.

CWFIS publishes grass curing as a time-enabled WCS layer (`public:grasscuring`): 1 km, NDVI-based, 0 = green and 100 = fully cured, the FWI2025 remote-sensing option. Its archive starts on **2024-01-01** (DescribeCoverage, 2026-10-29), as the issued FFMC to FBP outputs do (E-56). Every fire in our cohort burned in 2019–2023, so none has an issued curing value.

Options:

1. **The 2024–2025 cohort** *(recommended)*. Build the patches, composites and dated weather for 2024–2025 fires (E-56, already registered). That unlocks issued curing for E-38 and the issued FBP outputs for E-56 at once, and gives an out-of-time test for the 2019–2023 models.
2. **Reconstruct the CWFIS curing for 2019–2023** from NDVI as CWFIS describes it, labelled "reconstructed (ours)" (A-36). Quicker, but it is not what was issued, and the published method details need checking first.
3. **Leave E-38 against the FBP default only.** The P7c result (+0.013 against R2 on O-1 pixels) stays the comparison.

Grass is scarce in the current cohort (O-1b on 4.6 % of pixels on the CWFIS fuel layer, none in SCANFI), so any curing result there is small-n; the 2024–2025 fires may not have more.

### Q37 — One nadir CubeSat revisits a point every 1.5–3 months: is that the mission, or does it point, fly lower/higher, or fly more than one?

**Status:** ANSWERED (2026-10-30; A-41)
**Answer (James, 2026-10-30):** Map slowly and accept it (option 4). The satellite looks straight down every time, with no pointing. The altitude is not ours to control: assume anywhere from 500 to 650 km.

**What follows (A-41).**
- **Revisit across that range** (`EO_Simulation/results/tables/repeat_sweep.csv`; nadir, no clouds; days until every point at a latitude is seen once):

  | Camera | 45 N, median (10–90 %) | 65 N, median (10–90 %) | Altitudes that never cover 45 N within a year |
  |---|---|---|---|
  | VNIR (32 km) | 91 d (63–202) | 56 d (40–122) | 6 of 76, 500 km among them |
  | SWIR (18 km) | 161 d (106–252) | 102 d (63–202) | 11 of 76 |

  Clouds lengthen all of these.
- **SAFARI's products are the slow fuel-structure slots:** fuel type, percent conifer, closure and height (the P6a estimators).
- **Fast variables come from elsewhere:** snow-off/start-up (E-18, E-60), green-up (E-40), curing (E-38) and LFMC come from Sentinel-2/HLS or the issued CWFIS products. SAFARI imagery of them serves only to calibrate and validate.
- **Budgets use the worst altitude in the range:** the onboard processing budget binds at 500 km (≤ 43 s per scene, A-29), and so do the fewest ground contacts (minimum 2 per day).

**Blocks:** the product cadence in the proposal. Whether imagery estimators that need dense time series are viable from SAFARI alone (snow-off E-18/E-60, green-up E-40). The altitude placeholder (500 km).

**The finding.** The simulation is OrbitPy over a year, with the 32 km VNIR and 18 km SWIR swaths, nadir only and no clouds. To see every point of the forest belt once, the camera needs at least circumference × cos(latitude) ÷ (swath × orbits per day):

| Camera | 45 N | 65 N |
|---|---|---|
| VNIR (32 km) | 58 days | 35 days |
| SWIR (18 km) | 104 days | 62 days |

That floor assumes the tracks interleave perfectly. At many altitudes they don't, because the ground track repeats first.

- **500 km is one of those altitudes.** It is close to a 5-day repeat (76 orbits). It revisits the same 20 % of the belt every 5 days and never sees the rest.
- **620 km** is close to a 16-day repeat. It sees 75 % of the belt in 30 days and every point at 45 N in about 91 days.

The camera images about 300 scenes a day, so the data budget is not the limit. Geometry is.

Sentinel-2's 5-day revisit is what the P6 snow-off and green-up estimators were built on; the E-60 sampling floor was 7.5 d at that cadence. At a 2-month revisit, a date estimate from SAFARI alone is impossible. SAFARI could still refine one that Sentinel-2/HLS supplies.

**Options:**

1. **Pointing (tasked imaging)** *(recommended to simulate next)*. Roll the spacecraft to image target areas: high-risk fuels, fire-weather hotspots from CWFIS, validation sites. With ±30° roll at 500 km the reachable strip is about 580 km wide, so a given target can be reached every 1–3 days. Cost: attitude control and slew time, which eats into the 300 scenes per day. OrbitPy models this as a field of regard, so it is a one-line change to the simulation.
2. **Choose the altitude for drift, not a round number.** Avoid short repeats (e.g. 570–590 km or 650–690 km cover 45 N in 50–70 days, close to the floor). This changes the revisit by a factor of about 1.5, not 10.
3. **A constellation.** N satellites in the same plane divide the revisit by about N.
4. **Accept it.** SAFARI maps fuel structure, which changes slowly (fuel type, % conifer, closure, height: the P6a estimators), every 1–3 months. Fast variables (LFMC, curing, snow-off) come from Sentinel-2/HLS, with SAFARI as a calibration and validation source.

Options 1 and 4 combine naturally: a background mapping mode plus tasked targets.

---

### Q38 — P12's stability clause: what has to be "stable" before a band is chosen?

**Status:** ANSWERED 2026-11-05: option 1 (raised the same day, before any P12 band decision)
**Blocks:** which band sets enter E-46's option table as "stable", and whether a consensus set needs a re-scoring run on the cluster.
**Assumed meanwhile (A-49):** nothing is excluded for instability; every option shows how often each of its bands was chosen.

**What the clause is.** A-29 says every chosen band must be "selected in at least 4 of 6 folds". Band selection runs inside each training fold (rule 5), so each fold's search returns its own nested sets, and they differ. The clause guards against flying a band that one lucky split happened to pick. A band the searches pick in most folds is a property of the data; a band picked in one or two is noise.

**Why it needs restating.**

1. **The count no longer fits.** A-29 counted 6 folds. The searches now run 5 outer folds × 3 seeds = 15 searches, and seeds share their blocks, so 15 is not 15 independent votes.
2. **Searches rarely agree on a whole set**, only on most of its bands. In eco_v3's equal-weight search:

   | k | distinct sets among 15 searches | most common set | bands chosen in at least 10 of 15 |
   |---|---|---|---|
   | 4 | 10 | 4 / 15 | B12 (12), B4 (11) |
   | 6 | 12 | 3 / 15 | B4 (13), B12 (13), B11 (11), B5 (10) |
   | 8 | 14 | 2 / 15 | B4 (14), B6 (13), B12 (13), B11 (12), B8 (12), B8A (12), B5 (11) |

   At k = 6 only four bands pass 10 of 15, so no 6-band set is "stable" band by band.
3. **Neighbouring bands split the vote.** The searches swap B5, B6 and B7 (all red edge) and B8 and B8A (both NIR) between folds. Counted as a region, red edge is in 15 of 15 best 6-band sets (E-62), while no single red-edge band is. On AVIRIS-NG this is worse: neighbouring 10 nm channels are near-duplicates, and the least-chosen SWIR region turns up in only 27–33 % of extended-window searches (hs_v4).
4. **It can conflict with "the best score wins" (A-41).** The best-scoring set on the outer folds may contain a band chosen in only a few searches.

**Options:**

1. **Consensus set, counted by region, then re-scored** *(recommended)*.
   - At each k, take the k most-chosen spectral regions, with the most-chosen band within each:
     - Sentinel-2 regions: blue, green, red, red edge, NIR, SWIR1, SWIR2.
     - AVIRIS-NG regions: the A-40 windows.
   - Require each region in at least 10 of 15 searches, the same two-thirds as 4 of 6.
   - Re-score that exact set on the outer folds, which the E-47 runner already does (`run_eco_arch.py --sizes 8x2 --bands ...`, about 15 short fits). The flown set then has a measured score of its own.
   - *Pro:* the set that would fly is the set that was scored; it is robust to near-duplicate bands.
   - *Con:* one more short cluster run per option, and region boundaries are a choice.
2. **Keep the clause per band, as a flag.** Report each band's count beside the option, choose on score, and list low counts under "cons".
   - *Pro:* no new run; nothing hidden.
   - *Con:* the chosen set may be one no search actually produced.
3. **Per band, as a gate (A-29 as written, 10 of 15).**
   - *Pro:* strictest.
   - *Con:* at k = 6 no Sentinel-2 set passes, and on AVIRIS-NG almost nothing does, so the clause would decide by default.
4. **Drop it.** Performance alone (A-41), with the paired SE as the only guard.
   - *Pro:* simplest.
   - *Con:* split-to-split luck is no longer checked at all.

**Answer (James, 2026-11-05):** option 1. Consensus set counted by region, each region in at least 10 of 15 searches, the most-chosen band within each region, then the exact set re-scored on the outer folds. Recorded in A-49.

---

### Q39 — Score DFA's standard Mantis bands as published, though two break rule 7?

**Status:** ANSWERED 2026-11-06: option 1 (raised the same day, for E-66)
**Blocks:** whether E-66 scores the vendor's standard MS block with all six bands.

DFA's pan (625/350, 450-800 nm) crosses the O2-A band, and NIR1 (780/20, 770-790 nm) reaches 2 nm into it. Rule 7 makes both errors in a band set (`validate`), and rule 7 is not relaxed without asking.

**Options:**
1. **Score the standard block as published, marked as a vendor product, alongside its rule-7-clean subset** *(recommended)*.
   - *Pro:* E-66 then says what the camera DFA ships actually offers.
   - *Con:* the vendor set needs a labelled exception, since it is an evaluation of an existing product, not a band design.
2. **Clean subset only** (480, 545, 660, 900).
   - *Pro:* no exception.
   - *Con:* it under-rates the shipped camera.
3. **Move the O2-A edge again**, as was done for B7 (783/20).
   - *Con:* 780/20 needs 770, and the O2-A lines run to about 771. The edge would then sit inside the feature.

**Answer (James, 2026-11-06):** option 1. The standard block is scored as published, as a labelled vendor-product exception (recorded in the grid as `rule7_exception`), alongside its rule-7-clean subset.

---

### Q40 — What to ask Dragonfly to confirm

**Status:** PARTLY ANSWERED 2026-11-06 (raised the same day)
**Blocks:** the Chameleon and Caiman arms of E-66 (they use placeholder bands until answered), and the hardware columns of P12's option table.

1. **Band centres and widths of the Chameleon and Caiman MS blocks** (11 bands, 400-1000 nm). Are custom blocks possible, as for Mantis?
2. **Does Chameleon SWIR use the same 12-filter catalogue as Mantis SWIR?**
3. **GSD, swath and per-band SNR** (or the radiometric model) for each MS, HS and SWIR variant at 500 km.
4. **SWIR throughput near the dichroic crossover (~1000 nm):** are L1 and L2 (1059 and 1068 nm) usable at full response?
5. **Can a custom 6-band MS block carry 490, 560, 665, 705, 740 and 865 nm?** That is the set the band searches point to (A-52).

**Answer (James, 2026-11-06, partial):**
- Chameleon and Caiman are left out of E-66, so items 1 and 2 no longer block it.
- The Mantis datasheet answers item 3 for GSD and swath: RGB 16 m; MS 16 m pan and 32 m MS; HS 32 m; swath 32 km for every mode at 500 km. It also gives 8-12 bit depth, power under 6 W imaging and under 4 W readout, and 1U. It gives no SNR and no SWIR column.
- **Still open:** per-band SNR or a radiometric model; SWIR GSD and swath (A-20 has them equal to MS); items 4 and 5.

---

### Q41 — Use SCANFI v3's annual land cover?

**Status:** OPEN (raised 2026-11-10)
**Blocks:** nothing yet. It would extend E-21 (inventory staleness) and E-33 (inventory comparison).

SCANFI v3 (released 2026-05-28) is annual from 1985 to 2025. It carries land cover and fractional cover (treed coniferous and broadleaf; burn scars, lichen, herbaceous, shrubs, rock, soil, water), but no species, closure or height (A-54).

1. **Use it for a fire-year-minus-one conifer/broadleaf/lichen layer:**
   - **E-21:** a true one-year-old inventory against the 5-year v2 steps.
   - **Fuel/non-fuel split:** its rock, soil and water fractions would replace post-fire WorldCover (A-31).
   - **C-1 lichen backgrounds:** a lichen fraction.
   - *Pro:* every fire gets a pre-fire map one year old.
   - *Con:* without species, closure and height it cannot run the CFS tree on its own; it would be a hybrid with the nearest v2 step.
2. **Record it and leave it.**
   - *Pro:* no new code; E-21's inventory half is already answered (no staleness cost).
   - *Con:* the burn-scar and lichen layers go unused.

---

### Q42 — Close E-9 (the lightning cohort)?

**Status:** OPEN (raised 2026-11-11)

E-9 predicted that restricting the fires to lightning starts keeps the band ranking (human-access signals such as roads would otherwise drive it). The cause is held: NBAC's `FIRECAUS`, already cached per patch, and NFDB. But 76 of the 83 development fire patches are natural-cause and only 7 are human-caused. The restricted cohort is 92 % of the sample.

1. **Close it as uninformative on this sample.**
   - *Pro:* no cluster time on a test that cannot fail.
   - *Pro:* the composition itself answers the worry, because human-access signals can act through at most 7 fires.
   - *Con:* the registered prediction is never formally tested.
2. **Run it as a post-hoc readout on the v2 band sweeps** (natural fires only), when they return.
   - *Pro:* cheap; no new training.
   - *Con:* a near-certain "ranking holds" that says little.
3. **Extend to a cohort with more human-caused fires** (southern fires, 2024 cohort).
   - *Pro:* a real test.
   - *Con:* new patches and a new pack.

---

### Q43 — How should E-8's thermal control enter the pack?

**Status:** OPEN (raised 2026-11-11)

E-8 asks whether the band ranking holds when the label is VIIRS thermal detection instead of NBAC perimeters (rule 3: B11 must not be reading NBR-like information shared with the perimeters). The label now works. It reads the archived VNP14A1 product (A-57) and detects 99 of 99 fire patches, against 6 before. But it is one value per patch, by design: a 375 m detection spans about 19 × 19 pixels of the 20 m grid.

1. **Patch-level control.** Score the band sets on ranking patches by thermal detection, against the same between-patch ranking under NBAC.
   - *Pro:* no new pack; uses the label as built.
   - *Con:* it tests the between-patch axis only, where weather dominates (P3); within-patch fuel signal is untouched.
2. **A 1 km FireMask raster as the pixel label**, nearest-resampled to 20 m in a new pack attribute.
   - *Pro:* within-patch, like the NBAC sweeps.
   - *Con:* a 1 km block label on 20 m pixels asserts boundaries the instrument never measured; it rewards coarse spatial smoothness, not bands.
3. **Close E-8 as answered by design.** The v2 label is NBAC on or after D, which the pre-fire composite cannot contain (A-32).
   - *Con:* the B11 circularity worry (NBR-like delineation) is not tested directly.

---

### Q44 — Which board runs the onboard model, and is the Jetson ever measured?

**Status:** OPEN (raised 2026-11-20, with the four SAFARI reports and the budget sheets)

The team's cost sheet (V1) lists a TakeMe2Space AICube (Jetson Orin NX 16 GB, US$8,600). The ecology report (§5) compares it with the Q7, Q8 and Q9 on the P12e conversions and the power model. Its time a scene is an estimate (233 GOP over 30 TOPS at 5 % use, 0.5 s); its datasheet (rev D) gives 20 W idle, 25 W nominal, 55 W peak at 12 V, and CAN, USB and Ethernet but no LVDS or SpaceWire for the Mantis. The budget rule picks the Q8 at every level: the Q7 fails the power check (it keeps the Mantis reading out about 45 min a pass), and the AICube fails the interface and the NanoEPS's 24 W rail.

1. **Settle on the Q8 (UltraRAM DPU build)** and get a Xiphos quote (no public price: US$10,000-30,000 assumed).
   - *Pro:* measured conversions; the power system is sized for it.
   - *Con:* price unknown.
2. **Measure the model on the team's Jetson** (Fire_Risk_Model `deploy/` benchmark) and ask TakeMe2Space for the AICube's imager inputs and draw profile.
   - *Pro:* replaces the estimate in the ecology report's Table 5.
   - *Con:* does not change the interface or power findings.
3. **Revisit the Q7 with the pass buffered** to its storage before processing.
   - *Pro:* the cheapest board at 2 W.
   - *Con:* the power model still finds it short with the Lean budget's arrays.
