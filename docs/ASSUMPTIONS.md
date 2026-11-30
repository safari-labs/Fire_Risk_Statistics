# Assumptions

Every value the study uses that James has not confirmed. Each entry says what
was assumed, why, what it affects, and which open question replaces it.

Placeholder configs carry `placeholder: true` and a `source:` string, so
`safari-bands validate` lists them on every run. Nothing here should survive
into a final requirements table without being replaced or explicitly accepted.

Status key: **OPEN** = still a stand-in. **RESOLVED** = replaced by a confirmed
value (keep the row, note what it became).

---

## A-1 — Atmospheric window edges are nominal, not computed

**Status:** OPEN
**File:** `config/atmospheric_windows.yaml`

The forbidden regions (O2-A 755–775, O2 1262–1288, water vapour 1330–1490 and
1780–1980, CO2/H2O above 2400 nm) come from the brief's rule 7 plus standard
atmospheric-window knowledge. They are not derived from a computed
transmittance spectrum.

The two-threshold scheme is also a judgement call: overlap within 1.0× FWHM is
an error, overlap out to 2.0× FWHM is a warning. This was calibrated so that
Sentinel-2's own 1610 nm band (90 nm FWHM) passes — a single aggressive
threshold rejected a band that demonstrably works in orbit.

**Affects:** which candidate band centres Phase 4 is allowed to consider.
**Replace with:** 6S or libRadtran transmittance in Phase 2; set the edges at a
stated transmittance threshold rather than by hand.

---

## A-2 — Detector parameters are representative, not datasheet

**Status:** OPEN — blocks meaningful Phase 2 output
**Files:** `config/detector/silicon_cmos.yaml`, `ingaas_std.yaml`, `ingaas_ext.yaml`

QE curves, dark current, read noise, full well, pixel pitch and operating
temperature are plausible values for COTS parts of each technology. No part has
been selected and no datasheet has been consulted.

The one structural claim that is *not* a placeholder is the standard-InGaAs
1.7 µm cutoff. That is a property of the material, it is what makes a ~2190 nm
band impossible on standard InGaAs, and it is enforced by
`check_detector_coverage`. The study's main cost/SWaP trade rests on it.

The extended-InGaAs dark current is set about two orders of magnitude above
standard InGaAs at the same temperature, which is the right order but not a
measured figure.

**Affects:** every SNR number, and therefore every noisy retrieval result
(rule 6 requires noise in every evaluation).
**Replace with:** answers to **Q4**.

---

## A-3 — Optics are a self-consistent guess

**Status:** OPEN
**File:** `config/optics/default.yaml`

70 mm aperture, 280 mm focal length, f/4, 0.75 transmission. Chosen only so
Phase 2 radiometry has something to run on. Filter architecture is unset, which
matters because it drives band-to-band registration — a flagged engineering
risk for the VNIR/SWIR split.

**Affects:** signal levels, hence SNR, hence Phase 5's SNR requirement line.
**Replace with:** answers to **Q3** and **Q5**.

---

## A-4 — Orbit is a conventional sun-synchronous default

**Status:** OPEN
**File:** `config/orbit/default.yaml`

550 km, sun-synchronous, 10:30 local overpass, 30 m GSD, 60 km swath, 4 ms
integration. A mid-morning descending orbit is the conventional choice for land
imaging; 30 m GSD matches SCANFI and the CFFDRS fuel type layer, which makes
comparison convenient.

Overpass time is not a free parameter scientifically: it sets the solar zenith
angle, and the spring overpasses at 45–60° N that Phase 1 must sample are
exactly the high-SZA, high-risk case.

**Affects:** illumination geometry in Phase 1 scenarios, signal level in Phase 2.
**Replace with:** answers to **Q2**.

---

## A-5 — VNIR band set is provisional

**Status:** OPEN by design — Phase 4 resolves this
**Files:** `config/bands/config_a.yaml`, `config_b.yaml`, `config_c.yaml`

All three configurations carry the same six VNIR bands at Sentinel-2 centres
(490, 560, 665, 705, 740, 865 nm). This is a starting point, not a result: the
brief has Phase 4 optimise the VNIR set, and the whole point of the study is to
replace the working priority list with a nested ranking.

FWHM values are round numbers, not derived from a filter design. One consequence
is already visible: the 740 nm band at 20 nm FWHM has skirts reaching the O2-A
band, which `safari-bands validate` reports as a warning. Sentinel-2's B6 avoids
this with 15 nm FWHM. Worth revisiting in Phase 4/5.

**Replace with:** the Phase 4 nested ranking.

---

## A-6 — Index catalogue is for baselines only

**Status:** by design, not a placeholder
**File:** `config/indices.yaml`

The catalogue exists to support the heritage index baseline (Phase 4.3) and to
make results interpretable. Methodological rule 3 forbids using index thresholds
as retrieval labels and rule 4 requires band sets to be judged by training the
provisional retrieval model on them.

Recorded here so the distinction is not lost later: a band set that can form
more indices has **not** been shown to be better at anything.

---

## A-7 — Environment: numpy is capped below 2.6

**Status:** OPEN, technical
**File:** `pyproject.toml`

`prosail` 2.0.5 (Phase 1) depends on numba, and numba 0.67 requires
`numpy>=1.22,<2.6`. The `sim` extra pins accordingly.

Two things this confirms, checked before committing to the stack: `prosail`
ships a pure-Python universal wheel, so Phase 1 needs no Fortran toolchain on
Windows; and it implements PROSPECT-5 and PROSPECT-D with 4SAIL, but **not**
PROSPECT-PRO. The brief asks that PROSPECT-PRO availability be checked — the
answer is that it is not in the Python package, so PROSPECT-PRO would mean
porting from Féret's R `prospect` package or calling R.

The system Python (Windows Store 3.12.10) has an incompatible numpy/scipy pair
installed globally; the project uses `.venv` and does not touch it.

---

## A-8 — Phase 2 atmospheric tooling is unverified on Windows

**Status:** OPEN, technical — check before planning Phase 2
**File:** none yet

Py6S needs the 6S Fortran executable built separately, and libRadtran is
effectively Linux-only. Neither has been tested here. This may force WSL, a
container, or precomputed look-up tables for Phase 2.

---

## A-9 — Empirical arm runs on a 20 m grid, with mixed native resolutions

**Status:** OPEN — resolvable by a sensitivity check
**Files:** `Fire_Risk_Model/src/data/bands.py`, `config/bands/sentinel2_11band_candidates.yaml`

Sentinel-2's bands are native at 10 m (B2/B3/B4/B8), 20 m (B5/B6/B7/B8A/B11)
and 60 m (B1/B9). They must share one grid, and the choice is a confound for
band ranking.

20 m was chosen so the bands the study most cares about — the red edge and
**B11 SWIR1** — are never interpolated. Ranking a band on upsampled data would
judge it on an artificially smooth version of itself. The 10 m bands are
**averaged** down (what a coarser detector would integrate); the two 60 m
atmospheric bands are **bilinear** up.

Earth Engine's default differs by direction and only one direction needed an
explicit call: downsampling reads the image pyramid, which averages, while
upsampling defaults to nearest. The per-band plan is recorded in the HDF5
attrs so the confound stays checkable.

**Residual risk:** B1 and B9 remain mostly interpolation at 20 m. They are
excluded from the default surface input for that reason.
**Replace with:** a 10 m variant and a rank-stability check across the two.

---

## A-10 — NBAC perimeters carry unburned inclusions

**Status:** OPEN — bounded, not eliminated
**File:** `Fire_Risk_Model/src/data/labels.py`

The primary per-pixel label rasterises NBAC fire perimeters, which are
**filled**. Real perimeters contain unburned islands — wet depressions, rock,
open water — conventionally 5–20% of the interior. NBAC is therefore a noisy
per-pixel label and an accurate patch-level one.

This is accepted deliberately. A noisy label that is independent of the inputs
supports a band ranking; a clean label that is a *function* of the inputs (the
old dNBR threshold on B8/B11) does not. `inclusion_rate()` is recorded per
patch so the noise can later be bounded empirically.

**Replace with:** nothing available. CanLaBS severity would quantify it but is
itself NBR-derived, which reintroduces the SWIR circularity.

---

## A-11 — Fuel-type cut points are judgement, pending calibration

**Status:** OPEN — calibration script written, not yet run
**File:** `Fire_Risk_Model/src/data/fuel_type.py`

Deriving an FBP fuel type from SCANFI needs thresholds the FBP System does not
specify as hard classes: percent conifer at 0.20/0.80, crown closure 0.40 for
C-1 against C-2, canopy height 10 m for C-3 against C-4.

Two things reduce the exposure. First, the **model input is continuous**
(`fuel_vector`, percent conifer first), so no cut point enters the retrieval —
they are needed only to compare against the published layer's discrete classes,
which is a reporting step. Second, the published CFFDRS 2024 layer encodes
percent conifer in its own codes (625 = 25%, 650 = 50%, 675 = 75%, 415 = 15%),
so the comparison is a regression and `calibrate_cut_points()` can replace the
guesses with whatever best reproduces the layer.

**Replace with:** the output of `scripts/python/fuel_type_agreement.py` over
the real patch set. Needs Earth Engine credentials and SCANFI sidecars.

---

## A-12 — Leaf-on window is a fixed date rule

**Status:** OPEN
**File:** `Fire_Risk_Model/src/data/fuel_type.py`

D-1/D-2, M-1/M-2 and O-1a/O-1b differ *only* by broadleaf phenology, so the
derivation needs a leaf-on flag. It defaults to day of year 140–275, bracketing
the boreal green season.

Deliberately a crude explicit rule rather than something inferred from the
imagery: inferring the season from reflectance would make the fuel-type label
depend on the same data the label is meant to be compared against.

Note the published layer declines to choose at all — its codes are "D-1/D-2"
and "M-1/M-2" — because a static annual map cannot know an acquisition date.
Its one grass class is labelled "O-1a Matted Grass", asserting a season it
cannot vary; that is handled as a named interpretation in
`fuel_agreement.LAYER_SEASON_AMBIGUOUS` rather than edited into the
transcribed code table.

**Replace with:** a per-patch green-up date, if one can be sourced
independently of the imagery.

---

## A-13 — Foliar moisture is a per-patch scalar, never a raster

**Status:** by design, not a placeholder
**Files:** `Fire_Risk_Model/src/data/cffdrs_features.py`, `terrain.py`

FBP computes FMC from elevation, latitude/longitude and date. Elevation is the
only one of those that varies within a patch, so a per-**pixel** FMC raster
would vary *solely* with elevation — it would be an elevation channel under
another name, reintroducing precisely the geography shortcut `terrain.py`
excludes it to avoid ("1200 m means Cordillera").

FMC is therefore a scalar computed from patch-mean elevation. That is also what
FBP itself assumes (a stand-level value) and matches how the weather features
enter.

---

## A-14 — FWI spin-up ends at the composite end date

**Status:** OPEN, and load-bearing
**Files:** `Fire_Risk_Model/src/data/fwi.py`, `scripts/python/build_cffdrs_dataset.py`

The FWI codes are recursive and DC carries ~53 days of memory, so a value for
an acquisition needs a long preceding window. The assembly script uses **30
June** as the composite end, matching the April–June pre-fire S2 window.

This is the sharpest leakage surface in the whole covariate set. If the window
overruns the acquisition by even a few days into the fire period, the fire's
own weather propagates forward through the recursion into its own predictor,
and the model would score spectacularly while meaning nothing.
`compute_fwi_series` therefore **refuses** rather than warns.

**Replace with:** the true per-patch composite end, if the download records it.
The composite window is not currently stored per patch.

---

## A-15 — O2-A forbidden region narrowed to clear Sentinel-2 B7

**Status:** OPEN, same provenance as A-1
**File:** `config/atmospheric_windows.yaml`

The O2-A region was 755–775 nm. Adding Sentinel-2's B7 (783 nm, 20 nm FWHM)
as a candidate rejected it by 2 nm: its FWHM extent is 773–793.

B7 is an operational band returning usable surface reflectance, so the edge was
wrong rather than the band. Narrowed to 755–**772**. The physical justification
is that the O2-A rotational lines end near 771 nm and transmittance recovers
quickly above that; the empirical one is that B7 works in orbit.

This is the second time a hand-set region edge rejected a demonstrably working
band — the first set the two-threshold scheme after it rejected S2's 1610 nm.
Both point the same way: **replace these edges with a computed transmittance
threshold in Phase 2** rather than continuing to adjust them one band at a time.

---

## A-16 — SCANFI is pinned to the 2020 time step

**Status:** RESOLVED 2026-10-23 — all nine steps wired in, opt-in; 2020 stays
the default for the legacy sidecars. Measured vintage leakage is in A-25.
**File:** `Fire_Risk_Model/src/data/scanfi.py` (`_select_time_step`)

`_select_time_step` returns **2020 for every patch year**: 2018, 2021, 2023
and 2024 all resolve to the same product. SCANFI v2 publishes 5-year steps
from 1985 to 2025, so later steps exist and are simply not wired in.

Two consequences, and the second is the serious one.

A patch imaged in 2023 is described by 2020 ecology, so stand attributes are
up to several years stale — tolerable for slow-changing structure, not for
anything disturbance-sensitive.

More importantly it makes the vintage mismatch against the published CFFDRS
fuel layer **fixed and uncorrectable**. The layer is 2024, SCANFI is 2020, and
any ground that burned between them has the two sources describing different
stands. Measured on fire and confuser patches that is a percent-conifer MAE of
0.79–0.88, against 0.22–0.30 on unburned ground. See
`docs/results/fuel_type_agreement.md`.

It also blocks the decisive test of that explanation: re-running SCANFI at the
layer's own vintage is impossible while the selector is pinned, so the
explanation stays inferred rather than isolated.

**Replace with:** the nearest available SCANFI step per patch year, if the
later products are published in the same layout the remote reader expects.

---

## A-17 — Patch rasters are EPSG:3978 at a true square 20 m

**Status:** RESOLVED — was a defect, now a fixed convention
**File:** `Fire_Risk_Model/src/data/download.py` (`PATCH_CRS`)

Earth Engine's `getDownloadURL` with no `crs` returns EPSG:4326 and applies
`scale: 20` as 20/111320 **degrees on both axes**. That is 20 m north-south
but 20·cos(lat) m east-west — 11.4 m at 55° N, 7.8 m at 67° N. The first
11-band download therefore wrote 877×501 patches rather than 501×501.

Three consequences, each one defeating a decision the 20 m grid was chosen to
implement:

1. **B11, B5, B6, B7 and B8A were upsampled 1.75×–2.6× in longitude.** Those
   are exactly the bands the 20 m packing grid exists to deliver without
   interpolation. On one axis they were interpolated anyway.
2. **The stretch varies with latitude.** A 3×3 kernel spanned 34 × 60 m at a
   55° N site and 23 × 60 m at 67° N, so spatial scale became a function of
   where the patch is — the same class of geographic confound the terrain
   work had to control for with a within-region test.
3. **About a third of sites were silently lost.** The inflated requests
   exceeded the 50 MB `getDownloadURL` cap, so 82 of 120 fire sites landed
   and the shortfall was indistinguishable from missing cloud-free imagery.
   The client-side size estimate computed the pixel count for a square-metre
   grid while GEE delivered a square-degree one, so it was low by exactly the
   factor that made the request fail.

Patches are now requested in **EPSG:3978** (Canada Atlas Lambert), giving
true 20.00 × 20.00 m pixels. Verified on the 67.117° N site that previously
failed: 676 × 675 × 11 bands, square pixels, no nodata. EPSG:3978 is also the
CRS NBAC, the published CFFDRS fuel layer, SCANFI and CanLaBS already use, so
sidecar reprojection onto the patch grid is close to identity instead of
another resample.

**Side effect, accepted:** the lat/lon bounding box reprojects to a slightly
larger rectangle in Lambert, growing with latitude — 10.0 km at mid-latitude,
13.5 km at 67° N. Ground sampling is uniform 20 m everywhere, which was the
objective; the extra area is real imagery, and it means northern sites yield
somewhat more 256-px tiles. Not corrected, because cropping back to exactly
10 km would discard valid data to buy a uniformity nothing downstream needs.

The superseded patches are kept at
`data/stage2_fire/patches_11band.anisotropic_4326/` as evidence only.

---

## A-18 — The payload is one Mantis head with four modes

**Status:** CONFIRMED by James (datasheet extract)
**Supersedes:** the framing in configurations A/B/C (brief §5), and an
earlier version of this entry that read the options as two separate sensors

One imager, **<1U, TRL-9**, four modes:

| Mode | Type | Bands | Range |
|---|---|---|---|
| Snapshot | RGB or monochrome | — | — |
| Push broom | **Multispectral** | **6** MS | **400–1000 nm** |
| Push broom | **Hyperspectral** | **96** HS | **470–900 nm** |
| Push broom | **SWIR** | **4** SWIR | **1000–1750 nm** |

The three pushbroom modes are the decision. An earlier reading of this had
them as two separate sensors and costed the SWIR half against Dragonfly's
Chameleon SWIR (2.5U, 1.6 kg, 11.2 km swath) — a different product. Those
figures are withdrawn, not adjusted: Mantis SWIR is a mode of the same <1U
head.

### What this changes

**The band counts are fixed.** The nested ranking still reports every k, but
only two rungs are decisions: the best **6** of 400–1000 nm and the best **4**
of 1000–1750. Marginal gain at k=7 is unreachable, not a trade.

**HS is not a strict upgrade on MS.** It is narrower: 470–900 against
400–1000. It buys ~4.5 nm sampling by surrendering both ends, and in
Sentinel-2 terms that costs exactly **B1 (443, coastal/aerosol)** and **B9
(945, water vapour)** — ten candidate bands for MS, eight for HS.

**Five of the 96 HS bands are not surface bands.** At 4.5 nm spacing, bands
near 754, 759, 763, 768 and 772 nm fall inside the O₂-A absorption; a
contiguous dispersive sensor cannot avoid placing detector columns there.
They are marked `purpose: atmospheric`. The effective surface count is **91**.

**Configuration C is retired.** It pairs 1610 with 2190 nm on extended
InGaAs, and 2190 is outside every mode's range. Any recommendation to bring
B12 into the study is moot — including one made earlier in this project.
**H1** as written ("SWIR1 + SWIR2 resolves Cm changes") has no real option
behind it; its fallback clause, SWIR1 + 1240 nm, becomes the live question,
and four SWIR bands is exactly the budget for it. **H2** survives only as a
possible reason to reject the SWIR mode for curing, never to specify SWIR2.

### What our data can and cannot decide

| Mode | S2 bands in range | Decidable from data in hand? |
|---|---|---|
| MS, 400–1000 | **10** | **Yes** — best 6 of 10 is exactly the nested ranking |
| HS, 470–900 | 8 | **Partly** — the MS-vs-HS *reach* question is answerable; 96-band resolution is not |
| SWIR, 1000–1750 | **1** (B11) | **No** — four cannot be chosen from a pool of one |

The MS-vs-HS comparison has a sharp, cheap test that needs no new data: run
the VNIR selection over all ten S2 bands and see whether B1 or B9 earns a
place in the best six. If either does, HS forfeits something measurable. If
neither does, HS surrenders nothing and its extra bands are pure gain.

What HS cannot be judged on from Sentinel-2 is what 96 bands at 4.5 nm buy
over 6 — ten samples cannot be interpolated into ninety-six, and rule 2
forbids trying. That needs AVIRIS-NG, EnMAP or PRISMA, which also answer the
SWIR mode. One hyperspectral dataset settles both.

### Costs that are not band count

- **Downlink.** 96 bands is ~16× the per-pixel volume of 6, against a budget
  already under validation.
- **Onboard inference.** The first convolution's width scales with input
  channels, and stream BRAM is ⌈width_bits/18⌉ × ⌈depth/1024⌉ per stream, so
  96 channels widens every inter-layer FIFO. This is the input-channel axis
  the hardware sweep already measures.
- **Registration.** MS and SWIR are different focal planes whether or not
  they share a housing. NDMI, NDII and NMDI all contrast NIR against SWIR, so
  cross-chain misregistration lands on exactly the products the SWIR mode is
  carried for. Any combined arm must be scored **with** a misregistration
  term.

### Open

Whether MS and SWIR can run **simultaneously**, or are alternative
configurations selected per acquisition. If alternatives, "both" means two
Mantis units and the cost doubles; if simultaneous, "both" is nearly free.
This decides the shape of the whole trade and nothing else in it can be
settled first.

## A-19 — The 1750 nm top of the SWIR sensor sits past the standard InGaAs cutoff

**Status:** OPEN — a hardware question for James, surfaced by config validation
**Files:** `config/detector/ingaas_std.yaml`, `config/bands/swir4_worldview3.yaml`

The SWIR pushbroom is specified **1000–1750 nm on standard InGaAs** (A-18).
Standard InGaAs cuts off near 1.7 µm. The top ~50 nm of the stated range is
therefore past the detector's edge, and our modelled QE curve shows the
approach is not gentle:

| nm | 1500 | 1600 | 1650 | 1700 |
|---|---|---|---|---|
| QE | 0.80 | 0.78 | **0.70** | **0.40** |

Response is already halved at 1700 and falls off a cliff beyond it. A band
centred at 1730 would sit where QE is a small fraction of the plateau — and
the InGaAs cutoff wavelength shifts with temperature, so whatever response
remains is also the least thermally stable part of the range.

This surfaced when the WorldView-3 SWIR set was added as a benchmark.
WV-3's four bands below 1750 nm — 1209, 1572, 1661, 1730 — are exactly four
bands in exactly this window, which is why they are a natural benchmark. But
WV-3 carries eight SWIR bands reaching 2365 nm, so its detector is **HgCdTe,
not InGaAs**. Its placements were chosen against a far longer cutoff, and
they do not transplant: the validator rejected `swir_1730` on `ingaas_std`
outright, and warns that `swir_1661`'s SRF skirt (1621–1701 nm at 2× FWHM)
will be clipped by falling QE.

`swir4_worldview3.yaml` therefore declares `swir_1730` on `ingaas_ext`. That
is not a recommendation to fly extended InGaAs — it is the config refusing to
state something physically false, and it makes the benchmark's cost visible:
**this particular four-band set is not achievable on standard InGaAs alone.**

### What to resolve

1. Is the 1750 nm figure a nominal envelope, or is a band genuinely intended
   above 1700? If the usable top is really ~1700, the two sub-windows for
   four bands are roughly 1000–1300 and 1500–1700, which is tighter than
   A-18 assumed and changes where the four bands can sit.
2. If a band above 1700 is wanted, the detector is not standard InGaAs. A
   1.9 µm extended variant is cheaper than the 2.2 µm part configuration C
   would have needed, but it is still extended — deeper cooling, higher dark
   current, and the SWaP consequences the brief flags as the main cost driver.
3. The QE curve itself is a **placeholder** (Q4, A-2), so the exact cutoff
   shape is representative rather than a datasheet figure. The conclusion is
   robust to that — 1.7 µm is the defining property of the technology, not of
   a particular part — but the margin at 1650–1700 is not.

**Until resolved:** treat 1700 nm as the usable top for band-placement work,
and carry the WV-3 set as a benchmark that is partly out of reach rather than
as a candidate specification.

---

## A-20 — MS and SWIR run simultaneously, split by a dichroic on one aperture

**Status:** CONFIRMED by James
**Supersedes:** the misregistration argument in A-18 and in
`sensor_mantis_ms_plus_swir.yaml`, which assumed two independent instruments

The optical design is a shared fore-optic with a dichroic beamsplitter: SWIR
is **reflected** at 90° onto the InGaAs focal plane, VNIR is **transmitted**
to the silicon one. Both run at once. GSD and swath are the same for both.

### This defuses the registration risk, and I had it overweighted

A-18 argued that "both" must be scored with a misregistration term because
NDMI, NDII and NMDI all contrast NIR against SWIR, so cross-chain error would
land on exactly the products the SWIR mode is carried for. That reasoning was
right for two separate telescopes. It is largely wrong here.

A shared aperture with a dichroic means both chains see **the same scene,
through the same optics, at the same instant, from the same geometry**.
Registration is then an alignment-and-thermal-stability problem between two
focal planes on one bench — bounded, characterisable, and correctable by
calibration — rather than a parallax-and-timing problem between instruments.
Cross-chain indices are well-posed by construction.

The residual term is real but much smaller: focal-plane mounting tolerance,
dichroic wedge, and differential thermal drift across the bench. It should
still be measured in Phase 5, but as a tolerance to specify rather than a
penalty that could disqualify the combined option.

With equal GSD and swath confirmed, the combined arm also carries **no
coverage penalty**. The earlier 11.2 km versus 32 km argument came from the
Chameleon mis-identification and is withdrawn entirely.

### What the dichroic introduces instead

**The crossover is a design parameter, and a band sits in it.** A dichroic
edge is not a step; it has a transition region, typically some tens of nm.
With the split near 1000 nm:

- **B9 (945 nm, ~20 nm wide, so 935–955)** sits within ~50 nm of the
  crossover. Its transmission depends on where the edge is placed and how
  steep it is. If the VNIR selection finds B9 valuable, the dichroic
  specification becomes coupled to that result — and B9 is already one of the
  two bands that distinguishes MS from HS (A-18).
- The SWIR chain's short end at 1000 nm sits on the other side of the same
  transition, so the shortest usable SWIR band is bounded by it. Our
  provisional 1240 nm slot is comfortably clear; a band nearer 1000 would
  not be.

**A hypothesis worth confirming:** the HS mode stops at 900 nm rather than
1000. That could be silicon QE falling away, or it could be staying clear of
the dichroic crossover. If the latter, the MS mode's own 1000 nm top is
optimistic in the same way, and both edges move together if the dichroic is
re-specified.

**Throughput.** A dichroic costs a few percent in reflection and rather more
in transmission. Both chains therefore see slightly less light than a
dedicated single-chain instrument would. Small, but it belongs in the SNR
budget rather than being assumed away.

### Open

Where the dichroic edge sits, and how steep it is. It bounds the MS mode's
red end, the SWIR mode's blue end, and B9's usability at once.

## A-21 — The usable AVIRIS-NG pre-fire pool is 42 lines, not 228

**What we assume:** Phase 6's hyperspectral evidence rests on 42 AVIRIS-NG
flight lines, 12 flown in 2018 and 30 in 2022, and not on the 228 figure
quoted in earlier versions of the data inventory and experiment plan.

**Why, measured against the archive on 2026-10-16:** the per-year boundary
shapefiles describe where the aircraft flew, not what ORNL DAAC published.
Of the 574 Canadian footprints, 163 have a reflectance (`rfl`) product in
ABoVE_Airborne_AVIRIS_NG_V3, and the shortfall is structural, not scattered:

| Year | Canadian footprints | With a reflectance product |
|---|---|---|
| 2017 | 244 | **0** |
| 2018 | 21 | 19 |
| 2019 | 165 | **1** |
| 2022 | 144 | 143 |

(The 2019 release holds 272 products, almost all of them Alaska. The 2021
release is Iceland.)

The pre-fire condition and the published years then pull against each other.
228 of the 574 footprints precede a burn in NBAC 2019-2023, but only 42 of
those are published, because a 2022 line can only precede a 2023 burn. The
burn years behind the 42 are {2019: 3, 2020: 2, 2021: 2, 2022: 8, 2023: 35}.

**Why this is still enough for its job:** the question is where four SWIR
band centres go, and the unit that matters is labelled spectra, not flight
lines. 42 scenes at ~5 m is tens of millions of pixels, each a contiguous
380-2510 nm spectrum, every one labellable by SCANFI and NBAC. Band
placement is limited by spectral and ecological diversity, which 42 lines
spanning 57-68 N across two seasons supplies, not by line count.

**What it does cost, and this is the real constraint:** lead time. 35 of the
42 precede a 2023 burn only, so most of the pool supports "this stand burned
the following year" and not a multi-year curve. And the geography is
unchanged and still narrow — nothing east of -93.2 degrees, so no Quebec
black spruce and no budworm fir (see Q25).

**How it was found:** `--check-auth` returned HTTP 404 where a 401 was
expected. A wrong URL announces itself as a 404 while you are braced for a
wrong password, which is why the cheap check exists: the first selection
drew all three of its lines from 2017 and would have failed on every one,
after the four-minute NBAC pass, with nothing on disk to show for it.

**Revisit if:** a V4 release publishes the 2017 and 2019 Canadian
reflectance, which would take the pool from 42 to something near 228.

## A-22 — The SWIR candidate grid is 1003-1359 and 1414-1749 nm, measured

**What we assume:** band placement for the Mantis SWIR mode searches two
sub-windows, 1003-1359 nm (72 channels) and 1414-1749 nm (68 channels), for
140 candidates in total.

**Why, read from the data rather than assumed:** the first AVIRIS-NG line
downloaded (`ang20180721t192935_rfl_v2r2`) carries the instrument team's own
bad-band list, which is a statement of which channels return no surface
signal. It flags three runs:

| Bands | Wavelengths | Cause |
|---|---|---|
| 197-206 | 1363.6-1408.6 nm | water vapour |
| 285-318 | 1804.3-1969.6 nm | water vapour |
| 424 | 2500.5 nm | detector edge |

Everything else from 376.9 to 2495 nm is marked usable. Inside the SWIR
mode's 1000-1750 nm range that leaves the two windows above.

**What this corrects:** the experiment card previously searched 1000-1300 and
1500-1750, a grid chosen from the general knowledge that water vapour sits
"around 1400" and "around 1900". The measured gap is 1364-1408 — narrower on
both sides — so 1300-1359 and 1414-1500 are usable and were being excluded
for no reason. That is roughly 25 extra candidate channels, and one of them
is 1572 nm, which is a WorldView-3 centre and part of the positive control.

**The 1270 nm O2 band is still excluded, separately.** The bad-band list does
not flag it, and that is consistent rather than contradictory: AVIRIS-NG flies
at ~20 km through a fraction of the atmospheric column an orbital instrument
looks through, so an absorption feature that is tolerable from an aircraft can
be disqualifying from orbit. Rule 7's margin around 1270 therefore stands on
its own reasoning and is imposed on top of the bad-band list, not derived from
it.

**Other instrument facts from the same header,** which the SRF convolution
needs: 425 bands, 376.9-2500.5 nm, 5.01 nm mean spacing, FWHM 5.57-6.03 nm,
float32 BIL, `data ignore value = -9999`, 5.1 m pixels on UTM/WGS-84.

**Revisit if:** a line from the 2022 campaign carries a different bad-band
list. The grid above is read from a 2018 line, and the per-year calibration
files named in the header differ between campaigns.

## A-23 — T1 external validation rests on 2,884 Globe-LFMC records, none Canadian

**What we assume:** the only real LFMC labels available to this study are
2,884 Globe-LFMC 2.0 records in Canadian-relevant tree species that fall
inside the Sentinel-2 two-satellite era, across 83 sites, all in the United
States.

**Measured from the file on 2026-10-16**, not quoted. Globe-LFMC 2.0 is one
72.5 MB xlsx, **CC0**, no login, from the figshare collection
`10.6084/m9.figshare.c.6980418` (file DOI `10.6084/m9.figshare.25413790`,
sha256 `cec5e596…`). 293,796 records, 15 countries. The brief's statement that
there are **no Canadian sites is correct** — verified directly.

Of those, 104,229 (35.5%) are from 2017 or later, which is when Sentinel-2 had
both satellites flying. Intersecting that with species that map to FBP fuel
types:

| Species | FBP type | All | ≥2017 | Sites | LFMC range |
|---|---|---|---|---|---|
| *Pinus banksiana* | C-3/C-4 jack pine | 3,993 | **1,296** | 29 | 21–220% |
| *Pinus resinosa* | red pine | 3,467 | **1,202** | 27 | 77–184% |
| *Populus tremuloides* | D-1/D-2 aspen | 273 | 177 | 6 | 74–273% |
| *Abies balsamea* | M-3/M-4 balsam fir | 126 | 82 | 5 | 74–175% |
| *Picea glauca* | white spruce | 208 | 76 | 8 | 66–163% |
| *Picea mariana* | **C-2 black spruce** | 182 | **51** | 8 | 73–120% |
| *Larix laricina* | tamarack | 0 | 0 | — | — |
| *Betula papyrifera* | white birch | 0 | 0 | — | — |
| | **total** | 8,249 | **2,884** | 83 | |

**The good news is sharper than "no Canadian sites" suggests.** Jack and red
pine supply 2,498 of the 2,884, and the dominant coordinates (46.10 N,
−86.40) are in Michigan's Upper Peninsula — the same species and region as
Jolly, Hadlow & Huguet (2014), which is the paper the spring-dip argument and
hypothesis H1 both rest on. So the one mechanism this study most needs to
test has real measurements behind it, from the study that proposed it.

**The bad news is C-2.** Black spruce is the single most important Canadian
fuel type and has **51 records at 8 sites**. Any claim about C-2 LFMC
retrieval rests on that, and 51 records across 8 sites will not support a
per-fuel-type accuracy figure.

**GLOBE-LFMC CONTAINS NO SPECTRA.** It carries LFMC, coordinates, date,
species, elevation, slope, IGBP land cover and a weather block (precipitation
at 24 h / 3 d / 1 wk / 4 wk / 12 wk, relative humidity at four times of day,
temperature, vapour pressure, wind). Using it as a label set therefore means
pairing each record with a Sentinel-2 acquisition ourselves, which is new
download work and introduces its own matching tolerance (how many days
between the sample and the overpass).

**This cannot validate the SWIR design.** Sentinel-2 has one band between
1000 and 1750 nm, so a Globe-LFMC pairing tests the VNIR set plus B11 and
says nothing about where four SWIR bands go. That stays with AVIRIS-NG
(A-21, A-22).

**One quality flag to resolve before use:** the jack pine minimum is 21%,
which is not a live-foliage value. The file carries both an
`Extra information/Quality Flag` and an `Isolated data point` column; these
have not been applied to the counts above, so the usable total may be lower.

**Revisit if:** Canadian field sampling becomes available, which would
replace the analogue argument with the real thing, or if Globe-LFMC 3.0 adds
Canadian sites.

---

## A-24 — Fire dates come from NBAC; negatives get matched pseudo-dates

**What we assume:** each fire patch's fire starts on the EARLIEST of the hotspot
start (`HS_SDATE`), the agency start (`AG_SDATE`) and the start of any NBAC
polygon overlapping it (amended 2026-10-24, James; was `HS_SDATE` first; see
A-32); a confuser takes the start day-of-year of the fire it
precedes, in its own year; other negatives draw a day-of-year from the
start-date distribution of their latitude band, seeded by the stem.

**Measured 2026-10-23** (`Fire_Risk_Model/scripts/python/nbac_fire_dates.py`,
reading the .dbf directly because fiona cannot iterate NBAC's null dates):
all 99 fire patches match a polygon, all with `HS_SDATE`; 95 of 108 confusers
match. The other 13 have no NBAC polygon at their location even with NBAC
2024 and 2025 unpacked (Q27): they get pseudo-dates like the other negatives,
until the NFDB fetch (Stage C) can date their source fires. The 99 patches are 82 fires; 91 are
cause "Natural". **66 of 99 fires started on or before 30 June** -- inside the
April-June composite and before the 30-June weather date every patch used.
That is the size of the early-fire leakage the fire-date design removes.

**Risk:** the pseudo-date rule is itself a possible shortcut (dates differ by
class). Control: E-43, a classifier on day-of-year and latitude alone, must
score about 0.5.

---

## A-25 — Fuel inventories: which vintage is pre-fire, measured

**What we assume:** a fuel input is usable as "CFFDRS as is" on a fire patch
only if it predates that fire, and this is checked on the burned pixels, not
inferred from the nominal year.

**Measured 2026-10-23** on NBAC-burned pixels of the 99 fire patches:

| Source | Resolution | Burned pixels read as non-fuel | Pre-fire? |
|---|---|---|---|
| CWFIS FBP layer 2024 | 30 m | **73.9 %** | **no** -- burn scars are written in |
| CWFIS 2019 (decision-tree build, v20191114) | 250 m | 1.0-4.5 % by fire year | yes, all years |
| CWFIS national grid 2014b | 250 m | 1.2-6.0 % | yes, all years |
| SCANFI v2 2015 | 30 m | no age reset or closure drop | yes, all years |
| SCANFI v2 2020 | 30 m | shows the 2019 and 2020 fires | yes for 2021-2023 only |
| SCANFI v2 2025 | 30 m | shows every fire | no -- the post-fire control |

So the operational pre-fire fuel is the 2019 CWFIS layer (or 2014b), and the
SCANFI pre-fire step is `mode="pre_fire"` (2015 for 2019-2020 fires, 2020
otherwise). The 2014b and 2019 code tables collide with the 2024 one (101 is
C-1 in 2014b and non-fuel in 2024), so each vintage keeps its own codes and
sidecar (`fbp_fuel_layer.FUEL_VINTAGES`).

**Also found:** SCANFI channels 13-17 (water, rock, shrubs, herbs, bryoids)
come from ESA WorldCover **2021** for every step -- post-fire for 2019-2020
fires and their confusers whatever SCANFI step is chosen. The 2019 archive
ships the CFS decision tree (`FuelLayer_categorize_fbp_fuel_types_from_
decision_tree.R`, Swystun 2018) whose closure and height cut points (black
spruce C-1 < 30 % closure, C-2 30-70 %, C-4 >= 70 % and < 7 m; pine C-3 vs C-4
at 7 m) are the official counterpart to A-11's judgement thresholds; the
SCANFI fuel reference should be built with it.

---

## A-26 — CFFDRS "as is" means FWI1987 codes with FBP1992, at 13:00 LDT

**What we assume:** the operational reference pairs the Van Wagner (1987) FWI
codes in `fwi.py` with FBP1992 (ST-X-3, with the Wotton et al. 2009 updates).
NRCan: **FWI2025 must not be used with FBP1992** (recorded here at last; Q18
said it was). The weather observation is the FWI1987 standard **13:00 local
daylight time** (GLC-X-42 p.6), with the 46 deg N day-length table, as the
`cffdrs` R package does. A latitude-corrected day length is a separate,
non-imagery variant (G5), not the reference.

**Validated 2026-10-23 against the `cffdrs` R package** (1.9.2;
`Fire_Risk_Model/tests/test_fwi_cffdrs.py`, `test_fbp_behaviour.py`). The FBP
port agrees to ~1e-12 on 6,000 seeded rows. `fwi.py` did not agree at first --
up to 2.8 FFMC points -- and was corrected to the reference: the FFMC rain
correction above 150 % moisture now uses the pre-rain moisture (Van Wagner
1987 eq. 3b; it had used the updated value), the FFMC constant is the exact
250 x 59.5 / 101 rather than the printed 147.2, and DMC wetting uses
280 / e^(0.023 P0) with an unrounded 43.43 x 5.6348. All six codes now agree
to ~1e-14. `_fwi.json` sidecars built before this are legacy.

**Ignition, interim:** until the continuous ignition models' coefficients are
in hand (Q26), R0's ignition branch uses the GLC-X-42 Table 1 classes (FFMC
for sustainable flaming ignition, DMC for lightning ignition) as an ordinal
score. Those thresholds are set against FBP2025/FWI2025; GLC-X-42 states an
FWI1987 FFMC of 91 corresponds to about 91 in FWI2025, which is the basis
for applying them to Van Wagner codes.

**Season start** follows GLC-X-42 Appendix C-2: DMC/DC start three days after
snow disappears, or after three days above 12 C, both "surrogates" for ground
thaw -- which is what an observed snow-off date (the imagery slot) replaces.

---

## A-27 — The final test set is grouped by fire as well as by place

**What we assume:** patches are grouped as connected components over a shared
0.1-degree block OR a shared NBAC fire, and the v2 test set is the v1 test set
closed under that grouping.

**Why:** the 99 fire patches are 82 fires; grouping by block alone let 8 fires
sit in two splits of the current pack, 5 across train and test. Nothing has
been reported on the test split yet, so it is fixed rather than retracted.
Frozen in `Fire_Risk_Model/splits/test_groups_v1.json` (35 patches, 15 groups,
sha256 `3e65e310...`). Cross-validation folds for v2 use the same groups.

---

## A-28 — Ignition receptivity is in scope; fire occurrence prediction is not

**What we assume:** the mirror rates three CFFDRS processes (GLC-X-42 p.32 and
Table 1): ignition, spread, intensity. Ignition means the probability of
*sustained* ignition given a firebrand -- a fuel and moisture property.
FOP (expected fires per 20 km cell from ignition-source density) stays out.

**Stage C's limitation, stated:** the ignition outcome is NFDB/NBAC
lightning-caused starts against controls matched on date and weather cell.
Lightning strike locations are not held (CLDN is commercial), so controls hold
weather fixed but not strike density. GOES GLM is a partial filter where it
reaches.

---

## A-29 — The CubeSat decision rules, fixed before the results

**What we assume:** the study's three decisions are made by these rules,
written down on 2026-10-23 before any CFFDRS-mirror result exists.

1. **Bands and indices.** Per-slot nested band-set rankings are weighted by
   that slot's measured value to CFFDRS (its paired delta per process);
   processes weigh equally until Q1/Q28 says otherwise. Whole nested sets are
   combined, never single-band scores (rule 1). Choose the smallest k within
   one SE of the best combined score, with every chosen band selected in at
   least 4 of 6 folds; ties go to the cheaper chain (VNIR before SWIR). Keep an
   index onboard only if the index front end matches raw bands at matched k.
   Amended 2026-10-30 (James, A-41), replacing the band-count and cheaper-chain
   clauses above: the combined score uses the slots SAFARI will produce, the best
   score wins, the fast slots break ties, and cost plays no part. This came after
   the P6a, E-60, E-18 and P7 results, but before any P12 band decision and
   before a valid AVIRIS band search.
2. **Architecture.** At the chosen bands, the smallest preset within one SE of
   the best. A weather-dependent process runs onboard only if its skill at the
   expected uplink age is within one SE of fresh weather; otherwise ground.
3. **Hardware.** The lowest-power Xiphos board (Q7, Q8, Q9) on which the
   chosen model fits at <= 80 % of every resource and meets the per-scene
   latency budget; otherwise report the accuracy-resource Pareto step that
   fits. James (Q28): meet the latency, then minimise power.

   **Budgets, from `CubeSat_Sensors_and_Lenses.xlsx` (Main sheet, Mantis MS
   6 bands, 500-620 km, 2,000 km imaged per orbit):** a scene is
   1000 x 1000 px x 6 bands (12 MB); 63 scenes per orbit at 500 km (51 at
   620 km); orbital period 95.3 min.
   - **Required -- buffered:** every orbit's scenes processed within that
     orbit, which the sheet sizes storage for (0.76 GB/orbit): **<= 91 s per
     scene** (500 km, the binding case; 114 s at 620 km).
   - **Reported -- real-time:** keeping up while imaging (2.63 MB/s): <= 4.6 s
     per scene. Met or not is stated, not required.
   - **Power:** no processor cap in the sheet (cameras draw 6 W imaging); the
     rule minimises board power among boards that meet the latency.
   The selected sheet configuration has no SWIR camera; if the band
   decision adds one, the data rate and these budgets are re-derived from the
   sheet with that camera selected.

   **Addendum (2026-10-29, James: placeholder budgets accepted; noise stays
   placeholder).** P6 points to a SWIR chain (E-60: SWIR1 is worth ~4 days of
   snow-off; E-22: SWIR first for structure), so the sheet's two SWIR cameras
   were added to the Mantis MS with the sheet's own formulas (built-in optics
   scaled from 500 km, push broom, square scenes, 2,000 km imaged per orbit):

   | added camera (sheet library) | GSD / swath at 500 km | raw per orbit (both cameras) | data rate while imaging | imaging power, mass, volume (both) | co-registered strip |
   |---|---|---|---|---|---|
   | Mantis SWIR, 4 bands, 1000-1750 nm (roadmap, TRL 8) | 14.8 m / 18.0 km | 2.08 GB | 7.3 MB/s | 12 W, 1.0 kg, 2 U | 18 of 32 km |
   | Chameleon SWIR, 4 bands, 1000-1750 nm (TRL 8) | 8.7 m / 11.2 km | 3.13 GB | 11.0 MB/s | 13 W, 2.1 kg, 3.5 U | 11 of 32 km |

   - **Latency budget unchanged:** a joint scene is processed on the MS grid
     (SWIR resampled to 32 m), 63 scenes per orbit, so **<= 91 s per scene**
     still binds; the input grows to 10 channels on 1000 x 562 px (Mantis
     SWIR) or 1000 x 350 px (Chameleon SWIR), since only the co-registered
     strip has both. Real-time stays reported only (<= 4.5 s per scene).
   - **Storage:** the buffered case now needs 2.1-3.1 GB per orbit.
   - **SWIR2 is not in either camera.** Both stop at 1750 nm (standard
     InGaAs); P6a chose B12 (2190 nm) first in 60 % of searches. Whether the
     structure targets need it is E-61's question; if they do, no camera in the
     sheet supplies it (only the placeholder extended-InGaAs and hyperspectral
     rows reach 2.5 um).
   - **Swath:** VNIR+SWIR estimates exist only on the narrower SWIR swath
     (56 % or 35 % of the VNIR swath). Revisit falls by the same factor for any
     product that needs both chains.
   At 620 km every count scales as in the main budget (51 scenes per orbit,
   114 s per scene).

   **Revision (2026-10-29, James asked for the latency to be rechecked; before
   any P12 result).** The 91 s rested on two optimistic inputs: the sheet's
   2,000 km imaged per orbit (a placeholder) and processing spread over the
   whole orbit. A pass over the boreal and mixedwood belt (45-68 N) images
   ~2,560 km, and at 500 km up to 35.7 min of the 94.5 min orbit is in eclipse,
   so processing confined to sunlight (no battery draw) has >= 58.8 min.

   | 500 km (620 km) | scenes per orbit | whole orbit | sunlit part only |
   |---|---|---|---|
   | sheet, 2,000 km | 63 (51) | 90 s (114 s) | 56 s (72 s) |
   | **boreal + mixedwood, 45-68 N** | **80 (65)** | 71 s (89 s) | **44 s (57 s)** |
   | all Canada, 42-83 N | 143 (115) | 40 s (51 s) | 25 s (32 s) |
   | real-time, keeping up while imaging | -- | 4.5 s (5.8 s) | -- |

   - **Required: <= 44 s per 1000 x 1000 px scene** (500 km, boreal pass,
     processing in sunlight only), replacing 91 s. Reported beside it: the
     all-Canada 25 s and real-time 4.5 s.
   - **Camera (James):** the budgets keep the sheet's camera geometry (Mantis
     MS-like push broom, 32 m, 1000 px across) and assume the flown camera
     carries whichever bands P12 selects; a scene is 1000 x 1000 px x k bands.

   **Simulated check (2026-10-29, EO_Simulation repo: OrbitPy J2 propagation over
   one year from 2027-06-01, LTDN 10:30, a look needs the sun >= 10 deg up).** The
   hand budget holds, but the binding count is 82 scenes, not 80.

   | | 500 km | 620 km |
   |---|---|---|
   | daylight forest-belt track per imaging orbit (median / max) | 2,554 / 2,625 km | 2,629 km |
   | scenes per imaging orbit (median / max, April to October) | 79 / **82** | 64 / 66 |
   | sunlit minutes per orbit | 59.3-60.5 | 62.2-63.5 |
   | **tightest budget, s per scene** (sunlit time / scenes) | **43.4** | **56.5** |
   | real-time, s per scene | 4.5 | 5.7 |
   | forest-belt imaging orbits per day; scenes per day (fire season) | 4.3; 300 | 4.2; 239 |

   - **Required budget: <= 43 s per scene** (43.4 rounded down). It binds from
     late February to late October. In winter the low sun shortens the track
     and the budget relaxes to about 97 s.
   - **ETS contacts** (rooftop, 10 deg mask). Every day of the year has at least
     2 contacts (500 km) or 3 (620 km). Daily means: 3.5 (4.0) contacts of
     6.5 (7.7) min, 21 (28) min in total. Longest gap: 12.9 (11.6) h. Contacts
     fall around 11:00-12:30 and 21:00-22:00 local time.
     From the end of a belt pass to the next contact: median 7.5 h (6.1 h), 90th
     percentile 9.1 h (9.3 h), never more than 10.6 h. Products land the same day.
   - **Revisit is the new constraint (Q37).** A nadir camera with a 32 km swath
     needs at least C cos(lat) / (swath x orbits per day) days to see every
     point once: 58 days at 45 N and 35 at 65 N (500 km). With the 18 km SWIR
     swath: 104 and 62 days. Some altitudes never reach full coverage because
     the ground track repeats first.
     - **500 km is one of them.** It makes 15.1995 orbits per day, close to
       76 orbits in 5 days, so it revisits the same strips every 5 days. In 30
       July days it sees only 20 % of the belt (SWIR 15 %).
     - **620 km** is close to a 237-orbit, 16-day repeat. It sees 75 % (SWIR
       47 %) of the belt in 30 days, and every point at 45 N by day 91.
     - Figures: EO_Simulation `results/figures/`.


---

## A-30: Ignition receptivity from Beverly & Wotton (2007), mapped onto FBP fuel types

**Assumption.** Until the canopy-closure model arrives (Q26), R0's ignition branch is P(sustained flaming) from Beverly & Wotton (2007), *IJWF* 16:161–173, Table 6. Their ten categories come from test-fire sites at Fort Smith and 100 Mile House (1958–61). The FBP fuel types map onto them as follows:

| FBP fuel | Category | Predictors |
|---|---|---|
| C-1 | FC3, pine–lichen | FFMC |
| C-2 | FC8, spruce–moss | FFMC, DMC |
| C-3, C-4 | FC4, pine–moss | FWI |
| C-5, C-6, C-7 | FC5, pine–needles (analogue) | DMC, ISI |
| M-1 to M-4 | FC6, mixedwood–moss | FFMC, DMC |
| D-1, D-2 | FC10, aspen–leaf, FWI-System model | DMC |
| O-1a/b, before leaf flush | FC1 | RH |
| O-1a/b, after leaf flush | FC2 | FFMC |
| S-1 to S-3 | none (NaN) | — |

**Why each choice:**

- **Pine (C-3, C-4).** FC3, FC4 and FC5 come from one jack pine stand and differ only in the ground fuel that was lit. The site description names moss and lichen as predominant, so moss is the default. Ground fuel is an explicit argument, which makes it a candidate imagery slot: lichen is spectrally distinct.
- **Aspen (D-1, D-2).** FC10's FWI-System model has "considerably less support" than its site model. The site model needs measured litter moisture, which we do not have.
- **Seasons.** The paper's spring/summer split is leaf flush, so leaf state selects the grass category.
- **Inputs.** The fits used diurnally adjusted FFMC and ISI. R0 uses the daily 13:00 LDT codes in their place, and the FWI System ISI rather than FBP's slope-adjusted one. Below FFMC 70 the curves are extrapolations, because test fires were only run at FFMC ≥ 70.

**Check.** Our implementation reproduces the paper's own reading of its curves: about 90 % for FC3 at FFMC 86, and about 90 % and 96 % for FC6 and FC8 at DMC 80, FFMC 89.

---

## A-31: The CFS fuel decision tree, run on SCANFI

**Assumption.** The SCANFI fuel reference is the CFS decision tree that built the 2019 CWFIS layer (Swystun 2018, shipped with that layer), run on each SCANFI v2 time step. It is implemented in `Fire_Risk_Model/src/data/fuel_tree.py` and outputs the 2019 code space. The A-11 judgement rules (`fuel_type_from_ecology`) are kept only as a rule-set comparison.

SCANFI cannot feed the tree everything it expects. The deviations:

- **Non-fuel.** The kNN layer splits fuel from non-fuel at 60 % vegetated; SCANFI has no such layer. Only WorldCover water is used as non-fuel, because WorldCover 2021 is post-fire for the 2019–2020 fires: a burn scar reads as bare ground. Rock outcrops therefore fall to the open-ground rule (D-1/2).
- **Layers not held.** Ecozone, NALCMS, cropland and urban are not held. The open-ground refinements (O-1, non-fuel, D-2) are skipped, and the taiga branches take their non-taiga side (C-2 instead of C-1).
- **Species.** SCANFI's species channels stand in for the kNN leading species:
  - OtherCon (white spruce, lodgepole and Douglas-fir, merged when sidecars are aligned) takes the spruce/subalpine-fir rules.
  - WRPine takes the white-pine rules.
  - Poplar takes the broadleaf-fill rules.
  - Tamarack counts as broadleaf, as in the tree.
- **A-11 comparison arm.** The same post-fire concern applies, so its non-treed channels are restricted to water.

**Leaf state for the legacy R0.** The legacy R0 uses 30-June weather (A-24), so leaf state is "green": D-1/2 resolves to D-2, M-1/2 to M-2, and an unresolved O-1 to O-1b. Codes a layer names explicitly (D-1, M-1 at 15 or 25 %) keep their name. P3 replaces this with the green-up date.

---

## A-32: The dated design, which supplies P3's weather, start-up and leaf state

**Assumption.** From P3 on, each patch is scored on its own date D (A-24), with inputs built the way operational CFFDRS builds them. The P3 decisions were made by James on 2026-10-24.

- **Fire date.** D is the earliest of NBAC's `HS_SDATE`, its `AG_SDATE`, and the start of any other NBAC polygon overlapping the patch. This amends A-24, which used `HS_SDATE` first. An earlier D can only make every input more strictly pre-fire. Confusers take their target fire's day of year in their own year. Unburned patches, and the 13 confusers with no target polygon, draw a day of year from the development fires in their latitude band (<55, 55–60, ≥60 °N), seeded by the stem. Test-group fires are excluded from that pool.
- **Weather is read on D−1**, from ERA5-Land *hourly* at 13:00 LDT:
  - **Observation time.** 13:00 LDT equals 12:00 LST, the FWI1987 observation time. The UTC hour uses the nominal standard zone round(lon/15). Across our patches this sits within an hour of the legal zone.
  - **Variables.** Temperature, RH (Magnus, over water) and 10 m wind speed and direction at that hour.
  - **Rain** is the 24 h ending then. It comes from ERA5-Land's accumulated `total_precipitation` as acc(d, h) + acc(d, 00) − acc(d−1, h), checked against `total_precipitation_hourly`.
  - **Previous scheme.** The pre-P3 daily-aggregate scheme (daily maximum temperature, daily-mean dewpoint and wind, UTC-day rain) is kept as the variant `daily_flat`.
- **Start-up (GLC-X-42 Appendix C-2), operationalised:**
  - A day is snow-covered when ERA5-Land snow cover is at least 50 %.
  - **Snowy winters.** If any day from 1 January to 1 March is snow-covered, the season starts on the third consecutive snow-free day on or after 1 March.
  - **Snowless winters.** Otherwise it starts on the third consecutive day at or above 12 °C at 13:00.
  - **Season end.** The season ends the day before the first run of three snow-covered days on or after 1 August, or on 31 December if there is none.
  - **Previous season.** It starts from the default values (FFMC 85, DMC 6, DC 15).
- **Overwintered DC** (Lawson & Armitage 2008) uses `cffdrs`'s coefficients, a = b = 0.75 (James).
  - Winter precipitation is ERA5's total precipitation, rain plus the water equivalent of snow, from the fall end to the spring start.
  - Overwintering often returns the floor of 15 after wet boreal winters. That is the formula working, not a missing value.
- **Before the season starts.** If the season has not started by a lag day, the codes there are the start values, flagged `season_started = False`.
- **Day length (E-50).** The variant scales Van Wagner's 46 °N DMC factors by astronomical day length at the patch latitude over that at 46 °N, mid-month. This is our construction:
  - `cffdrs`'s `lat.adjust` only changes latitudes at or south of 30 °N.
  - FWI2025's hourly sunrise-to-sunset DMC changes more than day length.
- **Leaf state on D** comes from the CWFIS daily green-up product (1 km, 1 = green, held for 2020–2023), per pixel.
  - **Fallback.** For 2019, or dates outside 1 April–31 October, each pixel takes the majority of its 2020–2023 values on the same calendar day, and is leafless outside that window.
  - **FBP and ignition.** Green resolves D-1/2 to D-2, M-1/2 to M-2, O-1 to O-1b, and Beverly & Wotton grass to FC2.
  - **FMC.** It is computed for day of year D.
- **Second "cffdrs" weather source (E-52).** It is the nearest CWFIS station reporting all six codes on D−1 (2010s and 2020s exports), kept for every lag.
  - Those codes are CWFIS's own, under each agency's start-up.
  - Provincial agency stations are not in the export.
  - **Distance cap.** A station more than 300 km away is not one CFFDRS would use for the patch. One 2018 confuser's nearest reporting station was in Nebraska, 1,062 km away. Such patches get no station weather. The median distance is 56 km (90th percentile 132 km).
- **Imagery estimators move to P6.** Sentinel-2 snow-off and green-up (E-18's and E-40's imagery arms) go to P6, so P3 uses no imagery (James).
- **Amendment (2026-10-29): start dates outside the polygon's NBAC year are dropped.**
  - **Where it happens.** The 2024 and 2025 NBAC releases give some polygons an agency start (AG_SDATE) from an earlier fire: 9 polygons in 2024 and 27 in 2025. None do in 2019–2023.
  - **Example.** 2025 fid 591 has AG_SDATE 2019-05-23 (ending 2019-05-31) but hotspot dates 2025-05-12 to 2025-10-01.
  - **Effect on the 2024–2025 cohort.** The earliest-start rule gave two frozen 2025 fire patches D in 2019 and 2021. They were re-dated to their in-year hotspot starts (2025-05-12 and 2025-06-04) before anything was scored on them.
  - **Rebuilt.** Their composites, weather, stations and CWFIS grids were rebuilt. Every cohort label was rebuilt too, since the label rule uses the same starts.
  - **Holdover fires.** A fire held over from the previous year starts, for this year's area, at its in-year start.

---

## A-33: Pre-fire imagery, dated labels and the v2 pack (P4)

**Assumption.** From P4 on, the imagery the models see ends the day before D, and the labels count only what burned from D on.

- **Pre-fire composite** (`Fire_Risk_Model/src/data/prefire.py`). It is a Sentinel-2 SR median over D−45 to D−1, built on the exact grid of each patch's existing `_bands.tif`, so every sidecar stays aligned.
  - **Widening.** If fewer than 90 % of the patch's pixels have at least one clear observation, the window widens to D−90 to D−1.
  - **Fallback.** If it is still too thin, the composite comes from the previous year's 1 July to 30 September. That is leaf-on and pre-fire, but a season early, and it is flagged (`composite_fallback`).
  - **Clear observation.** s2cloudless probability below 40, as in the existing pipeline, and Scene Classification not cloud shadow, cloud, cirrus or snow.
  - **Masking snow and shadow is new.** The legacy pipeline masked cloud only. Its April–June composites therefore carry spring snow: on one 55 °N patch, B4 is 750 against 339 and B11 937 against 1,382.
  - **Unchanged legacy.** The legacy `_bands.tif` is untouched.
- **Dated labels** (`labels.rasterize_dated`).
  - **1:** inside an NBAC polygon whose fire (earliest of HS/AG start) began on or after D.
  - **255 (ignore):** inside one that began before D, or has no start date.
  - **0:** elsewhere.
  - **Current effect.** Because D is the earliest start of any polygon overlapping a fire patch, no development or test pixel is currently ignored. Every burned pixel carries over from the legacy label.
  - **NBAC 2016–2018** were fetched so the 19 confusers from those years are labelled too.
- **v2 pack** (`src/data/pack_v2.py`, `scripts/python/pack_cffdrs_v2.py`).
  - **Contents.** Fire, confuser and unburned patches, as 256 px tiles on the v1 grid rule. The bands are reflectance from the pre-fire composite. Alongside them: the dated label, CWFIS 2019 and SCANFI-tree fuel codes, eight per-pixel slots (percent conifer from each source, closure, height, slope, aspect, leaf state on D), and a per-patch scalar vector. The scalars hold:
    - the operational codes at lags 1, 2, 3 and 7;
    - the start-up, day-length and daily-aggregate variants;
    - the station codes and station distance;
    - FMC on D, day of year, place, and the composite window and fallback.
  - **Excluded.** The bare, cloud and water patches are spectral hard negatives without dates or weather. They stay in the v1 line.
  - **Splits.** The test set is the frozen v1 test set exactly (asserted). Every other group goes whole to train or val by its members' v1 split (majority, ties to train), so no fire or 0.1° block straddles train and val.
  - **Radiometry** is left to the loader (P5), unlike v1's pre-normalised tiles.
- **As built (2026-10-25).**
  - **Best window.** When no window reaches 90 % coverage and last summer has no scenes, the composite is the best-covered window, recorded `accepted: false`. This affects three 2016–2017 confusers, from before Sentinel-2 surface reflectance covered these areas well.
  - **Excluded from the pack.** Development patches whose composite covers under half the patch are left out of the pack (2 patches).
  - **Memory limit.** High-latitude 90-day windows exceed Earth Engine's per-request memory; those are fetched four bands at a time, giving the same composite.
  - **Test set.** It is the 33 frozen test patches of the cohort's kinds. The other 2 frozen test patches are bare, cloud or water, outside the cohort.
  - **Pack size.** Train 162 patches (1,388 tiles), val 32 (283), test 33 (287). The bundle is `Fire_Risk_Model/data/stage2_fire_cffdrs_v2.tar`, sha256 `177717f1…`.

---

## A-34: The CFFDRS-structured network (P5)

**Assumption.** The learned rungs (`Fire_Risk_FW/src/fire_risk_fw/cffdrs_net.py`) are built and trained as follows.

- **The physics in the network** is a torch copy of the validated NumPy port.
  - **Parity.** The torch FBP matches the NumPy port to 1e-9 on the 6,000-row `cffdrs` fixture, and gradients are finite everywhere.
  - **Non-fuel convention.** Non-fuel and water get intensity 0 *and* P(sustained flaming) 0, where the P2/P3 evaluator excluded them from the ignition score. Within-patch ignition AUC therefore reads higher under the network (fold 0, same 18 fires: 0.672 against 0.573).
- **Starting point.** R2's logit starts as log1p(HFI) − 7, so HFI ≈ 1,100 kW/m maps to 0.5. Its residual on the CFFDRS inputs, every imagery correction and R4's free imagery branch start at exactly zero. R2 begins as R0, R3 and R4 begin as R2, and anything they add is learned.
- **Imagery corrections** pass through the unchanged physics:
  - percent conifer ± 30 points;
  - foliar moisture ± 30 % (clamped to 60–140);
  - crown base height × e^(±0.7);
  - curing ± 30 points.
  
  Leaf state has no correction form: its imagery arm is a replacement (Sentinel-2 green-up, P6).
- **Operational ("cffdrs") values:**
  - percent conifer from the fuel source (CWFIS code, or SCANFI continuous);
  - FMC on D from the FBP equations;
  - CBH from the ST-X-3 defaults;
  - curing 80 %, the FBP default, because the CWFIS curing product is not held;
  - leaf state from the CWFIS green-up product.
- **Weather.** Codes come from the configured source, variant and lag. Wind, RH and FMC are packed at lag 1 from ERA5 only, so lagged and station configurations pair their codes with those.
- **Scalars never broadcast as inputs.** They enter only through the physics and one per-patch danger term in the logit, as in `fusion.TwoHeadFusion`.
- **Training.**
  - **Crops.** Random 128 px crops, with no flips or rotations: aspect and wind are bearings, so rotating a tile changes the fire FBP computes. Evaluation uses full 256 px tiles.
  - **Loss.** Masked BCE: ignored and invalid pixels drop out.
  - **Selection.** Pooled pixel AUC on the held-out fold. Pooled, within-patch and between-patch AUC are all reported.
- **Folds.** 5 folds of whole groups (fire / 0.1° block, from the frozen file) over train plus val, split seed 0, and 3 training seeds. Contrasts are paired by fold and seed. The test split is never staged to the node.
- **Data handling.**
  - A patch missing any scalar a configuration reads is dropped (the one station-capped patch).
  - R0 is evaluated, not trained.
  - Configurations are JSON, so the cluster environment needs no YAML wheel.
- **Resources** are a first guess: 3 h, one A100, 12 CPUs, 24 GB per fit. They get recalibrated from `fits.jsonl` after the first array.

---

## A-35: How the slot sweep runs on Narval, and what it scores (after P7)

**Assumption.** From the second sweep on, `Fire_Risk_FW/scripts/shell/sweep_slots.sh` and `run_slots.py` work as follows. The first sweep (slots_v2, job 7289478) ran under A-34's first-guess request.

- **Measured on slots_v2** (300 fits, A100):
  - R0: 13–16 s per fit.
  - Trained fits: median 3.4 min, max 4.1 min (35 epochs at about 5 s each).
  - Median best epoch: 17 (R1) to 30.
  - Total about 15 GPU-hours.
  - That sweep ran no resource monitor, so GPU and RAM use are not measured for these fits.
- **The request per task** is 0:30:00, one A100, 12 CPUs and 16G:
  - Each task runs 3 fits, so the worst case is 3 × 4.1 min × 2 (safety) plus setup. That rounds up to `narval_resources.py`'s 30-minute floor.
  - 16G follows the v1 measurement on the same input path (1.04 GB MaxRSS).
  - The GPU stays a full A100. A MIG slice would fit in memory but carries its own CPU limit, and the job is input-bound.
- **How the sweep is cut:**
  - The fit list is written once at submission.
  - Tasks are grouped into sub-arrays of 20 (`CHUNK`). Each sub-array waits for the previous one with `afterany`, so a failed task does not stall the chain.
  - `PARALLEL` optionally caps running tasks within a sub-array.
  - R0 runs at seed 0 only, because its three seeds are identical.
  - Results go to `$EXP_NAME/$RUN_ID/<config>/f<fold>s<seed>/`, with task logs and `resource_usage.csv` under `tasks/`.
  - `SKIP_DONE=1` resubmits only the missing fits.
- **Per-fuel-family scores.** Each fit also reports pooled AUC per fuel family (C, D, M, O) and, per patch, within-patch AUC on that family's pixels. These are the outcomes E-36 (M-1/M-2) and E-38 (O-1) registered, which slots_v2 could not provide. The family comes from the fuel layer and leaf state the configuration's physics uses.

---

## A-36: The operational CFFDRS reference (E-55)

**Assumption.** Wherever CWFIS archived what it issued, results are also set against that, not only against our reconstruction. James asked for this on 2026-10-26.

- **Source.** The CWFIS GeoServer's time-enabled WCS (`public:<layer>`, `time=YYYY-MM-DD`), fetched by `Fire_Risk_Model/scripts/python/fetch_cwfis_grids.py`.
- **What is archived:**
  - FWI and the danger class from 2018-01-01;
  - FFMC, DMC, DC, ISI, BUI and the FBP outputs (HFI, ROS, CFB, SFC, TFC, FMC, fuel type) from 2024-01-01.
  - All grids are 2 km in EPSG:3978.
- **Grid alignment.** Requests are snapped to the native grid (origin −2378164.08107, 3854382.22888). An unaligned box is resampled by GeoServer.
- **Per patch:**
  - **The date** is D−1, matching R0's weather.
  - **The value** is the mean of the cells whose centres fall inside the patch footprint. The centre cell is kept as a check (ρ 1.00 with the mean).
  - **The danger class** uses the majority class.
- **Not issued is not missing.** Where CWFIS issued nothing (its season had not started), the patch is left out of the primary result and scored as FWI 0 in a sensitivity check. It is never imputed from our reconstruction.
- **Between patches only.** No operational counterpart exists for within-patch results.
- **Assumed as issued.** The archive is taken to be what was issued on the day. Q30 asks CWFIS whether it was reprocessed.

**Naming (James, 2026-10-26).** Every comparison must say clearly whether its CFFDRS values were actually issued by CWFIS or reconstructed by us. Three terms are used, never interchangeably:

| Term | Meaning |
|---|---|
| **ISSUED by CWFIS** | Values CWFIS published: the archived grids, and the codes it computed at stations (`fwi_obs`). Shown in amber in figures. |
| **Reconstructed (ours)** | R0 to R4, and FWI from ERA5-Land. Every CFFDRS number in P2–P7 is reconstructed unless a line says otherwise. |
| **Operational input products** | Inputs operations also use (the CWFIS fuel layer, green-up product, station weather), fed into our reconstruction. Not issued outputs. |

"Operational" alone is not used for issued values.

**Update after slots_v3 (2026-10-27).**

- **Memory.** `--mem` is now 32G: two of fifteen `r2_warm` fits were killed at 16G at the R1→R2 hand-off. `run_slots.py` frees R1 before R2 trains.
- **Monitor.** `start_monitor` adds `job_mem_MiB`, the job's own cgroup memory. The existing RAM columns are node-wide.
- **Measured use** (45 tasks): 10 min median and 17 min max per task of 3 fits; GPU 25 % median, 1.5 GB peak; setup 38 s.

---

## A-37: The sensor noise model (rule 6; P6)

**Assumption.** Every P6 evaluation adds the noise a CubeSat band would carry, computed by `src/safari_bands/sensor.py` from the detector, optics and orbit configurations (`safari-bands snr <band_set>`). James approved using the placeholder instrument for now (2026-10-27).

- **Signal.** Electrons per unit reflectance, g. A Lambertian surface under a 5778 K blackbody sun at 1 AU (within about 15 % of measured irradiance at 500–2190 nm) is integrated over the band's Gaussian response × QE. The integral is taken through the pupil area, the pixel's solid angle, the optics transmission and the integration time × TDI.
- **Noise.** σ_ρ = √(ρ/g + (dark·t + TDI·read²)/g²): shot noise on the signal, dark current, and read noise once per TDI stage (the conservative digital-TDI case).
- **Reference geometry.** Solar zenith angle 55° (spring overpasses at 45–60°N, brief §4) and a two-way atmospheric transmittance of 0.8 in windows. Both are placeholders.
- **Detector choice.** A band uses the detector it names, else the cheapest that covers its centre: silicon to 1000 nm, standard InGaAs to 1700 nm, extended InGaAs beyond (brief §5).
- **Not subtracted: the source data's own noise.** The P6 inputs are medians of 5–20 Sentinel-2 observations, or 4 × 4 block means of AVIRIS-NG pixels, so their noise is well below one CubeSat acquisition's. The full CubeSat noise is added on top, which slightly overstates the total and errs toward penalising a band.
- **Not modelled yet (Phase 5):** saturation (reported, not clipped; with the placeholder silicon full well, the blue band fills at reflectance 0.24), quantisation, PRNU, stray light, and residual atmospheric-correction error.
- **Every result is reported twice,** noisy and noise-free (rule 6), and labelled as using a placeholder instrument until Q2–Q4 are answered.

---

## A-38: The P6a ecology estimator searches (E-22, E-59, E-62's Sentinel-2 half)

**Assumption.** The ecology band searches are built as follows (James approved the P6 plan, 2026-10-27).

- **Imagery.**
  - The 279 ecology patches are rebuilt as **12-band** Sentinel-2 composites: the 11-band registry plus B12. James approved adding B12.
  - All bands come from one recipe, P4's compositing over June–August 2020 (A-33), on each patch's own grid (`build_ecology_b12.py`). On a test patch the rebuild matched the original 11 bands at r = 0.996.
- **Labels: SCANFI v2 2020,** the imagery's own year (`pack_ecology_v2.py`).
  - **Percent conifer:** needleleaf ÷ all species cover, P0's fix. Tamarack counts as broadleaf, as in the CFS tree.
  - **Closure (%), height (m), biomass, age and land cover.**
  - **FBP fuel family:** from the CFS decision tree on SCANFI. It's an inventory classification, not a CFFDRS output (rule 3).
  - Patches whose SCANFI layers fail to stream after 5 attempts have no labels and are left out.
- **Splits.**
  - 1° blocks, and a seeded 15 % of blocks frozen as the ecology test set (`splits/ecology_test_v1.json`). Any ecology patch inside a fire test cell is forced to the test side; there are none today.
  - Only `dev.h5` reaches Narval.
  - Each task holds out one of 5 outer folds of whole blocks. Band selection runs on an inner block split of the remaining training blocks (rule 5).
- **Model.** The on-chip-sized `TinyEcologyUNet` (base 8, depth 2), with four heads: percent conifer, closure, height and a 7-way fuel family. It trains for a fixed 30 epochs on 128 px crops with no early stopping, so no evaluation fold chooses an epoch.
- **Scores are skills against the training mean** (higher is better):
  - **Regression targets:** 1 − RMSE/RMSE_mean.
  - **Fuel family:** balanced accuracy rescaled so chance = 0, over classes with ≥ 200 pixels.
  - **Combined:** the mean of the four.
  - RMSE in % and m is reported alongside.
- **Searches.**
  - Greedy nested sets up to k = 8, in the raw + indices mode with noise, for the combined skill and for each target.
  - A no-red-edge path excludes B5, B6 and B7 (E-62's Sentinel-2 half).
  - **Evaluation:** every nested set on the outer fold. The combined and no-red-edge paths and the all-bands reference are scored in raw / indices / raw + indices (E-59); every row is scored noisy and noise-free (rule 6).
- **Noise.** The placeholder instrument (A-37), exported as `Fire_Risk_FW/configs/noise/s2_p6_12band_placeholder.json`. It's added to the bands before any index is formed.
- **Indices.** Every index the selected bands can form (the `formable` mode, A-36's catalogue). ECVs are not inputs.

---

## A-39: The P6c snow-off estimator (E-60)

**Assumption.** The snow-off searches are built as follows.

- **Truth (Q33).** Observed snow on ground at ECCC climate stations, from the MSC GeoMet API: 708,181 station-days from 880 stations, 2018–2024.
  - Flag E (estimated) is dropped; T (trace) counts as no measurable snow.
  - The CWFIS `sog` column is not used: for most stations it is a gridded analysis.
- **Snow-off date.** The day after the last day on or before 30 June with snow on the ground, kept if the next 3 days are reported snow-free.
- **Which station-years count.**
  - Snow on ≥ 10 days in January–April.
  - ≥ 80 % of March–June reported.
  - A snow-off date on or after 10 March.
- **Sentinel-2 at stations.** S2 SR from 1 March to 15 July, a 30 m-radius window mean of 12 bands.
  - Nothing is masked on s2cloudless, which calls snow cloud. Observations whose window is ≥ 50 % SCL cloud or shadow are dropped.
  - Result: 1,037 station-years and 25,434 observations.
- **Splits.** 1° station blocks, with a frozen 15 % (22 of 146 blocks) as the snow test set (`splits/snow_test_v1.json`). Searches run inside folds of whole blocks (rule 5).
- **Estimator and score.**
  - A per-observation MLP (2 × 32) classifies snow vs no snow, trained on the station's same-day snow on ground, with balanced classes.
  - A station-year's date is the midpoint between its last snow-classified observation (on or before 30 June) and the next clear one.
  - The score is the median absolute error in days against the station date; per-observation balanced accuracy is reported beside it.
- **Searches.** Greedy nested sets to k = 6, with sensor noise added before indices (A-37):
  - **all:** any band;
  - **vnir:** no B11 or B12 (E-60).

  Every nested set is then scored in raw / indices / raw + indices, noisy and noise-free.

---

## A-40: The P6a-HS AVIRIS-NG band searches (E-61, E-62; E-23 to E-25)

**Assumption.** The AVIRIS-NG searches are built as follows. James asked for searches as broad as possible; vendor filter sets are only reference points (2026-10-27).

- **Pack** (`Fire_Risk_Model/scripts/python/pack_aviris_v1.py`).
  - **Inputs:** the 42 pre-fire lines, each ingested at 4 × 4 block means (~20 m, every usable channel).
  - **Labels:** SCANFI v2 2020, the step E-61 registered. Labels are read at each pixel by nearest neighbour, with the ecology pack's targets: percent conifer, closure, height and FBP fuel family.
  - **Dropped pixels:**
    - inside an NBAC perimeter that burned between the flight and 2020 (lines flown 2018) or between 2020 and the flight (lines flown 2022), because there the label describes a different stand;
    - outside SCANFI's coverage (no land cover);
    - bright pixels (mean 450–500 nm > 0.25: cloud, snow, glint).
  - **Sample:** a seeded 30,000 pixels per line.
  - **Spectra:** resampled to the first line's wavelength grid. The 2018 and 2022 grids differ by at most 0.34 nm.
- **Splits.**
  - **Groups:** lines whose footprints overlap, with boxes buffered by 0.05°. That gives 18 groups from the 42-line manifest, so the groups don't change as lines arrive.
  - **Frozen test set:** a seeded 15 % of groups (3 groups, 5 lines), in `splits/aviris_test_v1.json`.
  - **Fire test ground:** pixels in a fire-study test cell also go to test.
  - **Transfer:** only `dev.npz` reaches Narval.
  - **Search folds:** outer folds are whole groups, and selection runs on an inner group split (rule 5).
- **Candidate grid** (`config/grids/p6_hs.yaml`, exported by `safari-bands hs-grid`).
  - **Spacing:** centres every 10 nm.
  - **Which candidates are kept:** a candidate's FWHM extent must lie inside its arm's range and its detector's range, and miss every forbidden region of `atmospheric_windows.yaml` (rule 7, as `validate` applies it).
  - **Arms:**

    | Arm | Experiment | Candidates | FWHM (nm) | Max k |
    |---|---|---|---|---|
    | VNIR | E-62 | 292, on silicon | 10–100 | 6 |
    | VNIR, no response in 700–760 nm | E-62 | 261 | 10–100 | 6 |
    | SWIR on standard InGaAs, config C's VNIR fixed | E-61 | 189 | 20–100 | 4 |
    | SWIR on extended InGaAs to 2400 nm, config C's VNIR fixed | E-61 | 414 | 20–100 | 4 |

    The extended arm puts every SWIR band on the extended detector, one focal plane as in config C.
  - **References:** config A, B and C, config C's VNIR alone, Mantis VNIR6, Mantis MS + SWIR, and Sentinel-2 12-band.
  - **Data coverage:** a candidate with less than 90 % of its response over measured channels is not synthesised.
- **Where this narrows E-61's registered windows (Q34).** E-61 registered 1003–1359, 1414–1749 and 1970–2400 nm (A-22's AVIRIS bad-band gaps). Rule 7's forbidden regions also remove 1262–1288 nm (O2), 1330–1359 and 1414–1490 nm (water vapour, which includes the 1450 nm leaf-water feature unusable from orbit), and 1970–1980 nm. The standard InGaAs placeholder cuts off at 1700 nm, not 1750. Rule 7 can't be relaxed without James, so the grid applies it.
- **Estimator.** A per-pixel MLP (2 × 64) with the P6 ecology heads: percent conifer, closure, height, and a 7-way fuel family. The pack is pixels, not tiles.
  - **Scores:** the ecology skills (A-38), with the combined skill as the search score.
  - **Search fits:** 400 steps on a seeded 120,000-pixel subsample.
  - **Evaluation fits:** 3,000 steps on the whole outer-training fold, in raw / indices / raw + indices, noisy and noise-free.
- **Indices.** A band takes an index role when its centre falls in that role's window: blue 450–520, green 530–590, red 630–690, red edge 695–715 / 730–750 / 775–795, NIR 840–885, SWIR1 1550–1700, SWIR2 2080–2350. Where several bands fall in one window, the one nearest the middle wins. A set then gets every catalogue index its bands can form.
- **Noise.** The A-37 placeholder instrument, on each candidate's own detector, added before any index is formed.

**Amendment (2026-10-30): every line is placed with its map-info rotation; pack v1 is void.** AVIRIS-NG orthocorrected products are rotated rasters: the ENVI map info ends in `rotation=<deg>`, the flight heading in whole degrees (−78 to +86 on our lines). The first ingest ignored it and stored north-up positions, up to tens of kilometres off along a line. So every label in `data/aviris_v1` came from the wrong ground, and the sweep `hs_v1_provisional/20261029-1705` says nothing about bands (`docs/results/P6/p6a_hs_provisional`). Its groups and frozen split are unaffected, because they come from the manifest's boxes.

- **Ingest.** `ingest_aviris.py` reads the rotation and reference pixel, places blocks with GDAL's reading of the field (`line_affine`), and stores `rotation_deg` and `origin_ul` in the table.
- **Tables already ingested** (`georef_aviris_tables.py`; the archives are gone).
  - The rotation comes from the line's own header. Most archives keep it behind a 7–25 GB image in a gzip stream, so the script reads only the last 256 KB by HTTP range and inflates from a deflate block boundary; archives with the header in front need the first 20 MB.
  - A recovered header must reproduce the table's stored origin to 1 m.
  - One 2018 line resisted (`ang20180811t205747`). It takes a fit to its ABoVE outline, snapped to the whole degree (+9), allowed only where the outline hugs the data (edges within 20 m) and the fit is within 0.05° of a whole degree.
  - Without a header the 2022 outlines are not good enough: they sit 60–1,560 m from the data and the fit misses by up to 2.5°. Such a line would stay unplaced.
- **Pack.** `pack_aviris_v1.py` labels each line on its rotated grid and writes `data/aviris_v2`, so a stale copy can't pass for it. It leaves out any table without a rotation, and stops if under 90 % of a line's pixels fall inside its outline (ABoVE boundaries, independent of the header). The check would have stopped pack v1: 0.1–38 % inside.
- **Pixel size varies by line.** Lines are 4.6–7.0 m, so 4 × 4 blocks are 18.4–28 m, not the nominal 20.4 m. Labels are sampled at each block's centre, as before.
- **Fire test ground.** Pixels now go to test by their true position. Pack v1's fire test cells were tested at wrong positions, which is one more reason nothing from it carries forward.

## A-41: Mission cadence: nadir mapping, altitude unknown in 500–650 km (Q37)

**Assumption (James, 2026-10-30).** SAFARI images nadir only, with no pointing and no constellation. Its altitude is not chosen by the project: anywhere from 500 to 650 km, sun-synchronous.

- **Revisit.** One camera sees every point of the forest belt once in about 1.5–6 months, cloud-free (Q37 table). Some altitudes in the range, 500 km among them, fall on a short ground-track repeat and never cover the belt.
- **What SAFARI delivers.** Maps of slowly changing fuel structure: fuel type, percent conifer, closure and height (the P6a estimators).
- **What SAFARI does not deliver.** Dates and fast moisture variables come from Sentinel-2/HLS or the issued CWFIS products: snow-off/start-up (E-18, E-60), green-up (E-40), curing (E-38) and LFMC. SAFARI's imagery of them calibrates and validates.
- **P12 band decision (James, 2026-10-30): performance decides, disregarding cost.** The combined band score uses only the slots SAFARI will produce: fuel type, percent conifer, closure and height. The best score wins, and sets within one SE of it count as tied. A tie goes to the set with the best evidence from the fast slots (LFMC, curing, snow-off, green-up), which never lift a set that loses on structure. Cost plays no part, and neither does the number of bands. This replaces the brief's ranking by value per marginal cost (section 5).
- **Every band sweep's report lists the options (James, 2026-10-30).** A report gives as many useful options as possible, not one winner: each with its bands, score, per-target error, detector chain, cost, pros and cons (`src/safari_bands/band_options.py`, `T_options.csv`). Only options beaten at no higher cost and no more bands leave the table. Cost is qualitative (`config/cost/chains.yaml`) until Q6 gives figures.
- **Sizing uses the worst case in the altitude range.** The processing budget binds at 500 km (≤ 43 s per scene, A-29). Contacts with ÉTS are fewest at 500 km (minimum 2 per day). Revisit is the full range in the Q37 table.

## A-42: The 2024–2025 cohort pack and the two training regimes (P6b, E-56, E-63)

**Assumption (2026-10-30).** The cohort is packed in the v2 layout, one file per year.

- **Fuel.** `/fuel_cwfis` is the CWFIS 2024 layer, not 2019, which is older by more for these fires. Its codes 105, 415 and 675 have no 2019 equivalent, so they become 101, 425 and 665. The true percent conifer (15, 75 %) stays in the pixel slot. `/fuel_scanfi` is the SCANFI v2 2020 step, the latest before 2024.
- **Leaf state.** From the green-up grid CWFIS issued for D-1 or the nearest earlier issued day. The 2019–2023 patches read the state on D from the yearly archive; the one-day difference is accepted, since green-up changes over weeks.
- **Weather on sea.** ERA5-Land is land only. Two patches have centres on sea (one in 2024, one frozen 2025), and they use the nearest land point on rings of 0.1–0.3°, recorded as `weather_point`. A frozen patch must not silently drop out.
- **Bootstrap groups.** Components joining one fire or one 0.1° block: 240 groups over 240 patches, because the selection spreads patches widely.
- **Regimes (E-63).** The 2019–2023 folds are identical in both regimes, so results pair by fold and seed. Regime A adds all of 2024 to the training side of every fold and never validates on it. Regime B trains as before, then scores 2024.
- **2025 stays frozen.** `time_test.h5` stays on this machine: `bundle.py` and `open_extra` both refuse it. E-56's note says it runs on both years with no learning involved, but E-63 says 2025 is read once, in P10, so E-56's 2025 half waits for P10 too.

## A-43: Short cluster tasks are packaged into longer jobs

**Assumption (James, 2026-10-30).** The Alliance asks that jobs under an hour be packaged when there are 100 or more of them, so one array element now runs several tasks. `run_pool` in `Fire_Risk_FW/scripts/shell/_common.sh` does this with GNU parallel, which Nibi has, and falls back to a bash pool where it is absent. Each sweep's setting comes from what its tasks measured:

| Sweep | Measured | Packing | Jobs |
|---|---|---|---|
| `sweep_hs.sh` | 35–72 min, GPU 30–34 %, 3–4 GB | 6 tasks per job, 3 at once on one GPU | 13, not 75 |
| `sweep_slots.sh` | 3.4 min a fit, input-bound, GPU 25 % | 18 fits per job, one after another | 1 for each 18 fits, not 6 |
| `sweep_eco.sh` | 47–52 min, GPU 92 %, 12.6 GB | 3 tasks per job, one after another | 5, not 15 |
| `sweep_snow.sh` | 4.4 min, CPU | 15 tasks in one job, 4 at once | 1, not 15 |

- **Sharing a GPU is only for tasks that leave it idle.** AVIRIS qualifies. Slots do not gain, because they wait on data loading, and ecology fills the GPU.
- **A job that runs out of time is resubmitted with the same `RUN_ID`.** Finished tasks are skipped.
- **Resource logs move to the job.** Packed sweeps write `resource_usage.csv` under `<run>/_jobs/`, not per task.
- **Left alone.** `sweep_snow_maps.sh` and `sweep_eco_maps.sh` are 5 tasks each. The v1 sweeps (`sweep_bands`, `sweep_arms`, `sweep_axes`, `sweep_covariates`, `sweep_indices`, `sweep_replay`) belong to superseded results and aren't planned to run again; if one is, it should be packed first.

## A-44: Labels that owe nothing to Landsat (Q35)

**Assumption (James, 2026-10-30).** SCANFI is mapped from Landsat, SWIR included, so band rankings against it may favour SWIR. Two label sources test that, with the same search and pack layout.

- **Lidar height.** ICESat-2 ATL08 v007 `h_canopy_20m`, fetched through NASA's Harmony subsetter over the development AVIRIS lines (`fetch_atl08_subset.py`), then matched to the nearest block within 15 m (`pack_aviris_lidar.py`).
  - **Summers:** the two nearest each flight, 15 June to 15 September, so the burn filter still holds.
  - **Kept:** clear (`layer_flag` 0), snow-free (`segment_snowcover` 1), 60 m or lower. Ground with no canopy counts as 0 m.
  - **Replaces** the ABoVE training subsample tried first: 3,163 pixels and 17 lines with no match was too thin to search.
- **Ground plots.** MAGPlot v1.2, only sources published with original coordinates: Québec, New Brunswick, Newfoundland, Yukon and NorthForM. BC is fuzzed and left out (`pack_plots_v1.py`).
  - **Labels:** percent conifer by basal area of live trees, height as the 90th percentile of measured trees (3 or more), family C at 75 % conifer or more, D at 25 % or less, otherwise M. Latest measurement in 2014-2024.
  - **Left out:** flagged sites, disturbed or treated in or after the measurement year, burned per NBAC from then to 2021, under 2 m2/ha.
  - **Imagery:** Sentinel-2 median of July-August 2019-2021, mean within 20 m of the centre.
  - **Result:** 16,869 plots; 14,232 development in 171 blocks, and 2,637 frozen (`splits/plots_test_v1.json`, 15 % of 1-degree blocks plus fire test cells).
  - **Time gap:** plots measured from 2014 meet a 2019-2021 composite. Reported disturbances and NBAC burns are filtered; unreported ones are not.
- **What these cover.** Lidar answers height only. Plots add percent conifer and family. Closure has no independent label yet: plots do not measure it, and the fuel family cuts are ours, not the CFS tree.
- **Agreement with SCANFI, development data, no fitting** (`external_label_check.py`): percent conifer Spearman 0.81, RMSE 21.7; height 0.56, RMSE 5.8 m, SCANFI 3.5 m lower; family 71 %. The height definitions differ, so read that bias with care. Against lidar: height Spearman 0.55, RMSE 4.9 m, bias +0.1 m (98,586 pixels), so the 3.5 m gap shows only against plots.
- **Lidar coverage, 2026-11-01.** `aviris_lidar_v1` holds 98,586 pixels in 11 groups. Nine of the 37 development lines have no ATL08 yet (Harmony jobs held at 0 %), leaving out groups 15, 16 and 17. Group 1 is out for another reason: its one line, `ang20180811t190237`, keeps 1 % of its blocks after the bright filter, and none lie under a track. `ang20220813t190330` has no track within 19 km.
- **Lidar coverage, 2026-11-02.** All 18 held Harmony jobs finished, so `aviris_lidar_v2` holds 139,848 pixels in 14 groups from 35 of the 37 development lines, adding groups 15, 16 and 17. It keeps every `aviris_lidar_v1` pixel. The two lines left out are the ones above. Against SCANFI height: Spearman 0.56, RMSE 4.6 m, bias +0.2 m. `hs_lidar_v2` runs on it.
- **Open ground (James, 2026-11-01).** Open pixels take the existing FBP families, no new class: D below 10 % closure splits by SCANFI land cover (`pack_ecology_v2.open_family`). Shrub, herbs and bryoid go to grass (O), rock to non-fuel (NF), SCANFI water to WA. Tree classes keep D. Shrub and bryoid as grass are approximations.
  - **Decided (James, 2026-11-01):** bryoids are fuel, and O is the only open fuel family. Slash is a cut within 5 years before the imagery (`--slash-years`).
  - **Harvest source:** NTEMS CA Forest Harvest 1985-2022 (Hermosilla et al. 2016). CanLaD v1.1 was preferred, but its GeoTIFFs returned 403 on 2026-11-01. Landsat-derived, used only to sort pixels.
  - **Harvest filter:** pixels cut between flight and label step are dropped, like burns (10,202 of 16.3 million kept development pixels).
  - **Pack:** `aviris_v3` held bryoid as non-fuel, and `aviris_v4` replaces it. In `aviris_v3`: 42 lines, 1,087,281 development pixels. Family shares: C 22.0 %, D 15.1 % (was 40.5 %), M 17.5 %, O 18.9 %, NF 4.1 %, WA 22.3 %, S 0.09 %. The frozen split is unchanged.
  - **`aviris_v4`:** the same pixels, spectra, targets and groups. Only 17,584 pixels moved (1.62 %), all bryoid from NF to O, so O is 20.5 % and NF 2.5 %. `hs_v4` runs on it and replaces `hs_v3`.
  - **`ecology_v3`:** the same tiles, bands, targets and frozen split as `ecology_v2`. Among valid development pixels: C 21.1 %, D 10.1 % (was 54.7 %), M 10.9 %, O 33.7 %, NF 9.6 %, WA 14.5 % (was 13.2 %), S 0.22 %. Slash is 127,349 pixels in 68 of 208 blocks, the largest block holding 11 %, so unlike AVIRIS it can be learned. `eco_v3` runs on it and replaces `eco_v2`.
  - **Slash is too rare to learn in the AVIRIS packs:** 982 pixels, 968 of them in group 7. A fold holding out group 7 trains on almost none. Read slash skill from this pack with care.
  - **Fuel code unchanged:** `fuel_from_scanfi` still feeds the fire study, so only the family label moves. The ecology pack takes the same labels as `ecology_v3`, with harvest read at every pixel and 2020 as the imagery year.
- **Land-cover names.** SCANFI classes are 1 bryoid, 2 herbs, 3 rock, 4 shrub, 5 broadleaf, 6 conifer, 7 mixed, 8 water, checked against closure, height and WorldCover. `LCC_CLASSES` in `scanfi.py` is wrong but kept, since ecology patch file names embed it; use `LANDCOVER_NAMES`.
## A-45: The imagery fuel slot (E-35)

**Assumption (2026-11-03, written before any E-35 result).** James asked for the code on 2026-11-03. These are the placeholders it uses; none has been reviewed yet.

- **Estimator.** The ecology model, refit on the whole ecology development set with the sweep's hyperparameters, raw + indices, with sensor noise (rule 6). It sees ecology tiles only, so no fire outcome reaches it, and the slot folds need no matching fit. One fit, seed 0.
- **Bands.** The 11 bands both packs hold. The fire packs have no B12, so a set using it is refused. A flown band set can be swapped in with `BANDS=`.
- **From family to fuel.** The estimator has no species head, so it gives a family, not a fuel type. A pixel whose family agrees with SCANFI's keeps SCANFI's code. One that disagrees takes a default: C-2, D-1/D-2, M-1/M-2 at 50 %, O-1, S-1, non-fuel, water. So the arm measures what an imager adds to an inventory, not an imager alone.
- **Slash.** The FBP table has no slash code, so code 21 is ours, and S-1 stands in for slash of unknown origin.
- **Residual.** A replaced slot is also taken from the residual: with fuel replaced, it sees the estimated closure and height, and CWFIS percent conifer is blanked.
- **Twin.** The shuffled twin permutes the estimates across the batch, as it permutes bands.
- **Sidecars, not a new pack.** Estimates sit beside the fire pack, so earlier results keep their files. Frozen files are refused, and test estimates are made once, in P10.
- **Not built.** The register also names `imagery_correct` for fuel. FBP takes one discrete fuel per pixel, so a correction needs a soft mix over fuels, which isn't built. Replacing CBH from height needs a height-to-CBH ratio we don't have, so it isn't built either.
- **Main risk.** The estimator learned June-August 2020 composites, and the fire tiles are pre-fire composites, often spring: median NIR is 0.18 on the fire pack and 0.28 on the ecology pack. If `agreement.json` shows poor agreement with SCANFI, a null result here says the estimator did not transfer, not that imagery has no value.
- **Reading by family.** Replacing fuel changes which pixels count as which family, so E-35 is read on all pixels.

## A-46: The Stage B and Stage C datasets (P8, P9)

**Assumption (2026-11-03).** James asked for these pipelines on 2026-11-03. The values below are placeholders until reviewed. E-41 and E-44 are registered, so nothing here changes what they test.

**Stage B (`build_spread_dataset.py`, `data/spread_v1`)**
- **Rows.** CFSDS v1.1 fire-days of the development fires, joined on the fire ID: 4,925 rows, 70 fires. Twelve fires touching the frozen test groups are left out, and their patches aren't opened.
- **Fuel.** A fire outgrows its 11.2 km patch, so only 805 rows fall on it. Those take SCANFI from the step before the fire. The other 4,120 take the national CWFIS 2019 layer with burn scars, so they have no closure or height. Column `fuel_source` says which. The 2019 layer can be up to 4 years older than the fire.
- **Imagery.** E-42 can only use the 805 rows on a patch, unless fires get new chips.
- **Physics.** FBP ROS from each row's FFMC, BUI and wind. Slope is left out because the row has no wind direction. Leaf state is the patch's on D, held for the whole fire, which will be wrong for fires lasting past green-up.
- **Units.** ROS is per minute and CFSDS spread is per day, so the comparison is by rank, and the gap is reported as implied burning hours.

**Stage C (`build_ignition_dataset.py`, `data/ignition_v1`)**
- **Starts.** NFDB `CAUSE = N`, from 2017. `labels.is_lightning` had no `N`, so it would have matched nothing. Natural cause is read as lightning. Records with a date outside their year, a perimeter centroid for coordinates, or a carryover note are dropped: 24,222 starts remain.
- **Frozen.** `splits/ignition_test_v1.json`: a seeded 15 % of 1-degree blocks, every block a fire test patch touches, and all of 2025. 159 of 946 blocks and 6,439 starts.
- **Draw.** 1,500 development starts, seeded, which leaves 17,783 unused. Earth Engine time is the limit, not data.
- **Controls.** Five per start, same day and same 0.1-degree ERA5-Land cell, at least 2 km from any NFDB fire of any cause within 14 days. Same-cell controls can share a stand's fuel with their start, so this design understates what fuel can explain.
- **Chips.** 128 x 128 px at 20 m (2.56 km), with the composite ending the day before. The filter stage then drops controls on non-fuel or ground burned before D.
- **Known limit.** Controls hold weather fixed, not strike density (A-28).

**Stage C sidecars and R0 scoring (added 2026-11-03, before any score)**
- **Weather is shared by construction.** The draw's 0.1-degree cells are `floor(lon / 0.1)`, so their edges sit on multiples of 0.1 degree. ERA5-Land's pixels are centred on those grid points, so their edges are 0.05 degree off ours, and a "same-cell" control can sit in the neighbouring ERA5-Land pixel. So each start's weather is fetched once (13:00 LDT, lags 1, 2, 3 and 7 days before D, every variant) and written unchanged for its controls, marked `shared_from`. The matched design now holds weather fixed exactly, and it costs 1,499 fetches instead of 8,994. Stations are not built for Stage C: no Stage C experiment uses them.
- **Leaf state.** Built the same way as the fire patches (`greenup.leaf_on`). CWFIS green-up is held for 2020-2023 only, so 2017-2019 and 2024 points use the 2020-2023 climatology for their calendar day.
- **Fuel.** SCANFI v2 from the step before the start's year (`pre_fire`: 2015 for 2017-2020, 2020 for 2021-2024), converted by `fuel_tree`. The operational arm uses the CWFIS layer before the start: 2014b for 2017-2019, and 2019 with burn scars for 2020-2024.
- **Filter, the same for starts and controls.** The 5 x 5 px (100 m) middle of the chip must be mostly burnable by that SCANFI step, with none of it burned before D. Starts whose coordinates have fewer than 3 decimals are dropped, because ~1 km is too coarse to say what fuel the start burned in. That is 44 of the 1,499 drawn. A set keeps its start and its surviving controls, and goes if either is gone. The old filter applied only to controls and read the latest SCANFI file present, which could post-date the start.
- **Scoring (E-44).**
  - **Score.** Within a matched set only fuel and leaf state can differ. So R0's within-set score is Beverly & Wotton (2007) P(sustained flaming) for the fuel category at the chip's centre (majority of the 5 x 5 px window), with the shared FFMC, DMC, ISI, FWI and RH.
  - **Metric.** The matched-set AUC: each start against its own controls, ties counted 0.5. The CI comes from a bootstrap over 1-degree blocks. The pooled AUC is reported beside it.
  - **Design check.** A weather-only score must give a matched-set AUC of exactly 0.5.
  - **Coordinate bias.** NFDB coordinates are reported, often rounded, while controls are exact. A start's fuel is therefore read with more position error than a control's, which pulls the AUC towards 0.5.
  - **First pass, 2021-2024 only (decided before any score).** Their SCANFI step (2020) is held locally, at 0.8 s a chip. The 2015 step that 2017-2020 points need streams from NRCan at about 160 s a chip, about 14 h for ~3,700 chips; holding it locally takes 33 GB on a disk with 63 GB free. So E-44's first score covers the 2021-2024 sets. 2017-2020 is added, and the score rerun on all years, once 2015 is held. The CWFIS arm is scored on the same sets, so the two fuel arms stay paired. *Done 2026-11-04:* the 2015 step was streamed (3,636 chips, 12 failed reads retried), and E-44 was rescored on all years (`runs/20261104-0330_ignition_r0`); the 2021-2024 run is kept beside it.

**FMC and LFMC.** The CWFIS folder `downloads/cffdrs/` serves `fmc_current.tif`: today's FBP estimate, plus the same grid on the WCS from 2024. It is computed, so it can't be a label (rule 3) or test G1. It does serve E-56's outstanding FMC comparison.

## A-47: The LFMC retrievals (P6f, E-29, E-64)

**Assumption (2026-11-03, written before any fit or score).** James approved the plan on 2026-11-03: the simulation-trained retrieval of brief Phases 1-4, compared with LFMC from Sentinel-2's bands and with FBP's equation, while CWFIS is asked about field LFMC. These are the choices the code makes; none has been reviewed yet.

**Forward model (`src/safari_bands/forward.py`, `scripts/simulate_lfmc.py`)**
- **Models.** PROSPECT-D leaf, 4SAIL canopy (`prosail` 2.0.5), 1 nm, 400-2500 nm, bidirectional reflectance factor. 4SAIL is a turbid medium for every fuel, conifer stands included; a discontinuous-canopy model can replace it behind `CanopyModel`. PROSPECT is a broadleaf model, and needles are approximated by a high N. PROSPECT-PRO isn't in the package (A-7), so dry matter is one Cm.
- **No independent reference check yet.** The brief's Phase 1 'done when' asks that spectra reproduce a reference implementation. Only physical-behaviour tests exist (`tests/test_forward.py`): more water darkens SWIR, chlorophyll darkens red, LAI brightens NIR. A comparison with ARTMO or the R `prospect` package is still owed.
- **Priors (`config/priors/lfmc_v1.yaml`).** Uniform and wide, by fuel group (conifer, deciduous), not by fuel type and season. LFMC and Cm are sampled and Cw derived, so LFMC runs 60-250 % (conifer) and 70-300 % (deciduous). Sun zenith 25-65 degrees. 32,768 Sobol points per group, seed 20261103.
- **Background.** `prosail`'s dry/wet soil mixture only. Moss, lichen, litter and snow wait for a spectral library, which matters for black spruce and lichen woodland.
- **Sensor.** Gaussian responses of `sentinel2_p6_12band`. Noise is the placeholder instrument model (A-37) plus an atmospheric-correction residual of 0.005 + 5 % of reflectance, one seeded draw. The noise-free copy is kept (rule 6).

**Globe-LFMC pairing (`Fire_Risk_Model/scripts/python/pair_globe_lfmc.py`)**
- **Records.** 2017 onward, the six species of A-23. 46 records flagged 'isolated' and one below 30 % (not live foliage) were dropped: 2,837 records at 43 sites (site = name and coordinates; A-23's count of 83 used another key). No two samples shared a site, species and date, so nothing was averaged.
- **Frozen.** A seeded 15 % of sites (6), `data/reference/lfmc_test_sites_v1.json`: 527 records, all jack pine, red pine, spruce and fir, no aspen. They are paired and packed (`test.npz`) but never leave this machine; P10 reads them once.
- **Pairing.** S2_SR_HARMONIZED within +/- 5 days, a 30 m buffer, SCL vegetation or bare only, at least half the buffer clear, the nearest date wins. 2,098 of 2,837 records paired, median 2 days apart. Development: 1,739 records at 37 sites. Black spruce has 16, so no claim is made for C-2 alone.

**Retrievals (`Fire_Risk_FW/scripts/run_lfmc.py`)**
- **Of record.** The simulation-trained retrieval E-64 tests is a GP with an ARD kernel, fit on 4,096 noisy simulations of the record's fuel group. An MLP ensemble on all 32,768 is reported beside it. Band sets: all ten 10/20 m bands, without B12 (E-29), and VNIR only.
- **Empirical.** NDMI, MSI and NMDI with a quadratic calibration, and a GP on the ten bands, out of fold over 5 site-grouped folds per fuel group. 'Best' is chosen inside each outer fold by 4 inner site-grouped folds, so the selection never sees what it is scored on (rule 5).
- **FBP's equation and the 120 % ceiling.** FBP's FMC comes from latitude, longitude, elevation and date, and runs about 85-120 %. Measured jack pine LFMC reaches about 220 %, so the equation will miss high values by construction. That is part of what E-64(a) measures. FBP also rejects a supplied FMC above 120 % (`resolve_fmc`), so a measured value cannot enter FBP unchanged. How to map LFMC onto FBP's FMC is a question for the E-16 step, not settled here.

## A-48: Stage C learned rungs (E-45)

**Assumption (2026-11-04, written before any fit).** E-45 asks whether imagery adds to E-44's R0 on the same matched sets. These are the choices the code makes. James has not reviewed them yet; the sweep waits for that.

**Pack (`Fire_Risk_Model/src/data/pack_ignition.py`, `scripts/python/pack_ignition_v1.py`)**
- **One 128 x 128 tile per kept point**, in the v2 layout, so the Stage A network reads it unchanged. The label is 1 (start) or 0 (control) on the 5 x 5 px centre that R0 and the filter read, and ignore elsewhere. `/set` and `/is_start` name the matched set.
- **Development only.** The ignition freeze kept test blocks and 2025 out of the draw, and the script refuses a frozen point. Folds come from `groups.json`: matched sets joined by the start's 1-degree block, the R0 bootstrap unit.
- **CWFIS 2014b in 2019 codes.** The network reads one code space, so 2017-2019 points get their 2014b codes translated. Where 2019 has no exact twin, the Beverly & Wotton category decides: C-6 becomes C-5 (both FC5), and 2014b's M-1, M-2, M-3 and M-4 become M-1/2 C50 (all FC6). Slash becomes the slash code, and wetland becomes unknown. A test checks every 2014b code keeps its category under both leaf states. FBP spread would differ for C-6 and M-3/M-4; ignition does not.
- **No terrain, station or elevation for points.** Slope and aspect are 0, station columns are NaN, and FMC on D is computed without elevation. None of these enters P(sustained flaming).
- **Parity.** R0 computed through the pack and `run_ignition.py` equals `eval_ignition_r0.py` to 5e-5 on the points checked (float32). R0's point score is P(sustained flaming) at the window's most common fuel code, the evaluator's rule; the learned rungs score the mean logit over the centre.

**Runner (`Fire_Risk_FW/scripts/run_ignition.py`, `scripts/shell/sweep_ignition.sh`)**
- **Loss: conditional logistic over each matched set**, -log softmax(set scores)[start]. This is the standard estimator for a matched case-control design. Inside a set the weather is shared (A-46), so the per-patch danger term cancels and only fuel, leaf state and imagery can be learned. `--loss bce` is the unconditional check.
- **R2 starts as R0 for this process.** Its logit starts as logit P(sustained flaming), not as FBP intensity as in Stage A.
- **Selection inside training (rule 5).** A seeded 15 % of the training groups picks the best epoch by matched-set AUC. The held-out fold is scored once, at that epoch.
- **Configurations.** r0_scanfi, r0_cwfis, r1, r2, r2_cwfis, r2_leaf_ablated (green-up), r4 and r4_shuffled, over 5 folds x 3 seeds, paired by fold and seed. R0 runs at seed 0 only.
- **Not yet runnable.** The replace form of the fuel slot needs eco sidecars for the points, from the final eco_v3 model. Canopy closure acts on ignition only through in-stand moisture, which waits for Q26.
- **Rule 6 is not met yet.** Neither this runner nor `run_slots.py` (the Stage A slot sweeps) applies the sensor noise model, so their imagery rungs are noise-free. They answer whether imagery carries the signal at all. Any band claim drawn from them needs a noisy rerun. Whether to add noise before the first ignition sweep is a decision for James (the P9b plan).

**Decided (James, 2026-11-05, before any fit).**
- **Loss:** conditional logistic over each matched set, as above. BCE stays a side check only.
- **R2's start:** logit P(sustained flaming).
- **Best epoch:** chosen on the seeded 15 % inner split of the training groups, as above.
  - James asked whether it should be chosen on the test fold instead. It is not, and the reason is recorded here. Choosing the epoch on the fold it is then scored on reports the best of several looks at the answer, which flatters every rung, most of all the noisy ones (r4 against r4_shuffled). Rule 5 and CLAUDE.md forbid it ("do selection inside training folds"), and a change would need James to relax the rule explicitly. James confirmed the inner split the same day.
- **Noise:** none for now (option a). Every E-45 imagery result is labelled noise-free, and a band claim drawn from it needs a noisy rerun (rule 6).
- **Predictions registered before any fit (E-45):**
  1. r4 beats r4_shuffled, with the paired CI above 0.
  2. r2 is within ±0.01 of r0 (learning on fuel and slots barely moves a fuel-only floor).
  3. r2_leaf_ablated is within ±0.005 of r2. Leaf state moves P only for grass, and under SCANFI fuel no point is on grass.
- **Pack:** rebuilt 2026-11-05 at Model `a5d6f49`. It is identical to the 11-04 build except the 24 lagged-weather columns (A-50) and the commit. Bundled as `ignition_v1_pack`.

## A-49: P12 is decided by James from options; equal head weights; how the two searches merge

**Decision (James, 2026-11-05, before any P12 band, architecture or hardware result).** It amends A-29 and A-41.

- **Every P12 decision is a table of options, not a single pick.** This holds for bands and indices, for architecture and for hardware. Each option shows its score and margin against the best (paired, with its SE), cost, pros and cons. The A-29/A-41 rules still rank the options and mark the one they would pick, but James chooses. The deliverable `docs/results/cubesat_decision.md` has the three option tables and the choice made.
- **The four structure heads weigh equally:** percent conifer, closure, height and fuel family, each 1/4. This is eco_v3's `combined` selector, so the S2 searches already ran on it. It replaces A-29's weighting by each slot's CFFDRS value, which is near zero or unmeasured for every structure slot (E-36, E-37 AT RISK; E-35 pending; E-39 blocked on Q26).
- **Other weightings are compared, not chosen.** `scripts/compare_head_weights.py` re-scores eco_v3's five searched paths (equal weights and one per head) under the six schemes in its `SCHEMES` table:
  - equal;
  - regression heads only;
  - fuel type first (1/2);
  - percent conifer first (1/2);
  - canopy first (closure and height, 1/3 each);
  - maximin (the worst head's skill as a share of its all-band skill).
  The schemes were written before the script's first output. **Changed after the first output:** the tie test moved from one SE of the mean over folds to one SE of the paired difference (same fold and seed). The first form was dominated by fold-to-fold difficulty. No equal-search verdict changed: it was tied under the same five schemes both ways.
  - **Limit:** only the five searched paths are ranked. A search under another scheme could find a set none of them holds, so a non-equal scheme's best is a lower bound.
- **Ties are paired.** "Within one SE of the best" means the paired difference to the best is at most one SE of that difference, SE over the 5 outer folds, with seeds averaged within a fold. Seeds share their blocks, so they are not independent.
- **How the two searches merge.**
  - Sentinel-2 (eco_v3) decides the VNIR bands and whether SWIR is in.
  - AVIRIS-NG (hs_v4 on SCANFI, checked on lidar in `P6/p6a_external_labels_v2`) decides the SWIR centres and widths.
  - Sentinel-2 cannot place SWIR, and AVIRIS-NG covers too little of the land to rank VNIR against Sentinel-2's 904 tiles.
- **Stability clause (Q38, James 2026-11-05: option 1).** It replaces A-29's "4 of 6 folds" per band.
  - At each k, the consensus set takes the k spectral regions chosen most often across the 15 searches, with the most-chosen band within each region. Sentinel-2 regions: blue, green, red, red edge, NIR, SWIR1, SWIR2. AVIRIS-NG regions: the A-40 windows.
  - A region counts as stable when it is in at least 10 of 15 searches (two-thirds, as 4 of 6 was). A consensus set whose k-th region falls short is still listed, with the shortfall under "cons".
  - That exact set is re-scored on the same outer folds (`run_eco_arch.py --sizes 8x2`, 5 folds × 3 seeds), so the option table carries its own measured score and paired margin, not an inherited one.
  - Each search's best set stays in the table beside the consensus set, with its per-band counts, so the reader sees both.
  - **Implementation, fixed 2026-11-05 before any re-score** (`scripts/make_band_options.py`, `band_options.consensus`):
    - The unit is a region **slot**. A region's n-th slot is supported by the searches whose set holds at least n bands in that region. The k best-supported slots form the set (ties: lower n, then region order). Each region takes its most-chosen bands.
    - Sentinel-2 regions come from the band roles in `config/bands`. The three red-edge bands are one region, B8 and B8A are NIR, and SWIR1 and SWIR2 stay apart.
    - AVIRIS-NG SWIR uses 50 nm bins, not the A-40 role windows, which leave out 1000-1550 and 1750-2080 nm where searched bands land.
    - The consensus is not forced to nest across k; each k's set is re-scored as a fixed set.
    - Sentinel-2 sets are re-scored with `run_eco_arch.py` at 8x2, on eco_v3's folds, seeds and hyperparameters. AVIRIS-NG sets are re-scored as fixed references through `sweep_hs.sh ARMS=references` with `configs/noise/p12_consensus_grid.json`, which also holds the config_c/VNIR, config_a and config_c anchors.
    - Ties in the option table are paired (as above). The search-procedure rows stay in the table, labelled as such.
  - **First counting (docs/results/P12/p12_bands):**
    - Sentinel-2 consensus sets are stable at k = 1 (B12) and k = 5 (B4, B5, B8A, B11, B12), and reach 6-9 of 15 at the other k.
    - No AVIRIS-NG SWIR set is stable (4-8 of 15).

**First reading (2026-11-05, `docs/results/P12/p12_weights/`).** All on eco_v3's searched sets, raw + indices, with placeholder noise.
- **Under five of six schemes, the equal-weight search's best set is tied with the overall best.** The overall best is the percent-conifer search's 8-band set under every scheme except "fuel type first", where it is the equal-weight search's own.
- **Only maximin separates them:** the percent-conifer search's 8-band set leads by 0.009 ± 0.009 (borderline).
- **The best sets are 7–8 bands under every scheme.** Under equal weights, the equal-weight search's k = 7 set is tied with the best. Its k = 5 and 6 sets are about 0.008 below (about two paired SEs), and its k = 4 set 0.0115 ± 0.0007 below.
- **The weighting barely moves the choice.**

## A-50: Weather age (E-20): the lagged-weather pack and score-at-lag

**Assumption (2026-11-05; James asked for the E-20 pack to be rebuilt).**

- **No new ERA5 pass was needed.** Each patch's `_fwi_v2.json` already held the 13:00 weather (wind, direction, temperature, RH, rain) at lags 1, 2, 3 and 7. The v2 pack had kept only lag 1's.
- **Pack `Fire_Risk_Model/data/stage2_fire_cffdrs_v2_lags`.** It adds 24 columns `<var>_lag<k>`, appended after the original 62, so older packs still read by name.
  - Every other dataset is byte-identical to `stage2_fire_cffdrs_v2`, checked on train and val.
  - Lag 1 equals the original D-1 columns, and the new columns are 100 % finite.
  - The test split is rebuilt as before and stays unread until P10.
- **What P7's r2_lag7 measured.** It aged the codes only: FFMC to FWI were 7 days old, but wind and RH were from D-1. E-20's P7 number (-0.024 within) is therefore the cost of stale codes with fresh wind, not of a stale product.
- **The design now:**
  - `lag_weather: true` in a configuration reads wind, direction and RH at the codes' lag.
  - `run_slots.py --score-lags 1,2,3,7` scores one trained model with all its weather k days old, on the same patches at every lag.
  - `r2_age7` trains on weather that is all 7 days old, the "trained for staleness" design.
  - R0 at each lag gives the physics-only decay.
  - FMC stays at D, since it depends only on the date, which a stale product still knows.
- **Which ages matter for SAFARI.** From the end of a belt pass to the next ÉTS contact is a median 7.5 h and at most 10.6 h (A-29). So an uplinked product is 1–2 days old; lags 3 and 7 bound the worst case. Under A-41 weather-dependent products run on the ground, so E-20 bounds that choice rather than sizing an onboard product.
- **Not rebuilt:** the 2024–2025 cohort pack, which E-20 does not use. The ignition pack picks up the columns when it is rebuilt after the commit (A-48).
- **Provenance.** The pack's `git_commit` names the Model commit before this change. Like the ignition pack, it must be rebuilt (about 7 min) after the code is committed, then bundled. Done 2026-11-05: rebuilt at Model `a5d6f49`, identical to the earlier build except `git_commit`, and bundled as `stage2_fire_cffdrs_v2_lags`.

## A-51: P6f-v2, fixing the LFMC forward model: reference check, then fold-wise narrowed priors (E-65)

**Decision (James, 2026-11-05: "try and fix the forward model", option a of PLAN_NEXT section 3, steps 1-2). Written before any v2 result.**

**Step 1, the reference check A-47 owed: done** (`docs/results/P6/p6f_reference`).
- PROSPECT-D + 4SAIL as we run them agree with Féret's R `prospect` 2.0.1 and `prosail` 3.2.0 to 5e-15 once both use the same leaf-angle classes, on 128 cases from the `lfmc_v1` priors. R's current PROSPECT coefficients are the same as ours.
- The one structural difference is the leaf-angle binning: 13 classes in the original 4SAIL and R, 18 equal ones in Python `prosail`. It is at most 0.1 of the atmospheric-residual sigma and about 0.3 LFMC points through B11. It is kept, and recorded.
- So the implementation is not the cause of E-64's +31 bias. Phase 1's reference criterion is met for PROSPECT-D + 4SAIL.

**Step 2, narrowed priors, inside the folds (`Fire_Risk_FW scripts/run_lfmc.py`).**
- **Why inside the folds.** Measured conifer LFMC sits at 80-149 % (1st-99th percentile), while `lfmc_v1` samples 60-250 %. Setting a new prior from the records the retrieval is scored on would tune it on its own answers (rule 5). So in each outer site fold (the folds the empirical arms already use), the prior comes only from that fold's training records.
- **Stratum** per record: species x season where the training fold holds at least 50 records of that cell, else fuel group x season, else fuel group.
  - Seasons: spring is Apr-Jun (day 91-181, the conifer dip); summer is Jul-Sep; anything else is "other".
  - In practice jack and red pine get their own spring and summer strata. Fir, the spruces and black spruce pool into conifer by season, and aspen gets deciduous by season where there are enough records.
- **Prior:** the existing `lfmc_v1` simulation pool, cut to the stratum's training LFMC range [1st, 99th percentile]. Each stratum keeps 6,000-12,000 of 32,768. The GP is fit on 4,096 of them, as in v1. Only the LFMC range comes from Globe-LFMC; no spectrum and no other parameter does.
  - Cm, LAI and the backgrounds keep their v1 ranges. Nothing measured says how they move by season at these sites.
- **Arms added:** `sim_gp_fold_all10` and `sim_gp_fold_no_b12` (E-29 under the narrowed prior). Every v1 arm stays in the same run and seed, with an unchanged generator, so the comparison is paired.
- **The control that matters:** `prior_mean_fold`, the training stratum's mean LFMC, which carries no spectral information. A narrowed prior pulls predictions toward the middle of the range, which by itself shrinks bias and RMSE. Only beating this control shows the spectra carry LFMC.
- **No new simulation or transfer.** The cluster's `lfmc_v1` bundle (`s2_pack.npz`, `dev.npz`) is reused. The frozen LFMC test sites stay unread until P10.
- **Not in step 2:** moss and lichen backgrounds, and a discontinuous canopy (steps 3-4). They are decided after E-65.

## A-52: Dragonfly's published bands and product line (2026-11-06)

**Recorded (James, 2026-11-06, from DFA's product list and band tables).** The vendor catalogue is in `config/vendors/dragonfly.yaml`, verbatim. That file is a record, not a band set, so it sits outside `validate`'s rule-7 check.

- **Product line.** Every family is TRL-9:
  - Gecko (<1U): snapshot only, swath 80 or 160 km at 500 km.
  - Mantis (<1U): snapshot; MS 6 bands, 400-1000 nm; HS 96 bands, 470-900 nm; SWIR 4 bands, 1000-1750 nm.
  - Chameleon (<3U): the same modes as Mantis, with MS at 11 bands, 400-1000 nm.
  - Caiman (<3U): snapshot, MS 11 bands, 400-1000 nm.
- **Mantis MS standard bands:** blue 480/69, green 545/70, red 660/60, pan 625/350, NIR1 780/20, NIR2 900/20. DFA builds filter blocks in-house, so alternative bands can be ordered.
- **Mantis HS:** its 96 bands can be selected in orbit for each imaging session.
- **Mantis SWIR:** at most 4 of 12 standard filters, L1 1059/67 to L12 1702/87.
- **Rule 7 against the standard filters** (checked in code):
  - Forbidden at the FWHM extent: pan (crosses O2-A at 755-772), NIR1 (770-790 nm, 2 nm into O2-A) and L5 1348/64 (water vapour 1330-1490).
  - Skirt warnings only: L3, L4 and L12.
- **The standard MS block lacks the bands the searches choose.** It has no red edge (705 or 740) and no narrow NIR (865). Red edge is in every best Sentinel-2 set and leads percent conifer (E-62, eco_v3). `sensor_mantis_vnir6` (490, 560, 665, 705, 740, 865) stays the custom block to ask DFA for.
- **SWIR filters near 1000 nm:** L1 and L2 (1025-1093 nm) sit near the dichroic crossover A-20 places at about 1000 nm, so their throughput there is unknown.
- **What this corrects:**
  - The spreadsheet's "band centres not published" notes, and its 400-900 nm range for Mantis and Chameleon MS (DFA states 400-1000).
  - Its "roadmap" label for Mantis SWIR, with 14.8 m GSD and an 18 km swath. A-18 and A-20 (confirmed) make Mantis SWIR a mode of the same head, with the same 32 m GSD and 32 km swath as MS, imaging at the same time.
  - The spreadsheet itself is James's and is left unedited.
- **Still unknown (Q40):**
  - the Chameleon and Caiman MS band centres;
  - whether Chameleon SWIR uses the Mantis filter catalogue;
  - the GSD and swath of the Chameleon and Caiman variants;
  - per-band SNR.

- **Mantis datasheet (James, 2026-11-06), in `config/vendors/dragonfly.yaml`:**
  - RGB snapshot: 16 m GSD, 8 or 10 bit.
  - MS pushbroom: 16 m pan and 32 m MS, 10 or 12 bit.
  - HS pushbroom: 32 m (the sheet's GSD cell spans MS and HS), 8 or 10 bit.
  - Every mode: 32 km swath at 500 km, under 0.5 kg, 1U (65 x 90 x 107 mm), under 6 W imaging and under 4 W readout, 5 V, operating 10-30 C, TRL 9.
  - No SNR, and no SWIR column, so radiometry stays the placeholder model (A-37).
- **E-66 approved (James, 2026-11-06)** without Chameleon and Caiman. The standard MS block is scored as published (Q39).
  - The grid `config/grids/p12_sensors.yaml` takes references from the vendor catalogue and records the exception.
  - The SWIR arms search DFA's 10 usable filters: L5 fails rule 7, and L12 (1658-1745 nm) runs past standard InGaAs's 1700 nm (A-19).
  - The HS rows use 81 surface channels at 5 nm, 475-895 nm, with the O2-A channels dropped (A-18).

## A-53: E-37's replace form, crown base height from the imagery height estimate (2026-11-10)

**PLACEHOLDER.** No measured height-to-CBH ratio is held (the reason A-45's note left this form unbuilt). The rule makes the imagery move CBH only through stand height, and leaves FBP's default where the estimate agrees with the inventory's typical stand:

- **Rule:** CBH = CBH_default(fuel) × h_eco / h_ref(fuel), the ratio bounded to [0.25, 4]. `h_eco` is the ecology estimator's height (eco_fire sidecars, E-35). It is implemented in `Fire_Risk_FW/src/fire_risk_fw/fbp_torch.py` (`cbh_from_height`).
- **h_ref** is the median SCANFI v2 height of that fuel's pixels in the development pack (`stage2_fire_cffdrs_v2/train.h5`, computed 2026-11-10). SCANFI is the inventory, not a label, and the frozen test is not read.

  | Fuel | C-1 | C-2 | C-3 | C-4 | C-5 | C-7 | M-1 | M-2 |
  |---|---|---|---|---|---|---|---|---|
  | h_ref (m) | 6 | 9 | 12 | 7 | 18 | 7 | 10 | 9 |
  | ST-X-3 CBH (m) | 2 | 3 | 8 | 4 | 18 | 10 | 6 | 6 |

  C-5 rests on 654 pixels.
- **Fuels kept at the default** whatever the height:
  - C-6 and M-3/M-4, which have no pixels in the pack;
  - fuels with no crown term.
- **Why bounded:** a zero or noisy height would otherwise set CBH to 0, which makes every fire a crown fire. The bounds are placeholders too.
- **The residual** sees the estimated height in place of SCANFI's, as for the other replaced slots.
- **Configs:** `r3_cbh_replace` and `r3_cbh_replace_shuffled`. The shuffled twin permutes the sidecars across the batch (run_slots).
- **What would replace it:** a measured CBH/height relationship for Canadian fuel types, for example from the ABoVE lidar or a provincial inventory.

## A-54: SCANFI v1.2 (2020) in the v2 sidecar layout, for E-33's version effect (2026-11-10)

**v1.2 is hosted beside v2** at `ftp.maps.canada.ca/pub/nrcan_rncan/Forests_Foret/SCANFI/v1/`, on the same grid (NAD83 Canada Lambert, 30 m, 256-pixel tiles, 255 nodata). It is streamed per patch by `/vsicurl/` like v2, and nothing is downloaded whole. The adapter is `Fire_Risk_Model/src/data/scanfi_v1.py`, the fetch is `scripts/python/fetch_scanfi_v1.py`, and the output is `*_scanfi_v1_2020.npy` (never the legacy or a v2 file).

| What | v1.2 | Mapped to the v2 layout as |
|---|---|---|
| Species | each species' **share of crown cover** (%) | share × closure, the v2 spsCC quantity. The CFS tree reads only shares of the species total, so this is exact for the tree; percent conifer (spsCC ÷ closure) recovers the v1 share |
| Broadleaf | one layer, `prcB` | the Poplar channel (v2's `broadleaf`) |
| Other conifers | Douglas-fir, lodgepole, ponderosa, `prcC_other` | summed into OtherCon, like v2's four rare-conifer layers |
| Age (TSD) | **none** | channel 1 = 0. Neither the tree nor the R0 evaluator reads it |
| Land cover, closure, height, biomass | same classes and units | the v2 normalisation |

The evaluator scores the variant `scanfi_v1_tree_2020` wherever the sidecar exists.

**Smoke check (2 patches at one site):** fuel codes agree with v2 2020 on 36 % of pixels, and mean closure is 0.43 in v1 against 0.50 in v2. A large version effect is plausible; E-33 measures it.

**Also found (2026-11-10): SCANFI v3, released 2026-05-28, sits in `.../SCANFI/v3/`.**
- It is **annual, 1985–2025** (41 years).
- It carries land cover plus fractional cover:
  - treed coniferous and treed broadleaf;
  - non-treed burn scars, herbaceous, lichen, low shrubs, tall shrubs, rock, soil and water.
- It has **no species, closure or height**, so it cannot feed the CFS tree alone.
- It could give every fire a fire-year-minus-one conifer/broadleaf/lichen map. That bears on E-21 (staleness), the C-1 lichen background and the fuel/non-fuel split (A-31).
- Not used yet (Q41).

## A-55: E-46 answered: both tracks, Mantis first, SWIR2 kept to price it (James, 2026-11-10)

**James's answer to E-46 (A-49's band choice):**
- **Carry both tracks.**
  - The general track: the Sentinel-2 consensus sets k = 5 and k = 8, the sensor-agnostic spectral requirement.
  - The Mantis track: the standard or custom VNIR block, with or without DFA SWIR filters L4, L6, L9 and L11.
- **If only one can be carried, it is Mantis.**
- **SWIR2 (2190 nm, extended InGaAs) stays in the analysis "just to see the potential benefit."** It is not a requirement. No Mantis mode carries it.
- **Clarified 2026-11-11 (James):** SWIR2 will most likely not be available on the CubeSat, so it is **not part of any Mantis run**. It stays in the other runs (the general Sentinel-2 track) to show how it affects performance.

**What follows:**
- **E-68** prices SWIR2 on the general track only: k = 5 and k = 8 with and without B12, at every model size.
- **E-47:** the size ladders already cover both tracks (stand-in, stand-in + B11, k = 5, k = 8). The model choice is read per track.
- **E-48:** both the chosen Mantis model and the chosen general model are converted for the boards.
- **P12's options table** lists both tracks side by side, each with its SWIR2 increment (A-49: options with pros and cons; cost never chooses).

## A-56: The legacy band, axis and index sweeps re-run on the v2 pack (James, 2026-11-10)

**Why.** The legacy sweeps ran on the v1 pack, whose 30-June composites could include post-fire scenes (E-54). James approved the re-run on 2026-11-10.

**Re-run on v2, through the same `sweep_bands.py` and wrappers:**
- E-1 to E-7 (band arms, leave-one-out, stability, GSD);
- E-10 (negative control);
- E-11 and E-12 (index families);
- E-26 (within-fire burn pattern);
- E-28 (co-registration shift).

**What changes for a v2 pack** (`Fire_Risk_FW/src/fire_risk_fw/data.py`, detected from `pack_version`):

| Element | v2 handling |
|---|---|
| Pool | `train.h5` + `val.h5` together; `test.h5` stays unopened |
| Label | `/label` (NBAC burned on or after D, 255 ignore) and `/valid` become the v1 `/mask`, with ignore −1. The label maps to `nbac`, so the circularity guard still applies |
| Folds | the slot sweeps' folds: whole freeze groups, `group_folds(..., seed 0)`, 5 folds. All 194 development patches carry R2's scalars, so a band fold holds exactly the ground of the slot fold with the same index |
| Scalars | none; a fusion arm is refused |
| Run names | tagged `_v2` on scratch, never mixed with v1 |

Bands are reflectance in both packs, in the same order.

**Closed rather than re-run:** E-13 (weather representation), E-14 (fusion architecture) and E-15 (imagery against the FBP formula), with the new register state CLOSED (closed without a valid result). The v2 pack carries none of E-13's 91-day history features, and the CFFDRS ladder answers each question in its own terms:
- R1 against R2;
- R4 against R2;
- the weather-age experiment E-20.

None of the three has a valid v1 result: E-13 and E-14 never ran on the NBAC pack, and E-15 ran on the dNBR one.

**E-19** (latitude-banded weather) becomes one R2 configuration, `r2_daylat`. It uses latitude-correct day length in DMC and BUI (the `c2_daylat` variant; E-50 measured it at R0), paired with `r2`. DC and FWI keep the 46° N table, because the pack carries `c2_daylat` for DMC and BUI only.

**E-27** (cost per input channel) is an hls4ml memory prediction, not training. P12's conversion check (E-48) has largely superseded it, so it is not part of this re-run.

## A-57: The VIIRS thermal control reads the archived VNP14A1 product (2026-11-11)

**What was wrong.** `labels.thermal_label_for_bbox` read `NASA/LANCE/NOAA20_VIIRS/C2`, LANCE's near-real-time collection. Its archive starts on 2023-10-08 (measured in Earth Engine), after every development fire season. The control therefore read "no fire" for nearly every fire: 6 of 99 were detected. The `n_granules` field that looked like evidence was hard-coded to null.

**What it reads now:** `NASA/VIIRS/002/VNP14A1`, the archived daily VIIRS active-fire grid (1 km, 2012 on).
- **Detection:** FireMask ≥ 7 (low-, nominal- or high-confidence fire) at any date in 1 April – 31 October of the patch year, reduced at 1 km.
- **Recorded:** the granule count and the collection name.
- **Refused:** a season before the archive starts, rather than labelled 0.
- **Spectral independence:** the detection is thermal (4 and 11 µm); reflectance enters the VIIRS algorithm only in its false-alarm tests.

**Rebuilt 2026-11-11 for all 292 patches:**

| Scene | Detected |
|---|---|
| Fire | 99 of 99 |
| Confuser | 7 of 108 (another fire inside the patch that season) |
| Cloud | 2 of 22 |
| Bare, unburned, water | 0 |

The old sidecars fed no result, so they were overwritten. How the label enters a pack is Q43.

## A-58: The CFS 2019–2023 FMC grids are issued FBP FMC, a reference only (2026-11-22)

**Status: noted, to be continued.** Checked 2026-11-17; nothing uses these grids yet.

**The data.** `Fire_Risk_Model/data/FMC/forJames/` arrived 2026-11-16. It holds 1,825 daily `fmcYYYYMMDD.tif` files from 2019-01-01 to 2023-12-31 (2019-08-01 is missing), on a 2 km grid in EPSG:3978. It is the CWFIS operational FMC grid for the development years.

**What the check found.**
- **The values are the FBP equation.** Positive values are FBP eqs. 6–8 of |day − D0|: 98 % of 600 sampled fuel cells match to 0.01 all season (the minimum value is 85). The grid carries no stand information.
- **The negatives are codes.** From 2020 they are the CWFIS codes: −101 non-fuel, −102 water and −106. 2019 uses −118 to −121, not yet decoded.
- **Valid cells follow the fire-weather season.** In 2021 the first valid day of year is p5 83, median 121 and p95 161.

**What it is not.** It is a CFFDRS output, so rule 3 bars it as a label. It does not unblock E-16, Q14 or a measured-FMC arm. Every value read from it is labelled Issued (CWFIS).

**Uses to pick up later (reference only):**
1. **FMC on the development years.** Extend E-56's comparison of ours and issued FMC (rho 0.99 on 2024) to the 2019–2023 development patches.
2. **Issued season start-up.** The first valid day per cell is CWFIS's operational start-up. It is a reference for E-51 and E-18, which so far used reconstructed start-up only.
3. **Issued non-fuel and water mask.** Cross-check our fuel inventories against it.

All three are local CPU work with no training. The 2019 codes need decoding first. Q30 part 2 is answered for FMC by this delivery.
