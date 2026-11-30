"""What each phase of the CFFDRS-mirror plan ran, and what it concluded.

The register (experiments.py) says what each experiment WILL test; this says
what each PHASE actually did. scripts/make_phase_docs.py renders it, one
visual sheet per phase, into the phase's results folder.

Three kinds of entry, kept apart on purpose:

    experiment   a registered experiment (E-n). Its hypothesis, independent
                 and dependent variables come from the register, verbatim:
                 nothing here restates them, so the sheet cannot drift from
                 what was registered.
    control      a comparison run to interpret an experiment (a resolution
                 control, a land mask). No hypothesis was registered for it,
                 and the sheet says so rather than writing one after the fact.
    check        a verification with a pass criterion (a port against its
                 reference, a split against its rule).
    measurement  a fact the plan needed (a date, a coverage, a leak), with a
                 question and no hypothesis.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from safari_bands.experiments import by_id

#: Verdicts, with what each means. A verdict is a statement about the
#: hypothesis or criterion, never about whether the result was welcome.
VERDICTS: dict[str, str] = {
    "SUPPORTED": "the registered prediction held",
    "REFUTED": "the registered prediction failed",
    "MIXED": "part of the registered prediction held and part failed",
    "PARTIAL": "the part of the registered prediction that could run held; the rest has not run",
    "AT RISK": "the half that could run removes what the prediction needs",
    "PASS": "the check met its criterion",
    "FIXED": "the check failed, the cause was fixed, and it now passes",
    "MEASURED": "no hypothesis: a measurement or control, reported as found",
    "PENDING": "not yet run",
}

KINDS = ("experiment", "control", "check", "measurement")


@dataclass(frozen=True)
class Entry:
    ref: str
    kind: str
    verdict: str
    result: str
    conclusion: str
    #: For controls, checks and measurements only; experiments read the
    #: register. ``question`` is the pass criterion for a check.
    title: str = ""
    question: str = ""
    independent: str = ""
    dependent: str = ""

    def resolved(self) -> dict[str, str]:
        """Title, the hypothesis or question with its label, and the two
        variables -- from the register for an experiment."""
        if self.kind == "experiment":
            e = by_id(self.ref)
            return {"title": e.name, "label": "Hypothesis (registered)",
                    "question": e.hypothesis, "independent": e.independent,
                    "dependent": e.dependent}
        label = {"control": "Question (control; no hypothesis registered)",
                 "check": "Pass criterion",
                 "measurement": "Question (measurement; no hypothesis registered)"}
        return {"title": self.title, "label": label[self.kind],
                "question": self.question, "independent": self.independent,
                "dependent": self.dependent}


@dataclass(frozen=True)
class Phase:
    pid: str
    title: str
    date: str
    folder: str              # under docs/results/
    note: str                # the phase's results note, relative to folder
    summary: str
    entries: tuple[Entry, ...] = field(default_factory=tuple)


PHASES: tuple[Phase, ...] = (
    Phase(
        "P0", "Verify and freeze", "2026-10-23", "P0/p0_verify",
        "../../phase0_cffdrs_mirror.md",
        "Checked the data every later phase stands on, fixed what failed, "
        "and froze the test set. Nothing was trained or scored.",
        (
            Entry("P0-1", "measurement", "MEASURED",
                  title="Fire start dates",
                  question="Does every fire have a recorded start date, and did "
                           "the legacy 30-June design overlap the fires?",
                  independent="each patch matched to its NBAC polygon (99 fire "
                              "patches, 108 confusers)",
                  dependent="start date present; start on or before 30 June",
                  result="99 / 99 fire patches dated (HS_SDATE). 95 / 108 "
                         "confusers matched; 13 stay unmatched even with NBAC "
                         "2024-25. 66 / 99 fires started on or before 30 June.",
                  conclusion="The legacy design read weather and imagery after "
                             "most fires had started. P3 and P4 re-date both "
                             "(A-24)."),
            Entry("P0-2", "measurement", "MEASURED",
                  title="Fuel layer vintage on burned ground",
                  question="Which CWFIS fuel layers describe the ground before "
                           "the fire?",
                  independent="fuel layer: CWFIS 2024 (30 m) / 2019 (250 m) / "
                              "2014b (250 m)",
                  dependent="share of NBAC-burned pixels the layer calls non-fuel",
                  result="2024: 73.9 %. 2019: 1.0-4.5 % by fire year. 2014b: "
                         "1.2-6.0 %.",
                  conclusion="CWFIS 2024 has the burn scars written in. The "
                             "operational pre-fire fuel is the 2019 (or 2014b) "
                             "layer (A-25)."),
            Entry("P0-3", "measurement", "MEASURED",
                  title="SCANFI time step on burned ground",
                  question="Which SCANFI v2 step is pre-fire for each fire year?",
                  independent="SCANFI v2 step: 2015 / 2020 / 2025",
                  dependent="age reset, crown closure and biomass change over "
                            "burned pixels",
                  result="2015: no change. 2020: already shows the 2019-20 fires. "
                         "2025: shows every fire.",
                  conclusion="The pre-fire step is the latest one before the fire "
                             "year; 2025 is the post-fire control."),
            Entry("P0-4", "check", "FIXED",
                  title="Test split integrity",
                  question="No fire has patches in two splits.",
                  independent="grouping rule: 0.1-degree block vs block or same "
                              "fire (connected components)",
                  dependent="fires with patches in more than one split",
                  result="Block-only grouping: 8 fires in two splits, 5 of them "
                         "across train and test. New rule: none. Test set 35 "
                         "patches (11 moved in, none out); sha256 3e65e310.",
                  conclusion="No result had been reported on the old test split, "
                             "so it was fixed rather than retracted (A-27)."),
            Entry("P0-5", "check", "PASS",
                  title="SCANFI multi-step loader",
                  question="The loader that reads all nine SCANFI steps rebuilds "
                           "the legacy 2020 sidecars.",
                  independent="loader: legacy vs multi-step",
                  dependent="worst absolute difference on the 2020 sidecars",
                  result="2.4e-4 (float16 rounding). On the way, a bug that "
                         "silently served the 2020 raster for any missing year "
                         "was found and fixed.",
                  conclusion="Every SCANFI step can be compared without a silent "
                             "vintage swap."),
            Entry("P0-6", "measurement", "MEASURED",
                  title="CFSDS coverage (Stage B)",
                  question="Does the Canadian Fire Spread Dataset cover our fires?",
                  independent="CFSDS v1.1 (90 m, fires > 500 ha, 2002-2024)",
                  dependent="fire patches and fire-days covered",
                  result="All 99 fire patches; 7,835 fire-days.",
                  conclusion="Stage B (daily spread) can use the same fires; no "
                             "separate chips are needed."),
        ),
    ),
    Phase(
        "P1", "Physics port", "2026-10-23", "P1/p1_physics", "README.md",
        "Ported FBP1992 and corrected the FWI code, both validated against the "
        "CFS reference implementation (cffdrs 1.9.2), and measured how far each "
        "imagery-replaceable input moves the physics.",
        (
            Entry("P1-1", "check", "PASS",
                  title="FBP port against cffdrs",
                  question="Every FBP output matches cffdrs to a relative "
                           "tolerance of 1e-9 on 6,000 seeded rows over 17 fuel "
                           "types.",
                  independent="implementation: our port vs cffdrs::fbp()",
                  dependent="worst relative error per output; fire type agreement",
                  result="About 1e-12 on every output; fire type agrees on "
                         "6,000 / 6,000 rows.",
                  conclusion="R0's spread and intensity are the operational "
                             "equations. D-2, absent from the package, is tested "
                             "separately as 0.2 x D-1."),
            Entry("P1-2", "check", "FIXED",
                  title="FWI codes against cffdrs",
                  question="All six FWI codes match cffdrs::fwi() to 1e-9.",
                  independent="implementation: fwi.py vs cffdrs::fwi()",
                  dependent="worst difference per code",
                  result="First run: up to 2.8 FFMC points off. Three fixes (rain "
                         "correction, FFMC constant, DMC wetting). Now about "
                         "1e-14.",
                  conclusion="Every _fwi.json built before the fix is legacy; P3 "
                             "rebuilds the weather."),
            Entry("P1-3", "measurement", "MEASURED",
                  title="What each slot can move",
                  question="How far does each input imagery could supply move "
                           "FBP?",
                  independent="fuel type, foliar moisture, crown base height, "
                              "percent conifer, leaf state -- weather held fixed",
                  dependent="rate of spread and crown fraction burned",
                  result="At ISI 30: ROS about 75 m/min (O-1a, 90 % cured) vs 11 "
                         "(D-1). FMC 85 -> 120 % delays crowning by about 4 km/h "
                         "of wind. At 0 % conifer, M-1 spreads about 5x M-2.",
                  conclusion="Fuel type, foliar moisture and leaf state carry the "
                             "most physical leverage. Whether imagery can inform "
                             "them is P6-P7's question."),
        ),
    ),
    Phase(
        "P2", "R0: CFFDRS as is, every fuel inventory", "2026-10-24", "P2/p2_r0",
        "README.md",
        "Scored the non-learned CFFDRS reference (FBP1992 + Beverly & Wotton "
        "2007) per pixel for every fuel inventory, on 196 development patches "
        "(83 fire), legacy 30-June design. The test groups were not read.",
        (
            Entry("E-32", "experiment", "SUPPORTED",
                  result="Within fire patches, FBP HFI AUC 0.676 [0.65, 0.70] "
                         "(SCANFI pre-fire), 0.623 (CWFIS 2019). Between patches "
                         "FWI 0.738, BUI 0.765, DC 0.828; DC beats each fire's own "
                         "confuser in 88 % of 68 pairs. P(sustained flaming) about "
                         "0.5 within patches.",
                  conclusion="CFFDRS ranks both axes above chance, so imagery "
                             "deltas will be read against a real floor. NBAC "
                             "burned area does not test ignition; Stage C does."),
            Entry("E-33", "experiment", "REFUTED",
                  result="Pre-fire layers are not equal: SCANFI through the CFS "
                         "tree beats CWFIS 2019 by +0.053 [+0.037, +0.071] "
                         "(+0.031 on land). Post-fire layers DEFLATE R0: CWFIS "
                         "2024 0.21, SCANFI 2025 0.49. Re-scored 2026-11-10 with SCANFI "
                         "2005: 0.668, 2010 0.671, 2015 0.675 (83 fire patches each). "
                         "2026-11-11, SCANFI v2 vs v1.2 (both 2020): +0.005 [-0.004, "
                         "+0.014], though the maps agree on only 49 % of fuel codes.",
                  conclusion="Use SCANFI through the CFS tree as the pre-fire "
                             "fuel reference. The post-fire leak is large (+0.41) "
                             "but unlearned physics reads it backwards; a learner "
                             "would not, so post-fire layers stay excluded."),
            Entry("E-21", "experiment", "AT RISK",
                  result="Inventory half only, re-scored 2026-11-10 with SCANFI "
                         "2005: -0.006 AUC per decade of SCANFI age [-0.013, +0.001], "
                         "83 fire patches, ages 1-18 y (first run: -0.005 [-0.015, "
                         "+0.007], 79 patches, 1-13 y).",
                  conclusion="No staleness cost to recover on this sample, so the "
                             "refresh prediction is at risk before its learned "
                             "half runs on E-35's eco_fire sidecars."),
            Entry("P2-C1", "control", "MEASURED",
                  title="Land-mask control",
                  question="Is R0's within-patch skill ranking fuel, or mapping "
                           "water and rock?",
                  independent="pixels scored: all vs a common land mask (burnable "
                              "under CWFIS 2019, 2014b and SCANFI pre-fire)",
                  dependent="within-patch HFI AUC",
                  result="SCANFI 0.676 -> 0.589; CWFIS 2019 0.623 -> 0.558; "
                         "A-11 rules 0.628 -> 0.508.",
                  conclusion="About half of R0's margin above chance is lakes "
                             "and rock. An imagery fuel map must beat 0.589 on "
                             "land."),
            Entry("P2-C2", "control", "MEASURED",
                  title="Resolution control",
                  question="Is SCANFI's advantage its content or its 30 m pixels?",
                  independent="SCANFI fuel map at 30 m vs block-moded to 250 m",
                  dependent="paired within-patch HFI AUC",
                  result="+0.014 [+0.005, +0.024] on all pixels; -0.001 "
                         "[-0.009, +0.008] on land.",
                  conclusion="The 30 m gain was the water mask. Under unlearned "
                             "FBP, finer fuel types buy nothing."),
            Entry("P2-C3", "control", "MEASURED",
                  title="Fuel rules: CFS tree vs A-11",
                  question="Do the operational CFS rules type fuel better than "
                           "our A-11 thresholds, on the same SCANFI step?",
                  independent="rule set applied to SCANFI pre-fire",
                  dependent="paired within-patch HFI AUC",
                  result="+0.048 on all pixels; +0.081 [+0.060, +0.104] on land, "
                         "where A-11 sits at chance (0.508).",
                  conclusion="A-11 is retired for fuel typing; the CFS tree is "
                             "the SCANFI fuel reference (A-31)."),
            Entry("P2-C4", "measurement", "MEASURED",
                  title="Fuel-type ordering",
                  question="Does FBP order fuel types the way they burned?",
                  independent="fuel type (types with >= 5,000 pixels)",
                  dependent="Spearman rho: mean FBP HFI vs burned share",
                  result="0.26 (CWFIS 2019), 0.29 (SCANFI), 0.02 (2014b); none "
                         "significant.",
                  conclusion="R0's within-patch skill is the coarse contrasts "
                             "(fuel vs not, conifer vs aspen), not FBP's fine "
                             "ordering of types."),
            Entry("P2-C5", "check", "PASS",
                  title="Ignition model reproduces its paper",
                  question="Beverly & Wotton (2007) Table 6 as implemented gives "
                           "the paper's own worked probabilities.",
                  independent="implementation vs the paper's figures",
                  dependent="P(sustained flaming) at the paper's example codes",
                  result="FC3 0.895 at FFMC 86; FC6 0.895 and FC8 0.960 at DMC "
                         "80, FFMC 89 (paper: about 90 %, 90 %, 96 %).",
                  conclusion="The ignition branch runs on the published model "
                             "(A-30)."),
        ),
    ),
    Phase(
        "P3", "Dated design: dates, 13:00 LDT weather, start-up", "2026-10-24",
        "P3/p3_dated", "README.md",
        "Dated every patch, rebuilt the weather the way CFFDRS defines it "
        "(ERA5-Land at 13:00 LDT on D-1, Appendix C-2 start-up, overwintered "
        "DC), read leaf state on D from the CWFIS green-up product, added the "
        "nearest CWFIS station as a second weather source, and re-scored R0. "
        "196 development patches (83 fire); the test groups were not read. "
        "Predictions E-49 to E-53 were registered before any P3 number existed.",
        (
            Entry("E-49", "experiment", "REFUTED",
                  result="Legacy -> dated: FFMC 0.695 -> 0.799 and ISI 0.701 -> "
                         "0.781 (fast, up as predicted), but DC 0.828 -> 0.830 "
                         "(flat) and BUI 0.765 -> 0.878 (slow, UP). Dating alone "
                         "dropped DC to 0.777; the C-2 start-up restored it. "
                         "Within a year the fast codes do not gain (FFMC 0.730 -> "
                         "0.717) and the slow ones do (BUI 0.691 -> 0.845).",
                  conclusion="Dating helps CFFDRS through the SLOW codes: within "
                             "a year, D-1 DMC, BUI and DC separate fire from "
                             "non-fire at 0.83-0.85. The fast codes' gain across "
                             "years is the 2023 year effect. The prediction had "
                             "the codes backwards."),
            Entry("E-50", "experiment", "SUPPORTED",
                  result="DMC shift +1.4 / +3.8 / +6.4 (<55 / 55-60 / >=60 N), "
                         "CIs separate. Between-patch AUC moves by 0.006 or less "
                         "in every band.",
                  conclusion="The 46 N day length understates northern DMC by "
                             "about 6 points at D-1, but correcting it does not "
                             "change the ranking: under R0, G5 is a calibration "
                             "gap, not a skill gap."),
            Entry("E-51", "experiment", "MIXED",
                  result="DC shift -19.8 / +30.1 / +38.4 by band (grows north); "
                         "DMC -1.3 / -2.0 / -1.4 (flat). DC AUC, flat -> C-2: "
                         "0.80 -> 0.80 (<55 N), 0.78 -> 0.82, 0.77 -> 0.91 "
                         "(>=60 N, 19 fire patches).",
                  conclusion="The operational start-up and overwintering move "
                             "DC, most in the north, where they also add skill; "
                             "DMC barely notices. Start-up is a live slot for "
                             "the far north (E-18's imagery arm, P6)."),
            Entry("E-52", "experiment", "REFUTED",
                  result="|ERA5 - station| against station distance: rho -0.03 "
                         "to +0.05 for every code, all CIs span 0 (195 patches, "
                         "median 56 km). AUC station vs ERA5: FFMC 0.81 vs 0.80, "
                         "BUI 0.87 vs 0.88, DC 0.78 vs 0.83. ERA5 runs lower "
                         "(DC -77, BUI -15).",
                  conclusion="ERA5 at 13:00 LDT ranks as well as the stations "
                             "CFFDRS runs on (better for DC). Its error does not "
                             "grow with distance, so E-17's mechanism finds no "
                             "support in the codes."),
            Entry("E-53", "experiment", "SUPPORTED",
                  result="D-1 -> D-7 with ERA5: FFMC -0.10, ISI -0.11, DC -0.03, "
                         "BUI -0.04. With the station: FFMC -0.09, ISI -0.08, "
                         "DC -0.05, but BUI -0.11 and DMC -0.12.",
                  conclusion="With ERA5 the fast codes lose about three times "
                             "more skill in a week than the slow ones, so a "
                             "week-old product can still carry DC and BUI. The "
                             "station series' BUI decays as fast as FFMC: the "
                             "ordering depends on the source."),
            Entry("E-43", "experiment", "SUPPORTED",
                  result="Day of year 0.55 [0.50, 0.59]; sin 0.45 and cos 0.45 "
                         "[0.40, 0.50]; latitude 0.53 [0.46, 0.60]. Year alone: "
                         "0.87 [0.81, 0.93].",
                  conclusion="The pseudo-dates leave at most a small shortcut "
                             "(about 0.05). The year, not the date design, is "
                             "the confound; P3-C1 scores within years."),
            Entry("E-32", "experiment", "SUPPORTED",
                  result="Within fire patches HFI 0.681 (SCANFI), 0.622 (CWFIS "
                         "2019): dated minus legacy +0.005 [-0.002, +0.012]. "
                         "Between patches: patch-mean HFI 0.863, FWI 0.841, BUI "
                         "0.878.",
                  conclusion="Dated R0 is the reference from here on. Within-"
                             "patch skill is insensitive to dating; between-"
                             "patch skill is not."),
            Entry("E-21", "experiment", "AT RISK",
                  result="Dated design, re-scored 2026-11-10 with SCANFI 2005 "
                         "(83 fire patches, ages 1-18 y): -0.006 AUC per decade "
                         "[-0.013, +0.000] (first run -0.009 [-0.017, +0.001]; "
                         "legacy now -0.006).",
                  conclusion="A cost of inventory age of at most about 0.013 AUC "
                             "per decade: still too small for a refreshed fuel "
                             "map to pay through recency alone."),
            Entry("P3-C1", "control", "MEASURED",
                  title="Year-stratified scoring",
                  question="Is the between-patch weather skill only the 2023 "
                           "year effect?",
                  independent="pairs scored: every fire/non-fire pair vs pairs "
                              "from the same year only",
                  dependent="between-patch AUC per code, legacy and dated",
                  result="Dated, within-year: DMC 0.84, BUI 0.85, DC 0.83, FWI "
                         "0.81, FFMC 0.72, ISI 0.72 (721 pairs, mostly 2023; wide "
                         "CIs). Legacy, within-year: 0.67-0.75.",
                  conclusion="The slow codes' skill survives the year control; "
                             "the fast codes' across-year gain does not."),
            Entry("P3-C2", "check", "PASS",
                  title="Overwintered DC and rain accumulation",
                  question="Overwintered DC matches cffdrs::overwinter_drought_code; "
                           "24 h rain from the accumulated ERA5 field equals the "
                           "sum of hourly values.",
                  independent="implementation vs cffdrs 1.9.2; accumulated vs "
                              "hourly precipitation",
                  dependent="relative error (35 DC cases); rain at a test day",
                  result="DC to 1e-12 on all 35 cases. Rain over the 24 h ending "
                         "19 UTC on 10 July 2021: 0.082 mm both ways.",
                  conclusion="The start-up machinery runs on the reference "
                             "equations and on correctly accumulated rain."),
            Entry("P3-M1", "measurement", "MEASURED",
                  title="Inputs as built",
                  question="Where did each patch's date, leaf state and station "
                           "come from?",
                  independent="229 patches (fire, confuser, unburned)",
                  dependent="date rule, leaf source, station distance, season state",
                  result="Dates: 99 fire, 95 confuser, 35 pseudo. Leaf: 191 CWFIS "
                         "product, 37 climatology. Station median 56 km (one "
                         "beyond the 300 km cap). Season not started by D-1: 0 "
                         "fires, 11 confusers, 4 unburned.",
                  conclusion="Every fire has an observed date and leaf state; the "
                             "start-up rule never left a fire un-started."),
        ),
    ),
    Phase(
        "P4", "Pre-fire imagery, dated labels, the v2 pack", "2026-10-25",
        "P4/p4_prefire", "README.md",
        "Rebuilt every patch's imagery to end the day before D, re-labelled NBAC "
        "by fire start, and packed the CFFDRS-mirror dataset (v2) for Narval. "
        "E-54 was registered before any composite was downloaded. Measurements "
        "on 196 development patches; the test groups were not read.",
        (
            Entry("E-54", "experiment", "MIXED",
                  result="Early fires: -0.061 [-0.081, -0.041] (83 % negative, "
                         "n=54). Late fires: -0.082 [-0.122, -0.049] (n=29). "
                         "No growth with overlap (rho +0.05). Minus the same "
                         "pixels in the confuser year: early -0.005, late +0.005, "
                         "both CIs spanning 0.",
                  conclusion="The registered drop is there, but it is seasonal "
                             "change in what later burns, not the burn: the "
                             "legacy imagery did not visibly carry the outcome "
                             "(at most -0.03 in the longest overlaps). Its fault "
                             "is snow and season. The v1 band searches still "
                             "need re-running on v2."),
            Entry("P4-C1", "control", "MEASURED",
                  title="Same-place confuser control for E-54",
                  question="Is E-54's drop the burn, or the season's effect on "
                           "the pixels that later burn?",
                  independent="the fire patch vs the same pixels at the same "
                              "place in its confuser's year",
                  dependent="difference-in-differences, fire minus confuser",
                  result="Early fires: -0.005 [-0.033, +0.023] (n=41); late "
                         "+0.005 [-0.031, +0.044] (n=25). By overlap: 1-20 days "
                         "+0.063, 21-40 -0.019, 41+ -0.029.",
                  conclusion="Added after registration and labelled as such. It "
                             "removes the drop: phenology, not leakage."),
            Entry("P4-M1", "measurement", "MEASURED",
                  title="Pre-fire composites as built",
                  question="Could every patch get clear imagery ending D-1?",
                  independent="229 dated patches; windows D-45, D-90, last summer",
                  dependent="window used, coverage, clear observations",
                  result="Development: fire 82 D-45 / 1 fallback; confuser 67 / "
                         "6 D-90 / 18 fallback; unburned 16 / 6 fallback. Median "
                         "coverage 1.00; 5-9 clear observations per pixel. 3 "
                         "early-year confusers below 90 %; 2 left out of the pack.",
                  conclusion="Every fire has imagery from its own 45 days before "
                             "ignition. Cloud, shadow and snow are now masked; "
                             "the legacy composites carried spring snow."),
            Entry("P4-M2", "measurement", "MEASURED",
                  title="Dated labels",
                  question="How many pixels burned before D and must be ignored?",
                  independent="NBAC polygons by start date relative to D "
                              "(2016-2023 years held)",
                  dependent="share burned on/after D; share ignored",
                  result="Fire patches 0.656 burned on/after D; 0 pixels ignored "
                         "anywhere (D is the earliest overlapping start). Every "
                         "legacy burned pixel carries over.",
                  conclusion="The dated label equals the legacy one on these "
                             "patches; the ignore value is a guard for later "
                             "label sources."),
            Entry("P4-C2", "check", "PASS",
                  title="The v2 pack",
                  question="The test split is exactly the frozen test set's "
                           "cohort; no group straddles splits; every sidecar is "
                           "aligned on the patch grid.",
                  independent="pack_cffdrs_v2.py on 227 patches",
                  dependent="split membership, group spans, grid checks, NaNs",
                  result="Test = the 33 frozen cohort patches (asserted); 0 "
                         "groups span splits; every composite on its patch's "
                         "transform. Train 1,388 / val 283 / test 287 tiles; "
                         "only the capped station's scalars are NaN (1 patch).",
                  conclusion="The v2 pack is ready for Narval (2.4 GB, sha256 "
                             "177717f1...)."),
        ),
    ),
    Phase(
        "P5", "The CFFDRS-structured network", "2026-10-25",
        "P5/p5_slotnet", "README.md",
        "Built the R0-R4 ladder in Fire_Risk_FW: torch copies of the FBP and "
        "ignition ports, slot configurations, the network and its Narval sweep. "
        "Nothing was trained beyond smoke tests; the registered experiments are "
        "queued for Narval. Real-data checks on fold 0 of the development set; "
        "the test groups were not staged.",
        (
            Entry("P5-C1", "check", "PASS",
                  title="Torch physics against the NumPy port",
                  question="The torch FBP and ignition match Fire_Risk_Model's "
                           "validated port to 1e-9, with finite gradients.",
                  independent="the 6,000-row cffdrs FBP fixture; every fuel x "
                              "green-up x 40 weather draws for P(sustained "
                              "flaming); the 2019 fuel-code table",
                  dependent="max relative error; gradient finiteness",
                  result="FBP: every output within 1e-9 of the port, gradients "
                         "finite for all fuels. Ignition: coefficients identical, "
                         "probabilities within 1e-9 (0 where the port has no "
                         "category). Code table identical for green and leafless.",
                  conclusion="Learning through the physics changes nothing about "
                             "the physics: any difference between rungs is the "
                             "learned part."),
            Entry("P5-C2", "check", "PASS",
                  title="Ladder contracts",
                  question="R2 starts as R0's HFI score; R3 and R4 start as R2; "
                           "R1 cannot see imagery; corrections learn through the "
                           "physics; invalid configurations are refused.",
                  independent="each rung on a synthetic v2 pack",
                  dependent="outputs at initialisation; gradients; refusals",
                  result="All hold (14 tests): R2 = log1p(HFI) - 7 at start, R3/R4 "
                         "equal R2 to 1e-5, R1 unchanged by random bands, "
                         "correction-head gradients finite and non-zero. Replace "
                         "sources stop with a P6 message.",
                  conclusion="Any rung's gain over the one below is learned from "
                             "data, not built in at initialisation."),
            Entry("P5-C3", "check", "PASS",
                  title="One fit end to end",
                  question="run_slots.py writes everything the interpretation "
                           "step needs, for every rung and a shuffled twin.",
                  independent="r0, r2, r2_station, r3_pc_shuffled, r4 on a "
                              "synthetic pack",
                  dependent="result.json, patches.csv, hist.npz, samples.npz, "
                            "fits.jsonl present and consistent",
                  result="5 / 5 configurations write every artefact; the four "
                         "on the same patches save the same sample tiles.",
                  conclusion="A Narval fit leaves enough behind for P11 without "
                             "re-running it, and arms can be compared tile by "
                             "tile."),
            Entry("P5-M1", "measurement", "MEASURED",
                  title="R0 through the network on real data",
                  question="Does R0 inside the network score the fold-0 fires as "
                           "the P3 evaluator did?",
                  independent="network R0 (v2 pack, 256 px tiles) vs the P3 "
                              "evaluator (scanfi_tree_prefire, stride 2)",
                  dependent="within-patch AUC per fire",
                  result="Same 18 fires: HFI 0.667 vs 0.682 (Spearman 0.95 across "
                         "fires, max gap 0.10). Pooled 0.723, between-patch 0.826. "
                         "P(sustained flaming) 0.672 vs 0.573.",
                  conclusion="R0 carries over. The P(sf) gap is the network's "
                             "non-fuel convention (P = 0 on water and bare ground), "
                             "which P3 excluded; read P5+ P(sf) against P5+ only "
                             "(A-34)."),
            Entry("P5-M2", "measurement", "MEASURED",
                  title="R3 on real data, one truncated epoch",
                  question="Does a real-data fit run, and does it start where "
                           "the contracts say?",
                  independent="r3_pc_fmc_cbh, fold 0, seed 0, 3 batches on CPU",
                  dependent="validation AUC; learned physics weights; wall time",
                  result="Pooled 0.722 (R0 0.723); HFI weight 0.994, others "
                         "within 0.006 of 0; 63 s.",
                  conclusion="The fit runs on the real pack and starts at R0; "
                             "nothing is learned yet, as intended. The 3 h per-fit "
                             "budget is a guess until the first Narval array."),
            Entry("P5-C4", "check", "FIXED",
                  title="The runner at real scale",
                  question="The scorer finishes on real tiles; the full test suite "
                           "passes with the P5 tests in it; sample maps show fire "
                           "tiles, the same for every configuration.",
                  independent="R0 and R3 on fold 0; the full Fire_Risk_FW suite",
                  dependent="run time; pass count; sample tiles",
                  result="Rank AUC had a quadratic tie loop and timed out; "
                         "vectorised, exact against brute force. A preflight test "
                         "re-imported h5py and broke 23 later tests; it now "
                         "restores the modules (381 pass). Samples were the first "
                         "batch (one confuser patch); now 6 fire tiles drawn by "
                         "seed from stems, with true colour. Metrics unchanged.",
                  conclusion="Tooling faults; none touched a result."),
            Entry("E-34", "experiment", "PENDING",
                  result="Queued for Narval: r0_scanfi, r0_cwfis, r1, r2, "
                         "r2_cwfis.",
                  conclusion="Scored in P7."),
            Entry("E-36", "experiment", "PENDING",
                  result="Queued: r3_pc and its shuffled twin (correct form).",
                  conclusion="Scored in P7; the replace form waits for E-22 (P6)."),
            Entry("E-37", "experiment", "PENDING",
                  result="Queued: r3_cbh and its shuffled twin (correct form).",
                  conclusion="Scored in P7."),
            Entry("E-38", "experiment", "PENDING",
                  result="Queued: r3_curing and its shuffled twin, against the "
                         "80 % default.",
                  conclusion="Scored in P7; grass is rare here, so expect low n."),
        ),
    ),
    Phase(
        "P7", "Stage A slot experiments, first sweep (slots_v2)", "2026-10-26",
        "P7/p7_slots", "README.md",
        "The P5 ladder trained on Narval: 20 configurations x 5 fire-aware folds x 3 "
        "seeds (300 fits). Every development patch is scored by the fold model that "
        "never saw it; contrasts are paired by fire (83 fires, 94 fire/block groups) "
        "with a group bootstrap. Only the correct form of each imagery slot ran; the "
        "replace forms wait for the P6 estimators. The test split was not read.",
        (
            Entry("E-34", "experiment", "MIXED",
                  result="R1 - R0: within +0.051 [+0.034, +0.068], 5/5 folds; between "
                         "+0.028 [-0.004, +0.066]. R2 - R1: within -0.025 [-0.034, "
                         "-0.015], 0/5 folds; between -0.006 [-0.028, +0.015]. Same-year "
                         "pairs: R0 0.806, R1 0.840, R2 0.846.",
                  conclusion="R1 beats R0 where pixels compete, so the falsifier did not "
                             "fire. R2 is not within noise of R1 inside patches: tying the "
                             "score to the physics costs 0.025 there, while between "
                             "patches the two match."),
            Entry("E-36", "experiment", "AT RISK",
                  result="Correct form, all pixels: -0.001 [-0.004, +0.001] within, "
                         "equal to its shuffled twin. The correction sits at a tile-wide "
                         "-24 points (bound 30), SD 6 inside a tile. The M-1/M-2 "
                         "restriction was not scored by this sweep.",
                  conclusion="The head learned one shift per tile (less conifer), which "
                             "cannot reorder pixels. A mixedwood-only gain is not ruled out "
                             "but has no support; run_slots now scores M-1/M-2 pixels."),
            Entry("E-37", "experiment", "AT RISK",
                  result="Correct form: -0.0005 [-0.003, +0.002] within, equal to its "
                         "twin. CFB > 0 on 47 % of burnable pixels (R0, seeded tiles), so "
                         "the falsifier did not fire. The correction raises CBH by e^0.69 "
                         "almost everywhere.",
                  conclusion="Crowning engages, yet a learned CBH does not move skill: the "
                             "head uses CBH to damp crowning tile-wide. The height-derived "
                             "replace form (P6) is still the registered test."),
            Entry("E-38", "experiment", "PENDING",
                  result="Delta exactly 0 for the slot and its twin: the SCANFI fuel tree "
                         "assigns no O-1 pixel, so the curing correction never acts. CWFIS "
                         "2019 fuel has O-1b on 4.6 % of pixels.",
                  conclusion="Not tested. Needs the curing run on CWFIS fuel; the runner "
                             "now scores O-1 pixels separately."),
            Entry("E-20", "experiment", "PARTIAL",
                  result="R2 trained and scored on 7-day-old codes: within -0.024 "
                         "[-0.039, -0.011], 0/5 folds; between -0.052 [-0.101, -0.010], "
                         "0/5 folds.",
                  conclusion="Decay is not flat, so the falsifier did not fire. The "
                             "per-code ordering and the train-once, score-at-each-lag design "
                             "have not run."),
            Entry("P7-M1", "measurement", "MEASURED",
                  title="Total imagery value (R4)",
                  question="How much does a free imagery branch add to R2, and does it "
                           "clear its shuffled twin?",
                  independent="R4 vs R2; R4 vs R4 with imagery shuffled across tiles",
                  dependent="paired within/between-patch AUC",
                  result="R4 - R2: within +0.010 [-0.002, +0.021], 2/5 folds; between "
                         "+0.001. R4 - twin: +0.010 [-0.002, +0.021]. Twin - R2: 0.000.",
                  conclusion="No registered hypothesis. The upper bound on what imagery "
                             "adds under this design is about +0.01 within patches and is "
                             "not separable from zero at 83 fires."),
            Entry("P7-M2", "measurement", "MEASURED",
                  title="Operational inputs swapped under R2",
                  question="What do the fuel inventory, the weather source and the "
                           "green-up product contribute once a residual is learned?",
                  independent="r2_cwfis, r2_station, r2_leaf_ablated vs r2 (E-35, E-52, "
                              "E-40)",
                  dependent="paired within/between-patch AUC",
                  result="CWFIS fuel -0.007 [-0.017, +0.003] within (R0: -0.048). Station "
                         "-0.017 [-0.034, -0.001] within, +0.024 [-0.027, +0.076] between. "
                         "Leaf forced green +0.001 [-0.002, +0.004].",
                  conclusion="Learning absorbs most of the inventory gap. Stations are "
                             "slightly worse inside patches. The CWFIS green-up product "
                             "adds nothing measurable, which limits what E-40 can gain."),
            Entry("P7-C1", "control", "MEASURED",
                  title="Why the corrections do nothing",
                  question="Do the bounded corrections carry spatial information, or "
                           "only a shift?",
                  independent="real vs shuffled-imagery corrections, 90 seeded tiles each",
                  dependent="per-tile mean and within-tile SD of each correction",
                  result="PC -24 points (twin -29.9), SD 6.0 (twin 0.3); FMC +24 % (twin "
                         "+30), SD 7.9 (0.1); CBH x e^0.69 (e^0.70), SD 0.04. 42-73 % of "
                         "tiles sit within 10 % of the bound. R2's own weights lean the "
                         "same way: HFI +0.67, ROS -0.42, CFB -0.37, TFC -0.23.",
                  conclusion="Added after registration and labelled as such. Every "
                             "correction moves toward less crown fire at equal intensity, "
                             "almost uniformly, and saturates the tanh. That is a "
                             "recalibration of the physics, not information from imagery."),
            Entry("P7-M3", "measurement", "MEASURED",
                  title="What the sweep cost",
                  question="How long does a fit take, and what should a task request?",
                  independent="300 fits on Narval A100s",
                  dependent="wall time per fit; best epoch",
                  result="R0 13-16 s; trained fits median 3.4 min, max 4.1 min; median "
                         "best epoch 17 (R1) to 30. Total about 15 GPU-hours. Each task "
                         "had requested 3 h.",
                  conclusion="The sweep now runs 3 fits per task at 0:30:00 and 16G, as "
                             "chained sub-arrays of 20 tasks, R0 at one seed, with the "
                             "resource monitor on (A-35)."),
        ),
    ),
    Phase(
        "P7b", "Against what CWFIS actually issued (E-55)", "2026-10-26",
        "P7/p7b_operational", "README.md",
        "Fetched the FWI and fire danger grids CWFIS actually ISSUED for each "
        "development patch's D-1 (GeoServer WCS, archived from 2018, 2 km) and set them against "
        "our reconstruction and against every rung of the slots_v2 sweep. E-55 was "
        "registered before any grid value was scored. Between patches only: a 2 km "
        "grid cannot rank pixels inside a patch. The test split was not requested.",
        (
            Entry("E-55", "experiment", "MIXED",
                  result="181 patches (83 fires). AUC: ISSUED by CWFIS 0.860, reconstructed "
                         "(ours, ERA5) 0.851, difference -0.009 [-0.073, +0.057]. "
                         "Spearman rho, ours vs issued: 0.76 [0.63, 0.85]; ours runs a "
                         "median 3.6 FWI lower. Issued station FWI vs issued grid: rho "
                         "0.84, median 0.0.",
                  conclusion="Our reconstruction ranks patches as the issued FWI does, so "
                             "imagery deltas are not inflated by a weak baseline. But the "
                             "values do not track the issued FWI closely enough (rho < "
                             "0.8): where values matter, the issued grid or station is the "
                             "closer reference."),
            Entry("P7b-C1", "control", "MEASURED",
                  title="Where the reconstruction departs from the issued FWI",
                  question="Why does ERA5 FWI fall near 0 on patches where CWFIS "
                           "issued 10 or more?",
                  independent="the 19 patches with operational FWI > 10 and ERA5 FWI "
                              "< 3",
                  dependent="ERA5 24 h rain, our start-up state, FFMC; the same at the "
                            "nearest station",
                  result="10 had > 2 mm of ERA5 rain where the station reported about "
                         "0 (FFMC 46-75 vs 85-91); 4 had not started the season under "
                         "our snow rule while CWFIS was issuing FWI 11-32; 5 are FFMC "
                         "differences.",
                  conclusion="Added after registration. The weakness is ERA5-Land's "
                             "light rain and a late snow start-up, not the FWI port."),
            Entry("P7b-M1", "measurement", "MEASURED",
                  title="Every rung (ours) against the FWI CWFIS issued",
                  question="Between patches, does any rung beat the FWI CWFIS issued?",
                  independent="our R0, R1, R2, R4 and ERA5 FWI vs the FWI ISSUED by "
                              "CWFIS, same folds, paired by group",
                  dependent="per-fold between-patch AUC minus the issued FWI's",
                  result="Issued by CWFIS 0.857. Ours: ERA5 -0.007, R0 HFI +0.016, R1 +0.042 "
                         "[-0.020, +0.104], R2 +0.035, R4 +0.035; every CI spans 0. "
                         "Same-year pairs: issued grid 0.744, ours 0.799, issued danger "
                         "class 0.806, issued station 0.718.",
                  conclusion="No rung of ours separates from what CWFIS issued between "
                             "patches at 83 fires. Within years the issued FWI ranks "
                             "worse than ours; much of its all-pairs AUC is the fire "
                             "year."),
            Entry("P7b-C2", "check", "FIXED",
                  title="The grid as fetched",
                  question="Each patch reads native 2 km cells, aligned with the patch "
                           "footprint; missing values are recorded, not filled.",
                  independent="196 patches, WCS GetCoverage at D-1",
                  dependent="cell size, cells inside the patch, missing values",
                  result="The first fetch came back resampled (1.8-2.3 km cells): the "
                         "request box was off the native grid. Snapping to it gives 2 km "
                         "everywhere, 15-49 cells per patch. 6 patches predate the "
                         "archive; 7 early-season ones were not issued (whole tile empty).",
                  conclusion="Not-issued patches are left out of the primary result and "
                             "scored as FWI 0 in a sensitivity check (AUC 0.868)."),
        ),
    ),
    Phase(
        "P7c", "Second slot sweep: the Q29 arms (slots_v3)", "2026-10-27",
        "P7/p7c_slots_v3", "README.md",
        "The arms James approved after P7 (Q29), trained on Narval: R2's residual "
        "warm-started from R1 or at 10x the rate (E-58), percent conifer with an "
        "imagery-free offset (E-57), curing on CWFIS fuel, which has O-1 (E-38). 9 "
        "configurations x 5 folds x 3 seeds; 133 of 135 fits (two r2_warm fits "
        "OOM-killed at 16G). All three were registered before the sweep. Every number "
        "is our reconstruction; the FWI ISSUED by CWFIS is the between-patch reference.",
        (
            Entry("E-58", "experiment", "REFUTED",
                  result="Within patches against R1: warm start -0.033 [-0.048, "
                         "-0.019], 10x rate -0.056 [-0.075, -0.038], zero start (rerun) "
                         "-0.025; 0/5 folds each. Between patches: warm start 0.892 "
                         "(+0.012 vs R2, CI spans 0), the best of any rung; ISSUED by "
                         "CWFIS 0.857.",
                  conclusion="Neither arm closes the gap, so as registered it is the cost "
                             "of anchoring the score to the physics, about 0.025-0.03 "
                             "inside patches. P12 weighs it against R2's interpretability. "
                             "The warm start helps only between patches."),
            Entry("E-57", "experiment", "SUPPORTED",
                  result="M-1/M-2 pixels: offset arm minus its twin +0.0065 [+0.0003, "
                         "+0.0131]; imagery part SD within tiles 6.2 vs the twin's 0.4. "
                         "But offset arm minus R2 on M-1/M-2: +0.0009 [-0.008, +0.009]; "
                         "the twin is below R2 (-0.0056). The offset settled at -6 "
                         "points; the imagery part still carries -24.",
                  conclusion="As registered, the imagery carries information the twin "
                             "does not on mixedwood pixels. It does not beat R2, and the "
                             "offset did not absorb the shift as designed. Real, but too "
                             "small to matter at this n."),
            Entry("E-38", "experiment", "PARTIAL",
                  result="O-1 pixels (60 fires with burned and unburned O-1): curing "
                         "arm minus its twin +0.021 [+0.007, +0.034]; minus R2 on CWFIS "
                         "fuel +0.013 [+0.002, +0.024]. Pooled O-1 AUC 0.782 -> 0.797. "
                         "All pixels: 0.000.",
                  conclusion="Imagery curing beats the 80 % FBP default and its twin on "
                             "grass pixels: the first imagery slot with a gain that clears "
                             "both. The registered comparison is with the CWFIS curing "
                             "product, not held, so the operational half has not run."),
            Entry("P7c-C1", "check", "PASS",
                  title="The sweep reproduces",
                  question="R1 and R2, rerun in slots_v3 with the same folds and seeds, "
                           "give the slots_v2 numbers.",
                  independent="slots_v2 vs slots_v3 fits of r1 and r2",
                  dependent="within- and between-patch AUC",
                  result="Identical: R1 0.719 / 0.886, R2 0.695 / 0.880, R2 - R1 -0.0246 "
                         "within in both sweeps.",
                  conclusion="Contrasts across sweeps are paired as if run together."),
            Entry("P7c-M1", "measurement", "MEASURED",
                  title="What the sweep used",
                  question="How much of the request did the tasks use?",
                  independent="45 tasks of up to 3 fits, A100, resource monitor on",
                  dependent="task length, GPU use and memory, setup; failures",
                  result="Tasks 10 min median, 17 max (limit 30). GPU 25 % median, peak "
                         "1.5 GB of 40 GB. Setup 38 s. Two r2_warm fits killed at the "
                         "R1-to-R2 hand-off at 16G.",
                  conclusion="--mem raised to 32G, R1 freed before R2, and the monitor now "
                             "records the job's own memory. A MIG slice would fit the GPU "
                             "use; worth one test sub-array."),
        ),
    ),
    Phase(
        "P6a", "Ecology estimator band searches on Sentinel-2", "2026-10-29",
        "P6/p6a_ecology", "README.md",
        "Nested Sentinel-2 band searches for the on-chip ecology estimator (percent conifer, "
        "closure, height, fuel family; SCANFI v2 2020 labels): 226 development patches, 5 "
        "outer folds of 1-degree blocks x 3 seeds, searched inside training folds and scored "
        "on the outer fold in three input modes, with and without the placeholder sensor "
        "noise. Run on Nibi (H100). The frozen 45-patch test set was not opened. The AVIRIS-NG "
        "half (E-61, E-62's camera question) waits for the download.",
        (
            Entry("E-22", "experiment", "SUPPORTED",
                  result="The first SWIR band enters the combined path at step 1 in 13/15 "
                         "runs (B12 60 %, B11 27 %), at 3 and 4 in the other two: median 1, "
                         "against B11's median 3.5-4 in E-2's fire-outcome search. Closure "
                         "and fuel family open with SWIR in every run (B12, B11). Combined "
                         "skill 0.30 at k = 1, 0.43 at k = 3, 0.455 at k = 6; all 12 bands "
                         "0.463 (raw + indices, with noise).",
                  conclusion="SWIR ranks first for structure, as predicted. Two caveats limit "
                             "what this says about the camera: SCANFI is itself mapped from "
                             "Landsat including SWIR, so labels may favour Landsat-like bands "
                             "(Q35); and the family target's D class is mostly open ground "
                             "(P6a-M1). Three bands reach 93 % of all-band skill."),
            Entry("E-59", "experiment", "MIXED",
                  result="Raw + indices minus raw, same bands, combined skill: no "
                         "difference at k = 1-4 (CIs span 0); +0.006 to +0.007 at k = 5-7 and "
                         "+0.006 at k = 8, CIs above 0. Indices alone are worse than raw + "
                         "indices at every k they form (-0.13 at k = 2-3, -0.03 at k = 8).",
                  conclusion="The falsifier did not fire: indices help at some k. But the "
                             "registered shape failed: the gain is at large k, not small, and "
                             "it is about 1 % of skill. Indices alone never pay. For P12, "
                             "computing indices on board buys almost nothing for structure."),
            Entry("E-62", "experiment", "AT RISK",
                  result="Sentinel-2 half. The best 6-band set has a red-edge band (B5 or "
                         "B6) in 13/15 runs. Without B5-B7, error at k = 6: percent conifer "
                         "+0.9 % [-0.3, +1.9], closure -0.2 % [-0.7, +0.4], height +1.3 % "
                         "[+0.4, +2.3]; it reaches +2.9 % and +4.3 % only at k = 8. Searched "
                         "for percent conifer alone, B7 then B5 come first (60 %, 73 %); for "
                         "height, B5 (47 %).",
                  conclusion="The red edge is chosen, but dropping it costs under 5 % on "
                             "both targets, the registered refutation, because SWIR "
                             "substitutes. Both paths here may use SWIR, so the question E-62 "
                             "asks for a VNIR-only camera is still open: the AVIRIS-NG half "
                             "decides it."),
            Entry("P6a-M1", "measurement", "MEASURED",
                  title="What the fuel family target means",
                  question="Which ground does each fuel family class cover in the pack?",
                  independent="the CFS decision tree on SCANFI v2 2020, development tiles",
                  dependent="class shares, and the closure under the D class",
                  result="D 55 % of labelled pixels, C 21 %, water 13 %, M 11 %, O and S "
                         "none. 82 % of D pixels have closure under 10 %: the tree gives open "
                         "ground the D-1/2 code (A-11), so glacier, rock and tundra are D.",
                  conclusion="The family head mostly separates forest, open ground and water, "
                             "and its skill should be read that way. A separate open class for "
                             "the estimator is proposed in Q35."),
            Entry("P6a-M2", "measurement", "MEASURED",
                  title="What the sweep used",
                  question="How much of the request did the tasks use?",
                  independent="15 GPU tasks on Nibi H100 (80 GB), 12 cores, 32G, 3 h",
                  dependent="wall time, GPU use and memory, job memory",
                  result="47 min median, 52 max; 343-460 fits per task; GPU 92 % median, "
                         "12.6 GB peak; job memory 5.8 GB peak. The first submission failed "
                         "on A100 nodes ('Illegal instruction': the login node's software "
                         "architecture), fixed in make_env.",
                  conclusion="The 3 h request holds with room; the GPU is busy, so a MIG "
                             "slice would slow it. Keep a whole H100 (or A100 with the fix)."),
        ),
    ),
    Phase(
        "P6c", "Snow-off without SWIR (E-60)", "2026-10-29",
        "P6/p6c_snow", "README.md",
        "Nested band searches for a per-observation snow classifier whose last snow date "
        "gives the snow-off date, judged against ECCC climate-station snow on ground (Q33): "
        "915 development station-years, 5 outer folds of 1-degree station blocks x 3 seeds, "
        "run on Nibi. Two arms, SWIR allowed and VNIR only; every nested set in three input "
        "modes, with and without the placeholder sensor noise. Registered before any "
        "snow-off data existed; the frozen 122-station-year test set was not opened.",
        (
            Entry("E-60", "experiment", "REFUTED",
                  result="VNIR only, best set (k = 6, raw + indices, with noise): median "
                         "error 19.5 d, above the registered 7 d. Against the SWIR-allowed "
                         "search at each arm's best k: +3.8 d [+2.0, +5.6], VNIR worse in "
                         "5/5 folds; +5.5 to +6.1 d at k = 3-5 (raw + indices), CIs above "
                         "3 d. SWIR allowed "
                         "reaches 15.7 d. With SWIR, a visible band enters first and B11 "
                         "(60 %) or B12 (20 %) second; VNIR-only takes B8A second (73 %). "
                         "Noise moves no number by more than 1.5 d.",
                  conclusion="As registered, a VNIR-only camera does not supply the start-up "
                             "date: both clauses fail. The 7 d clause could not have held for "
                             "any camera (sampling floor 7.5 d, P6c-M1), so the informative "
                             "result is the relative one: SWIR1 buys about 4 days of snow-off "
                             "accuracy at this estimator, which counts toward the SWIR chain "
                             "in P12. Half the remaining error is the classifier, not the "
                             "bands."),
            Entry("P6c-M1", "measurement", "MEASURED",
                  title="The sampling floor",
                  question="How close can any Sentinel-2 snow-off date get to the station's, "
                           "given when clear observations exist?",
                  independent="a perfect per-observation classifier: the station's own "
                              "same-day snow on ground at each clear Sentinel-2 date",
                  dependent="|estimated - station| snow-off date per development station-year",
                  result="Median 7.5 d, p90 33.9 d, within 7 d for 49 % of 913 "
                         "station-years. Clear observations are 5 days apart (median 19 per "
                         "season). Large errors come from spring snowfalls between clear "
                         "dates and stations that report bare ground while the 30 m window "
                         "is still white.",
                  conclusion="E-60's 7 d threshold sat below the floor: it was unattainable "
                             "by construction, which was not checked at registration. The "
                             "best band set (15.7 d) leaves about 8 d to the classifier and "
                             "the point-versus-window mismatch, the target for E-18's version "
                             "of the estimator."),
            Entry("P6c-M2", "measurement", "MEASURED",
                  title="What the sweep used",
                  question="How much of the request did the tasks use?",
                  independent="15 CPU tasks on Nibi, 8 cores, 8G, 2 h requested",
                  dependent="wall time per task",
                  result="4.4 min median, 5.6 min max; 110-149 fits per task.",
                  conclusion="The request drops to 0:30:00, which keeps the <= 3 h bin "
                             "with room for a larger grid."),
            Entry("P6c-M3", "measurement", "MEASURED",
                  title="Early or late?",
                  question="Do the band-set estimates miss the station date early or late?",
                  independent="the signed-error rerun (20261029-1426, all 15 tasks; band paths "
                              "and absolute errors identical to the first run); raw + "
                              "indices, with noise",
                  dependent="estimate - station per station-year: median, and the shares "
                            "early and late, overall and by more than 7 days",
                  result="Both ways. SWIR allowed, k = 6: median -1.8 d [-4.5, +1.3]; early "
                         "52 %, late 47 %; more than 7 d early 39 %, late 30 %. VNIR-only "
                         "drifts late with more bands (+1.8 d at k = 6; 39 % late by more "
                         "than 7 d). The perfect classifier is early 70 % and late by more "
                         "than 7 d only 7 %.",
                  conclusion="The early misses are the sampling floor: last snowfalls between "
                             "clear scenes. The late misses are the classifier, calling snow "
                             "the station no longer reports, and VNIR-only does it more. A "
                             "better snow classifier attacks the late tail; more frequent "
                             "clear scenes attack the early one."),
        ),
    ),
    Phase(
        "P6a-HS-prov", "AVIRIS-NG band searches, provisional run (void)", "2026-10-30",
        "P6/p6a_hs_provisional", "README.md",
        "Nested band searches on 21 of 42 AVIRIS-NG lines: VNIR, VNIR without red edge, and "
        "SWIR on standard and extended InGaAs, 5 folds of line groups x 3 seeds, on Nibi. "
        "No band set beat the training mean, which led to a fault in our ingest: every label "
        "came from the wrong ground. The run says nothing about bands. Fixed and repacked; "
        "the sweep has to be rerun.",
        (
            Entry("E-61", "experiment", "PENDING",
                  result="Not tested. Combined skill -0.05 to -0.02 in both SWIR arms at every "
                         "k, against labels sampled from the wrong ground.",
                  conclusion="Rerun on aviris_v2 with all five arms and all folds. "
                             "hs_v2_check confirms the fix: every reference set scores 0.28-0.30."),
            Entry("E-62", "experiment", "PENDING",
                  result="Not tested. Combined skill -0.02 to -0.01 in both VNIR arms at every "
                         "k, for the same reason.",
                  conclusion="Rerun on aviris_v2. E-62's Sentinel-2 half (P6a) stands."),
            Entry("P6hs-C1", "check", "FIXED",
                  title="Do the labels describe the pixels?",
                  question="Each line's pixels fall inside its ABoVE flight outline, and NDVI "
                           "ranks with SCANFI closure within a line.",
                  independent="pack v1 (north-up positions) vs pack v2 (each line's map-info "
                              "rotation)",
                  dependent="share of pixels inside the outline; Spearman rho of NDVI with "
                            "closure, height and percent conifer within each line",
                  result="Failed on v1: 0.1-38 % inside, median rho -0.03 with closure. The "
                         "ingest ignored the map info's rotation. Pack v2: 95-100 % inside, "
                         "median rho +0.44 closure, +0.35 height, -0.38 percent conifer.",
                  conclusion="Rotation is now read at ingest, and 30 of 31 headers were "
                             "recovered from the archives without downloading the images. The "
                             "packer stops if a line leaves its outline. No check compared "
                             "labels with spectra before this sweep, which cost a sweep."),
            Entry("P6hs-M1", "measurement", "MEASURED",
                  title="What the sweep used",
                  question="How much of the request did the tasks use?",
                  independent="57 GPU tasks on Nibi, 3 h requested",
                  dependent="wall time per task",
                  result="VNIR 46 min median, no red edge 42, standard InGaAs 35, extended "
                         "InGaAs 69 (72 max); 780-1,773 fits per task.",
                  conclusion="The 3 h request holds for the rerun: evaluation fits are a fixed "
                             "3,000 steps, so the larger pack should not lengthen them."),
        ),
    ),
    Phase(
        "P6a-HS-v2", "AVIRIS-NG band searches, corrected pack, partial sweep", "2026-11-01",
        "P6/p6a_hs_v2_provisional", "README.md",
        "The same search on the rotated pack: 31 of 42 lines, SCANFI labels. 51 of 75 tasks "
        "finished, and arms finished different folds, so arms are compared only on folds they "
        "share. A first look, not the final sweep.",
        (
            Entry("E-61", "experiment", "PENDING",
                  result="Not decided. Extended InGaAs removes more RMSE than standard on 6 runs "
                         "from folds 1 and 3: +0.35 % conifer, +0.53 % closure, +0.28 m height. "
                         "Extended's search did not finish on folds 0, 2, 4.",
                  conclusion="Two folds are too few for a verdict. Decide on the 42-line sweep."),
            Entry("E-62", "experiment", "PENDING",
                  result="Not tested: the VNIR and no-red-edge arms share no fold. A 700-760 nm "
                         "band is in 9/9 best 6-band VNIR sets.",
                  conclusion="Decide on the 42-line sweep."),
            Entry("P6hsv2-M1", "measurement", "MEASURED",
                  title="What SWIR adds on shared folds",
                  question="How far above the fixed VNIR set does each set score on the same runs?",
                  independent="band set, on folds 0, 2, 4 (9 runs) and folds 1, 3 (6 runs)",
                  dependent="combined skill with noise, against SCANFI, above the fixed VNIR",
                  result="Sentinel-2 +0.015 and +0.031; config C +0.006 and +0.034; config A "
                         "+0.002 and +0.012; config B -0.006 and +0.015; searched VNIR -0.009 "
                         "(folds 0, 2, 4).",
                  conclusion="SWIR adds a small, fold-dependent amount and the VNIR search adds "
                             "nothing here. The labels come from Landsat SWIR, so whether SWIR "
                             "is favoured waits for hs_plots and hs_lidar."),
            Entry("P6hsv2-M2", "measurement", "MEASURED",
                  title="What the sweep used",
                  question="How much of the request did the tasks use?",
                  independent="13 GPU jobs on Nibi, 3 h requested, six tasks at three at a time",
                  dependent="wall time per task; jobs finished",
                  result="Median minutes: references 28, standard InGaAs 79, no red edge 121, "
                         "VNIR 132, extended InGaAs 155. 8 of 13 jobs timed out; 51 of 75 tasks "
                         "finished.",
                  conclusion="P6hs-M1 was wrong that 3 h would hold. sweep_hs.sh now asks for 6 h. "
                             "Timeouts also cost whole folds per arm, which is what split the "
                             "arms; a single unfinished arm would have been easier to read."),
        ),
    ),
    Phase(
        "P6b", "The 2024-2025 cohort and what CWFIS issued", "2026-10-30",
        "P6/p6b_cohort", "README.md",
        "240 patches, 60 fire and 60 unburned per year, with imagery, labels, weather, fuel, "
        "the CWFIS issued grids and the leaf state from the issued green-up. E-56 compares the "
        "FBP outputs ISSUED by CWFIS with Reconstructed (ours) on 2024, with no training. 2025 "
        "is frozen and was not opened. The pack and the two E-63 training regimes are built.",
        (
            Entry("E-56", "experiment", "PARTIAL",
                  result="2024: HFI AUC 0.834 ISSUED, 0.837 ours with CWFIS 2024 fuel, gap "
                         "-0.003 [-0.060, +0.057], Spearman 0.82 [0.74, 0.88]. SCANFI 2020 "
                         "fuel: gap +0.005 [-0.055, +0.066], rho 0.84. ROS and CFB alike. "
                         "111 of 120 patches paired.",
                  conclusion="On 2024 the falsifier does not fire and rho clears 0.7: our "
                             "reconstruction ranks as operational FBP does. The CI is wider "
                             "than 0.03, and R0 shares CWFIS fuel and green-up, so part of the "
                             "agreement is built in. 2025 waits for P10. Added 2026-11-10: FMC "
                             "matches (median difference 0.00, MAE 0.83 points, rho 0.99, 101 "
                             "patches); the archived 'ft' grid is fire type, not fuel type, so "
                             "the fuel-type share of area cannot be measured; fire type agrees "
                             "on 70 % of the area [65, 76 %], fuel/non-fuel on 89 %. The "
                             "earlier 79/111 family agreement was an artefact and is withdrawn."),
            Entry("E-63", "experiment", "PENDING",
                  result="Pack and regimes built here. Run and read in P6e.",
                  conclusion="Regime B first: its 2024 test is scored before regime A's "
                             "2024 training results are looked at."),
            Entry("P6b-C1", "check", "PASS",
                  title="Is the frozen 2025 set intact and unreachable?",
                  question="All 120 frozen patches have every sidecar, and no training path "
                           "can open them.",
                  independent="the cohort against splits/time_test_v1.json",
                  dependent="sidecars per patch; refusal by bundle.py and open_extra",
                  result="All 240 patches complete after two sea-centred patches took the "
                         "nearest land point. Membership matches the frozen list; both code "
                         "paths refuse time_test.h5, under test.",
                  conclusion="The test set did not shrink, and it stays on this machine."),
        ),
    ),
    Phase(
        "P6d", "The FWI start-up from Sentinel-2 snow-off (E-18)", "2026-10-30",
        "P6/p6d_startup", "README.md",
        "The E-60 snow classifiers, fitted on station truth and applied on Nibi to Sentinel-2 "
        "at the fire patches, date the snow-off per patch (median of 25 points, to D-1). "
        "The codes are recomputed with the Appendix C-2 start-up from that date and scored "
        "against the same rule from ERA5-Land snow and our flat spinup, on 189 development "
        "patches (83 fire). All codes Reconstructed (ours). The frozen test patches were not "
        "opened.",
        (
            Entry("E-18", "experiment", "REFUTED",
                  result="At or above 55 N, against the ERA5 rule. SWIR allowed: median lag-1 "
                         "DC +7.0 %, DC AUC +0.015 [-0.008, +0.040], FWI AUC +0.002 [-0.009, "
                         "+0.013]. VNIR only: DC -20.2 %, FWI AUC -0.042 [-0.086, -0.007], "
                         "DMC -0.126 [-0.221, -0.055], BUI -0.108 [-0.194, -0.045]. Below "
                         "55 N the SWIR-allowed date moves DC +9.6 %, more than above.",
                  conclusion="The falsifier fires for the SWIR-allowed date. The VNIR-only "
                             "date moves DC, so that clause does not fire, but it loses skill, "
                             "the reverse of the prediction. An imagery snow-off date does not "
                             "beat the ERA5 rule, so the operational start-up stays, and SAFARI "
                             "loses nothing by not supplying it (A-41). The gain from fixing "
                             "our flat spinup (DC AUC 0.788 to 0.840) belongs to the rule."),
            Entry("P6d-M1", "measurement", "MEASURED",
                  title="Do the date sources agree?",
                  question="How far is the Sentinel-2 season start from ERA5's?",
                  independent="season start per patch: C-2 from each classifier vs from ERA5 snow",
                  dependent="days between them, where both seasons started",
                  result="SWIR allowed: median -2 d, 10-90 % -11 to +12 d (166 patches). VNIR "
                         "only: median -1 d, 10-90 % -14 to +33 d (161 patches).",
                  conclusion="ERA5's late melt is small here, which is why a better date has "
                             "little to fix. VNIR-only's late tail is E-60's late misses, and "
                             "it costs skill by starting the season weeks late."),
        ),
    ),
    Phase(
        "P6e", "Out-of-time generalisation on 2024 (E-63)", "2026-11-02",
        "P6/p6e_out_of_time", "README.md",
        "Regime B trains and selects on 2019-2023 and scores 2024, 60 fires and 60 unburned "
        "patches it never saw. Regime A adds 2024 to training. 60 fits, none truncated. All "
        "values Reconstructed (ours). 2025 is frozen and was not opened, so hypothesis (b) and "
        "the 2024-2025 reading wait for P10.",
        (
            Entry("E-63", "experiment", "AT RISK",
                  result="2024, CV then 2024. Within: R1 0.719, 0.642; R2 0.695, 0.632. Between: "
                         "R1 0.886, 0.779; R2 0.880, 0.795. Every drop is above 0.05 and every CI "
                         "includes it. R1 - R0: within +0.025 [+0.009, +0.041], between -0.035 "
                         "[-0.095, +0.021].",
                  conclusion="The drop clause does not fire, but the R0 clause does between "
                             "patches, on 2024 alone. Registered on 2024-2025, so open until "
                             "P10. Hypothesis (b) is not tested yet."),
            Entry("P6e-C1", "check", "PASS",
                  title="Does regime B reproduce the earlier sweep?",
                  question="R1 and R2 on the same folds and seeds match slots_v3.",
                  independent="regime B's cross-validation against slots_v3",
                  dependent="within- and between-patch AUC",
                  result="R1 0.719, 0.886 and R2 0.695, 0.880, as slots_v3.",
                  conclusion="The 2024 comparison sits on the same models the earlier results "
                             "came from."),
            Entry("P6e-C2", "check", "PASS",
                  title="Was 2025 left alone?",
                  question="No run scores 2025, and regime A has no 2024 score.",
                  independent="the result files of both regimes",
                  dependent="scores written per year",
                  result="Regime B wrote 2019-2023 and year2024 only. Regime A wrote 2019-2023 "
                         "only.",
                  conclusion="The frozen year is untouched and the reading order held."),
            Entry("P6e-M1", "measurement", "MEASURED",
                  title="How much of the fall is the cohort?",
                  question="R0 has no training. How much does it fall too?",
                  independent="R0, R1, R2 on CV and on 2024",
                  dependent="change in AUC, and the change net of R0's",
                  result="R0 falls -0.064 within and -0.046 between. Net of that, R1 -0.013 "
                         "[-0.035, +0.012] within and -0.062 [-0.136, -0.000] between; R2 +0.001 "
                         "and -0.039 [-0.102, +0.018].",
                  conclusion="The within-patch fall is mostly the cohort. Between patches the "
                             "learned ranking travels worse than the physics."),
            Entry("P6e-M2", "measurement", "MEASURED",
                  title="Skill inside one fuel family",
                  question="How much within-patch skill survives inside a family on 2024?",
                  independent="pixels of C, D, M only",
                  dependent="within-patch AUC, CV then 2024",
                  result="R0: C 0.522, 0.502; D 0.518, 0.512; M 0.541, 0.496. R1: C 0.630, "
                         "0.537; D 0.627, 0.596; M 0.593, 0.527. R2: C 0.593, 0.517; D 0.566, "
                         "0.570; M 0.564, 0.534.",
                  conclusion="Physics barely ranks pixels inside a family in any year, and "
                             "R1's fall there is not the cohort. On an unseen year most "
                             "within-patch skill is fuel type: the stakes on E-35 rise."),
            Entry("P6e-M3", "measurement", "MEASURED",
                  title="Regime A on the 2019-2023 folds",
                  question="Does 2024 in training change the old folds?",
                  independent="regime A against B, same folds and seeds",
                  dependent="within- and between-patch AUC",
                  result="R1 -0.008 [-0.018, +0.001] within, -0.007 [-0.021, +0.006] between; R2 "
                         "-0.005 and -0.003, CIs spanning 0.",
                  conclusion="No detectable effect on the old folds. This does not test (b)."),
        ),
    ),
    Phase(
        "P6a-ext", "Band rankings on labels that owe nothing to Landsat", "2026-11-02",
        "P6/p6a_external_labels", "README.md",
        "The same search against labels not mapped from Landsat: 14,232 ground plots with "
        "Sentinel-2 bands, and 98,586 pixels of ATL08 lidar height with AVIRIS-NG bands. All "
        "tasks finished. No hypothesis was registered for this test (Q35, A-44), so these are "
        "measurements. Frozen data were not transferred.",
        (
            Entry("P6x-C1", "check", "PASS",
                  title="Did the right packs run?",
                  question="Pixels per run match the plots and lidar packs.",
                  independent="result files against pack sizes",
                  dependent="training plus held-out pixels",
                  result="14,232 plots and 98,586 pixels. The labels field reads SCANFI in all "
                         "runs: it is a fixed string in the runner.",
                  conclusion="The right data ran. The field is wrong and should be fixed in the "
                             "runner."),
            Entry("P6x-M1", "measurement", "MEASURED",
                  title="SWIR against ground plots",
                  question="Does SWIR still help when labels are measured, not mapped?",
                  independent="sets added to six VNIR bands, Sentinel-2",
                  dependent="RMSE per target and combined skill, paired, with noise",
                  result="SWIR1: conifer -1.51 % [-1.70, -1.25], height -0.33 m [-0.40, -0.22], "
                         "skill +0.048. SWIR2 -0.99 %, -0.25 m, +0.034. Both -1.78 %, -0.34 m, "
                         "+0.053. All 5/5 folds. NIR first in 15/15, 1610 second in 11/15.",
                  conclusion="SWIR's value is not a Landsat artefact, in forests. SWIR1 does most "
                             "of it: SWIR2 adds +0.005 on top, SWIR1 +0.019 the other way."),
            Entry("P6x-M2", "measurement", "MEASURED",
                  title="SWIR against lidar height",
                  question="Does SWIR help height against ATL08?",
                  independent="fixed sets against six VNIR bands, AVIRIS-NG",
                  dependent="height RMSE, paired, with noise",
                  result="Config B -0.106 m [-0.186, -0.027], Mantis MS + SWIR -0.099, config A "
                         "-0.036, config C -0.087 [-0.184, +0.014]. Against SCANFI height: config "
                         "C -0.131, config B -0.081. Searched sets do not beat fixed VNIR.",
                  conclusion="Same direction and size as SCANFI, so no sign SCANFI inflates "
                             "SWIR for height. Partial: 9 of 37 lines lack ATL08."),
        ),
    ),
    Phase(
        "P6a-HS-v3", "AVIRIS-NG band searches, all lines and folds", "2026-11-02",
        "P6/p6a_hs_v3", "README.md",
        "The full sweep on aviris_v3: 42 lines, 75 of 75 tasks, SCANFI labels, with noise. "
        "aviris_v4 changes only 1.62 % of family labels and none of the three targets E-61 and "
        "E-62 are registered on, so these readings stand until hs_v4 confirms them.",
        (
            Entry("E-61", "experiment", "PARTIAL",
                  result="Extra RMSE removed by extended over standard, k = 4: conifer -0.24 "
                         "[-0.56, +0.08], closure +0.06 [-0.03, +0.17], height +0.04 [-0.01, "
                         "+0.09]. Searches unstable. Config C (1610, 2190) scores best, 0.277, "
                         "and beats searched standard on height by 0.096 m.",
                  conclusion="The falsifier does not fire, for these searches. They did not find "
                             "the best set, so this does not show 2190 nm adds nothing: over "
                             "config A it improves height 0.13 m [0.09, 0.19]. hs_v4 confirms."),
            Entry("E-62", "experiment", "PARTIAL",
                  result="No red edge minus VNIR, k = 6: conifer -1.2 % [-2.9, +0.1], closure "
                         "+2.2 % [-0.3, +5.6]. A 700-760 nm band is in 12/15 best sets.",
                  conclusion="The falsifier fires: without red edge the set is within 5 % on both "
                             "targets. The best sets prefer the band but do not need it. Matches "
                             "the Sentinel-2 half. hs_v4 confirms."),
            Entry("P6hsv3-M1", "measurement", "MEASURED",
                  title="What SWIR adds on AVIRIS-NG against SCANFI",
                  question="How far above fixed VNIR does each set score on the same runs?",
                  independent="reference and searched sets, same folds and seeds",
                  dependent="combined skill and RMSE per target, with noise",
                  result="Fixed VNIR 0.261. Config C +0.016 [-0.000, +0.037], Sentinel-2 +0.013, "
                         "Mantis MS + SWIR +0.012 [+0.006, +0.018], config A +0.007. Closure "
                         "improves in every set; percent conifer in none.",
                  conclusion="A small gain, on closure and height. Ground plots show a much "
                             "larger one on percent conifer: the main open puzzle."),
        ),
    ),
    Phase(
        "P6a-HS-v4", "AVIRIS-NG band searches on the final labels", "2026-11-03",
        "P6/p6a_hs_v4", "README.md",
        "The full sweep on aviris_v4, the A-44 family labels: 42 lines, 75 of 75 tasks, SCANFI "
        "labels, with noise. Replaces hs_v3 as the reading of E-61 and E-62.",
        (
            Entry("E-61", "experiment", "REFUTED",
                  result="Extra RMSE removed by extended over standard, k = 4: conifer -0.26 "
                         "[-0.59, +0.04], closure +0.42 [-0.08, +1.24], height +0.09 m [+0.01, "
                         "+0.23]. The standard search removed no height error (-0.01 m).",
                  conclusion="The falsifier fires on height, by 0.09 m (2 % of RMSE), against a "
                             "degenerate threshold. Lidar does not confirm it: there extended is "
                             "0.05 m worse [-0.11, +0.00] (P6a-ext-v2). 2190 nm over config A "
                             "helps height on both label sources."),
            Entry("E-62", "experiment", "REFUTED",
                  result="No red edge minus VNIR, k = 6: conifer -1.1 % [-2.1, -0.3], closure "
                         "+2.1 % [+0.9, +3.3], height +1.0 % [+0.2, +1.9]. A 700-760 nm band "
                         "is in 15/15 best sets.",
                  conclusion="The falsifier fires: the best sets always take red edge, but "
                             "without it the loss is about 2 %, not 5 %. Same as hs_v3 and the "
                             "Sentinel-2 half."),
            Entry("HS4-M1", "measurement", "MEASURED",
                  title="What SWIR adds on AVIRIS-NG against SCANFI",
                  question="How far above fixed VNIR does each set score on the same runs?",
                  independent="reference and searched sets, same folds and seeds",
                  dependent="combined skill and RMSE per target, with noise",
                  result="Fixed VNIR 0.272. Config C +0.016 [-0.003, +0.042], searched extended "
                         "+0.015 [+0.004, +0.026], Mantis MS + SWIR +0.013 [+0.003, +0.026], "
                         "config A +0.006. Closure improves in every fixed set; percent conifer "
                         "in none.",
                  conclusion="As hs_v3: a small gain, on closure and height. 12 options tie "
                             "within one SE of config C."),
        ),
    ),
    Phase(
        "P6a-ext-v2", "Labels that owe nothing to Landsat, full lidar", "2026-11-03",
        "P6/p6a_external_labels_v2", "README.md",
        "P6a-ext with aviris_lidar_v2: 139,848 lidar pixels in 14 groups from 35 of 37 lines. "
        "Ground plots unchanged. No hypothesis registered (Q35, A-44), so measurements.",
        (
            Entry("X2-C1", "check", "PASS",
                  title="Did the right packs run?",
                  question="Pixels per run match the lidar pack.",
                  independent="result files against pack sizes",
                  dependent="training plus held-out pixels",
                  result="139,848 lidar pixels. The labels field still reads SCANFI: these runs "
                         "predate the runner fix.",
                  conclusion="The right data ran."),
            Entry("X2-M1", "measurement", "MEASURED",
                  title="SWIR against lidar height, full pack",
                  question="Does SWIR help height against ATL08, and do the searches agree?",
                  independent="fixed and searched sets against six VNIR bands, AVIRIS-NG",
                  dependent="height RMSE, paired, with noise",
                  result="Config A -0.040 m [-0.074, -0.020], config B -0.096, config C -0.112 "
                         "[-0.178, -0.049], searched standard k = 4 -0.131 [-0.235, -0.040], "
                         "searched extended -0.082 [-0.163, +0.017]. Extended minus standard "
                         "+0.048 [-0.003, +0.108].",
                  conclusion="SWIR helps lidar height in every set, and standard InGaAs is "
                             "enough. SCANFI's extended-over-standard height gain (E-61) is not "
                             "reproduced on lidar."),
        ),
    ),
    Phase(
        "P6a-v3", "Ecology band searches on the corrected family labels (eco_v3)", "2026-11-04",
        "P6/p6a_ecology_v3", "README.md",
        "eco_v2 repeated on ecology_v3 (A-44: open ground is grass, non-fuel, water or slash, "
        "not D). 15 of 15 tasks, with noise, maps in all three input modes. Replaces eco_v2 as "
        "the Sentinel-2 reading of E-22, E-59 and E-62.",
        (
            Entry("E-22", "experiment", "SUPPORTED",
                  result="First SWIR band at step 1 in 11/15 runs (B12 each time), step 3 in "
                         "the rest; median 1. Closure opens with B12 in 15/15.",
                  conclusion="As eco_v2: SWIR ranks first for structure, far earlier than in "
                             "the fire-outcome search (3.5). SCANFI is Landsat-mapped (Q35); "
                             "independent labels agree on SWIR1 (P6a-ext-v2)."),
            Entry("E-59", "experiment", "MIXED",
                  result="Raw + indices minus raw, combined skill: +0.0030 [+0.0006, +0.0057] "
                         "at k = 8; no CI clears 0 at k <= 4. Indices alone 0.351 against "
                         "raw 0.411 at k = 6.",
                  conclusion="Indices help a little, at large k only. Not worth onboard "
                             "compute on this evidence."),
            Entry("E-62", "experiment", "REFUTED",
                  result="Red edge in 15/15 best 6-band sets. Without B5-B7 at k = 6: "
                         "conifer +0.7 % [-2.0, +2.9], closure -0.9 % [-2.0, +0.5].",
                  conclusion="The falsifier fires on the Sentinel-2 half too: the best sets "
                             "take red edge, but losing it costs under 1 % at k = 6 (2-3 % on "
                             "conifer at k = 7-8)."),
            Entry("V3-M1", "measurement", "MEASURED",
                  title="Which fuel families are told apart?",
                  question="Per-class recall of the estimated family on held-out tiles",
                  independent="family class, combined k = 8, with noise",
                  dependent="recall and precision, pooled over folds and seeds",
                  result="Conifer 0.79, grass 0.86, water 0.96, non-fuel 0.52, deciduous "
                         "0.38, mixedwood 0.30, slash 0.00. Balanced accuracy 0.54 (eco_v2: "
                         "0.73 with open ground in D).",
                  conclusion="Deciduous and mixedwood are mostly called conifer. A "
                             "replace-form fuel slot (E-35) would raise ignition and spread "
                             "where the inventory says aspen."),
        ),
    ),
    Phase(
        "P6f", "LFMC from Sentinel-2 against FBP's equation (E-64, E-29)", "2026-11-04",
        "P6/p6f_lfmc", "README.md",
        "PROSPECT-D + 4SAIL simulation-trained retrievals and empirical index and GP models "
        "against gravimetric LFMC (Globe-LFMC 2017+, development sites: 1,739 records at 37 "
        "sites), 3 seeds, with the placeholder noise model (A-47).",
        (
            Entry("P6f-C1", "check", "PASS",
                  title="Did the right records run, and only those?",
                  question="Same records in every seed; frozen sites absent",
                  independent="the three seeds' predictions",
                  dependent="record keys; site list against lfmc_test_sites_v1",
                  result="1,739 identical records in all seeds; FBP's RMSE 20.6 in each, as it "
                         "must be. The frozen 6 sites never left the machine.",
                  conclusion="The comparison is paired and clean."),
            Entry("E-64", "experiment", "REFUTED",
                  result="Conifer RMSE minus FBP's equation (14.0): simulation GP +26.0 "
                         "[+22.4, +29.3], best empirical +0.6 [-0.1, +1.2]. Simulation minus "
                         "empirical +25.5 [+22.1, +28.4].",
                  conclusion="Neither spectral route beats the equation on conifers; the "
                             "simulation retrieval is biased +31 points, a forward-model and "
                             "prior problem. Conifer LFMC SD is 15.2, so nothing does much "
                             "better than a constant."),
            Entry("E-29", "experiment", "SUPPORTED",
                  result="Jack and red pine, simulation GP RMSE without B12 minus with: +1.7 "
                         "[+0.4, +3.2]; spring +1.7 [+0.1, +3.7], summer +1.4 [+0.0, +2.8]. "
                         "MLP +7.4 [+1.7, +15.6].",
                  conclusion="As registered, but weak: B12 helps a retrieval that is worse "
                             "than a constant. It shows information in the simulated canopy, "
                             "not LFMC recovered from orbit."),
            Entry("P6f-M1", "measurement", "MEASURED",
                  title="What does the noise model do to the simulation retrieval?",
                  question="The same GP trained on noise-free simulations",
                  independent="training noise: the noise model vs none (rule 6)",
                  dependent="conifer RMSE and bias",
                  result="Noise-free 274 (bias +98) against 40 (bias +31) with noise.",
                  conclusion="Without the noise model the retrieval does not transfer to real "
                             "spectra at all."),
            Entry("P6f-M2", "measurement", "MEASURED",
                  title="Who follows the conifer season?",
                  question="RMSE by season; the course at the best-sampled sites",
                  independent="April-June vs July-September; FBP equation, best empirical, "
                              "simulation GP",
                  dependent="RMSE; seasonal curves at Shores #1 and #4 (2018)",
                  result="Spring: empirical 12.7, equation 14.0. Summer: empirical 17.4, "
                         "equation 14.3. The equation dips with the measured spring dip; the "
                         "empirical model is nearly flat.",
                  conclusion="The date-and-place equation carries the seasonal dip that the "
                             "spectra, as modelled here, miss."),
        ),
    ),
    Phase(
        "P8a", "Stage B: FBP spread against CFSDS (E-41)", "2026-11-03",
        "P8/p8a_spread", "README.md",
        "CFSDS fire-days of the development fires, each with FBP ROS from its own weather and "
        "the fuel at its position. Physics only, nothing trained. Frozen fires were not opened.",
        (
            Entry("E-41", "experiment", "PARTIAL",
                  result="Spearman rho 0.54 [0.49, 0.59] over 4,504 fire-days of 70 fires; 0.39 "
                         "[0.34, 0.44] on days with spread; 0.54 within a fire.",
                  conclusion="On development fires the falsifier does not fire: FBP ROS tracks "
                             "daily spread. Test fires wait for P10."),
            Entry("P8a-M1", "measurement", "MEASURED",
                  title="How many fire-days can imagery reach?",
                  question="How many rows lie on a patch with imagery?",
                  independent="CFSDS rows against the 11.2 km patches",
                  dependent="rows on a patch",
                  result="805 of 4,925. P0 counted fires, and all are covered, but fires outgrow "
                         "their patches.",
                  conclusion="E-42 has 805 rows unless fires get new chips."),
        ),
    ),
    Phase(
        "P9", "Stage C: CFFDRS ignition R0 on lightning starts (E-44)", "2026-11-04",
        "P9/p9_ignition", "README.md",
        "NFDB lightning starts of 2017-2024 against controls drawn on the same day near "
        "them and given the start's own weather, so only fuel and leaf state differ inside "
        "a set. Physics only, nothing trained. Development blocks only. A first pass on "
        "2021-2024 (fixed before any score, A-46) was repeated on all years once the "
        "SCANFI 2015 step landed.",
        (
            Entry("P9-C1", "check", "PASS",
                  title="Is the weather really held fixed?",
                  question="Does a weather-only score rank starts against their own controls?",
                  independent="the GLC-X-42 FFMC class",
                  dependent="matched-set AUC",
                  result="0.500 exactly over 1,298 sets (pooled AUC 0.497).",
                  conclusion="Every control carries its start's weather; whatever ranks "
                             "starts inside a set is fuel or leaf state."),
            Entry("E-44", "experiment", "SUPPORTED",
                  result="Matched-set AUC 0.530 [0.513, 0.546] with SCANFI fuel (1,298 sets) "
                         "and 0.523 [0.506, 0.539] with the CWFIS layer before the start "
                         "(1,213 sets). Pooled 0.521 and 0.515. The 2021-2024 first pass "
                         "gave 0.526 and 0.535.",
                  conclusion="R0 is above chance, so the falsifier does not fire, but only "
                             "just: fuel category alone barely separates where lightning "
                             "fires took hold. Test blocks wait for P10."),
            Entry("P9-M1", "measurement", "MEASURED",
                  title="Where does R0's signal come from?",
                  question="Which fuel categories do starts and controls sit on?",
                  independent="Beverly & Wotton category from the SCANFI step before the start",
                  dependent="share of starts and of controls",
                  result="Black spruce/moss 56 % of starts vs 48 % of controls; aspen 22 % "
                         "vs 31 %. Mean P 0.50 and 0.13.",
                  conclusion="R0's edge is the conifer-over-aspen ordering; the other "
                             "categories hold too few points to move it."),
            Entry("P9-M2", "measurement", "MEASURED",
                  title="What did the filter leave?",
                  question="How many points survive the filter?",
                  independent="the A-46 filter",
                  dependent="sets and points kept",
                  result="1,298 sets, 7,194 points. Of 1,499 drawn starts: 44 coarse "
                         "coordinates, 97 burned before D, 36 non-fuel, 20 without imagery, "
                         "4 lost every control.",
                  conclusion="Enough sets for a CI of about +-0.017."),
            Entry("P9-M3", "measurement", "MEASURED",
                  title="Do the two periods agree?",
                  question="Does R0 hold on 2017-2020 alone, with older fuel layers?",
                  independent="period (2017-2020: SCANFI 2015, CWFIS 2014b or 2019)",
                  dependent="matched-set AUC",
                  result="2017-2020 (538 sets): SCANFI 0.536 [0.511, 0.561], CWFIS 0.506 "
                         "[0.484, 0.530] on 507 sets. 2021-2024: SCANFI 0.526, CWFIS 0.535.",
                  conclusion="The SCANFI arm holds in both periods. The CWFIS arm does not "
                             "clear chance on 2017-2020, so the two fuel sources trade "
                             "places by period and neither is read as better."),
        ),
    ),
    Phase(
        "P6f-v2", "Fixing the LFMC forward model, step 1: the reference check", "2026-11-05",
        "P6/p6f_reference", "README.md",
        "James chose to try to fix the forward model behind E-64's +31 bias (A-51). Step 1 "
        "checks our PROSPECT-D + 4SAIL against Feret's R packages on 128 cases from the "
        "lfmc_v1 priors. Step 2, priors narrowed inside each outer fold, is on the cluster "
        "(E-65).",
        (
            Entry("P6f-C2", "check", "PASS",
                  title="Does our forward model reproduce a reference implementation?",
                  question="Leaf and canopy reflectance within 1e-4 of Feret's R prospect "
                           "2.0.1 and prosail 3.2.0, given the same inputs",
                  independent="implementation (Python prosail 2.0.5, R reference)",
                  dependent="largest absolute reflectance difference, 400-2500 nm",
                  result="5e-15 on the leaf and 3e-15 on the canopy once both use the same "
                         "leaf-angle classes. R's PROSPECT coefficients equal ours. The "
                         "original 4SAIL's 13 leaf-angle classes against Python's 18 differ "
                         "by up to 0.0025, at most 0.1 of the atmospheric-residual sigma "
                         "(about 0.3 LFMC points in B11).",
                  conclusion="The code is right, so E-64's bias is not an implementation "
                             "error. The suspects left are the priors (E-65), needles as "
                             "broadleaves, soil-only backgrounds and the turbid canopy."),
            Entry("E-65", "experiment", "MIXED",
                  result="lfmc_v2 (3 seeds, results in P6/p6f_lfmc_v2): narrowed GP RMSE 13.2, "
                         "bias +4.2 on conifers; worse than the stratum mean by +1.09 "
                         "[+0.59, +1.60]; better than FBP by -0.80 [-1.66, -0.01].",
                  conclusion="The bias was the prior; the spectra add nothing beyond it."),
        ),
    ),
    Phase(
        "P7d", "Weather age: one model scored with stale weather (lags_v1)", "2026-11-05",
        "P7/p7d_weather_age", "README.md",
        "E-20 with the rebuilt pack (A-50): every trained fit scored with ALL its 13:00 "
        "weather 1, 2, 3 and 7 days old, and R2 also trained on 7-day-old weather. "
        "r0_scanfi, r2, r2_age7: 35 of 35 fits. Every number is our reconstruction.",
        (
            Entry("E-20", "experiment", "PARTIAL",
                  result="Between patches, R2 loses -0.023 [-0.056, +0.012] at 2 days, "
                         "-0.055 [-0.075, -0.034] at 3 and -0.051 [-0.091, -0.011] at 7; R0 "
                         "(HFI) -0.044, -0.093 and -0.061. Within patches R2 is flat (at most "
                         "-0.002). Training on 7-day-old weather is worse at every age, "
                         "within -0.018 to -0.022 (5/5 folds), and does not recover the "
                         "loss at 7 days.",
                  conclusion="Decay is not flat, so a stale product costs skill: from 3 "
                             "days, about 0.05 AUC between patches. It barely touches the "
                             "within-patch ranking, which rests on fuel. The per-code "
                             "ordering half was not run. For P12 (A-41): weather-dependent "
                             "products belong on the ground with fresh weather; an onboard "
                             "product would be 1-2 days old, where the loss is not yet "
                             "resolved."),
        ),
    ),
    Phase(
        "P7e", "The fuel-side slots from imagery: replace forms (slots_e35)", "2026-11-18",
        "P7/p7e_fuel_slot", "README.md",
        "The ecology estimator (eco_v3, run on the fire packs as eco_fire_v1) replaces the "
        "inventory's fuel type (E-35), percent conifer (E-36) or crown base height (E-37) "
        "inside R2, each with a shuffled twin that scores with another tile's estimate. 9 "
        "configurations x 5 folds x 3 seeds, 135 of 135 fits, v2 pack. Every number is "
        "Reconstructed (ours).",
        (
            Entry("E-35", "experiment", "REFUTED",
                  result="Fuel type from imagery minus R2: within -0.004 [-0.017, +0.010] "
                         "(3/5 folds), between -0.003 [-0.020, +0.013]. Fuel type and % "
                         "conifer: -0.010 [-0.023, +0.003]. The twins lose 0.047 and 0.172, "
                         "so the falsifier (twin gains as much) does not fire.",
                  conclusion="The imagery fuel map is real, aligned information, but it "
                             "ranks burned pixels no better than the pre-fire inventory, "
                             "though it changes the family on about half the pixels (mostly "
                             "to open ground, fuelled as O-1). Refreshing FBP fuel type is "
                             "not a reason to fly the imager on this outcome."),
            Entry("E-36", "experiment", "REFUTED",
                  result="On M-1/M-2 pixels, replace minus R2 +0.011 [-0.001, +0.025] (4/5 "
                         "folds); minus its twin +0.017 [+0.009, +0.024]. All pixels +0.003 "
                         "[-0.002, +0.009]. Imagery raised % conifer there by a median 13.7 "
                         "points.",
                  conclusion="Narrowly refuted: the gain on mixedwood does not clear 0, "
                             "though imagery % conifer beats its twin, as E-57 found for the "
                             "correct form. The closest of the three to a positive result; "
                             "mixedwood is about a fifth of the pixels."),
            Entry("E-37", "experiment", "REFUTED",
                  result="Replace minus R2: within -0.002 [-0.009, +0.006], between +0.003; "
                         "minus its twin +0.000. CBH lowered on 72 % of C and M pixels "
                         "(median ratio 0.66; 18 % at the 0.25 bound).",
                  conclusion="CBH from imagery height (A-53's placeholder form) moves the "
                             "crowning threshold on most crown-fuel pixels but not skill. "
                             "The falsifier (CFB never engages) does not hold (P7: 47 % of "
                             "burnable pixels at the default)."),
            Entry("P7e-M1", "measurement", "MEASURED", title="The twins' saved maps",
                  question="Do the saved slot and fuel maps show what each configuration "
                           "scored with?",
                  independent="real arm vs shuffled twin",
                  dependent="samples.npz fuel_used and slot_* against the twin's permutation",
                  result="Not for twins: run_slots.sample_maps permutes only inside the "
                         "scoring step, and saves fuel_used, slot_* and delta_* from the "
                         "unpermuted batch. A twin's saved fuel map equals its arm's. Its pred "
                         "map and every metric do use the permuted inputs.",
                  conclusion="Metrics are unaffected. Twin slot and fuel maps are not "
                             "drawn or summarised here. The same applies to the twins' "
                             "correction maps in P7 and P7c (E-57's imagery-part SD for the "
                             "twin is the twin's head on the real tile)."),
        ),
    ),
    Phase(
        "P7f", "Station-distance stratification (slots_v2)", "2026-11-10",
        "P7/p7f_station_distance", "README.md",
        "E-17 read from the slot sweep already held: R4 and the PC + FMC + CBH slot arm, each "
        "with its shuffled twin, paired with R2 by fold and seed (15 fits each), stratified "
        "by the development pack's distance to the nearest CWFIS station. No new training.",
        (
            Entry("E-17", "experiment", "REFUTED",
                  result="R4 - R2 between-patch share against station distance: rho +0.04 "
                         "[-0.10, +0.17]; by tercile (< 32 / 32-58 / > 58 km) -0.001, +0.004, "
                         "+0.000. PC + FMC + CBH slots: rho -0.03 [-0.16, +0.09]. Within "
                         "patches also flat (R4 rho -0.10 [-0.33, +0.14]). Twins within "
                         "+-0.004. 193 patches, 83 fires.",
                  conclusion="The imagery increment does not grow with distance from a "
                             "station, as E-52's flat ERA5-station disagreement foretold. The "
                             "mission case cannot rest on compensating for sparse stations; "
                             "it rests on the measured slot and band values (P7, P12). The "
                             "verdict rule moved from within- to between-patch after the "
                             "first readout; both are reported."),
        ),
    ),
    Phase(
        "P7g", "Weather age, one input at a time (lags_v2)", "2026-11-11",
        "P7/p7g_weather_inputs", "README.md",
        "E-20's per-input half: R2 trained once on D-1 weather and scored with "
        "one input (a code, or wind + RH) 2, 3 or 7 days old and every other at "
        "D-1; 15/15 R2 fits and 5 R0 evaluations.",
        (
            Entry("E-20", "experiment", "SUPPORTED",
                  result="Between patches, mean(FFMC, ISI aged) - mean(DC, BUI aged): -0.020 "
                         "[-0.027, -0.012] at 3 days, -0.012 [-0.021, -0.001] at 7 (R0: -0.044, "
                         "-0.027). FFMC alone at 3 days: -0.035.",
                  conclusion="Staleness is an FFMC problem: the slow codes can be a week old at "
                             "almost no cost. Only the FFMC-dependent part of a product needs "
                             "fresh weather (A-41)."),
        ),
    ),
    Phase(
        "P7h", "Latitude-correct day length under R2 (slots_e19)", "2026-11-11",
        "P7/p7h_daylat", "README.md",
        "E-19 re-scoped (A-56): r2_daylat (latitude-correct day length in DMC and "
        "BUI) against r2, 15 fits each, read by latitude band.",
        (
            Entry("E-19", "experiment", "REFUTED",
                  result="Interaction (60-90 N) - (0-55 N), between patches: -0.003 [-0.013, "
                         "+0.005]; overall within -0.001, between -0.003; north band -0.007.",
                  conclusion="Latitude-correct day length adds nothing, least of all in the "
                             "north; the FWI1987 table can stay."),
        ),
    ),
    Phase(
        "P7i", "Legacy band, axis and index sweeps on the v2 pack", "2026-11-11",
        "P7/p7i_legacy_v2", "README.md",
        "A-56: the v1 fire-outcome sweeps re-run on the v2 pack through "
        "sweep_bands.py (tier2-small, 35 epochs, seed 0, the slot sweeps' 5 "
        "folds); 16 arrays, 80/80 folds.",
        (
            Entry("E-1", "experiment", "REFUTED",
                  result="red edge is in the best six (B5, B6 4/5 folds; B7 3/5) but B1 survives "
                         "in 3/5 folds; the score is flat from k=3 (0.694) to k=6 (0.696).",
                  conclusion="Fire outcome ranks VNIR bands weakly; an atmospheric band "
                             "survives."),
            Entry("E-2", "experiment", "REFUTED",
                  result="B11 enters all11's greedy search at k=3, 5, 7, 7 and never in one "
                         "fold.",
                  conclusion="B11 is not an early pick on the fire outcome."),
            Entry("E-3", "experiment", "MIXED",
                  result="forced B11 against vnir at matched k: +0.005 at k=5, +0.003 at k=6, "
                         "every k from 2 to 6 within noise: small, not shown positive.",
                  conclusion="Forcing B11 adds nothing measurable at matched k."),
            Entry("E-4", "experiment", "SUPPORTED",
                  result="B11 alone +0.099 [+0.081, +0.116] above chance and -0.097 [-0.123, "
                         "-0.072] below vnir's k=6.",
                  conclusion="B11 alone carries real signal but is far below VNIR."),
            Entry("E-5", "experiment", "REFUTED",
                  result="single removals cost more than 0.02: B5 0.029 (all11), B2 0.024, B5 "
                         "0.023, B3 0.020 (vnir_swir); B8 and B8A each look worthless, as "
                         "predicted.",
                  conclusion="The pool is less redundant than predicted: single bands can cost "
                             "0.02-0.03."),
            Entry("E-6", "experiment", "REFUTED",
                  result="the k=1 band (B7) is chosen in 3/5 folds: even the top band swings.",
                  conclusion="No band ranking on the fire outcome is stable across folds."),
            Entry("E-7", "experiment", "SUPPORTED",
                  result="40 m -0.004 [-0.007, -0.000], 80 m -0.009 [-0.014, -0.005].",
                  conclusion="40 m costs little; the Mantis MS mode's 32 m is acceptable."),
            Entry("E-10", "experiment", "SUPPORTED",
                  result="noise arm 0.5005 (positional prior 0.0005, about 0.3 % of real skill); "
                         "real bands +0.193.",
                  conclusion="The positional prior is negligible; real bands carry the skill."),
            Entry("E-11", "experiment", "MIXED",
                  result="both beats greenness by +0.016 [+0.001, +0.032] (4/5 folds), but "
                         "moisture is -0.020 [-0.032, -0.007] below greenness rather than level.",
                  conclusion="Greenness and moisture together help; moisture alone is weakest."),
            Entry("E-12", "experiment", "SUPPORTED",
                  result="raw beats greenness (+0.034), moisture (+0.054) and both (+0.018, 5/5 "
                         "folds, 2-SE interval reaching 0).",
                  conclusion="Raw bands beat every index front end."),
            Entry("E-26", "experiment", "SUPPORTED",
                  result="within-fire minus overall +0.040 [+0.028, +0.051], 5/5 folds.",
                  conclusion="Imagery ranks burn inside fires better than across all patches."),
            Entry("E-28", "experiment", "REFUTED",
                  result="rigid SWIR shift costs 0.0001 at 1/4 px, 0.0007 at 1 px and 0.0024 at "
                         "2 px: two pixels cost little, so the rigid-shift risk is retired.",
                  conclusion="Rigid SWIR misregistration up to 2 px costs little at this label."),
        ),
    ),
    Phase(
        "P7j", "The date-only control, learned half (slots_e43)", "2026-11-12",
        "P7/p7j_date_only", "README.md",
        "E-43's learned half: r1_date, R1 on day of year (sin, cos) and latitude only, no "
        "rasters and no weather, 15/15 fits on the slot sweeps' folds; R2 from slots_e19 "
        "for scale.",
        (
            Entry("E-43", "experiment", "SUPPORTED",
                  result="r1_date between-patch AUC 0.537, fold bootstrap [0.512, 0.563], "
                         "group bootstrap [0.486, 0.586]: wholly below the registered 0.60. "
                         "R2 - r1_date +0.343 [+0.271, +0.411].",
                  conclusion="A learner cannot read the pseudo-date rule: dates and latitude "
                             "together reach 0.54, about what P3's single features did. The "
                             "small real signal is at most a tenth of R2's margin over "
                             "chance."),
        ),
    ),
    Phase(
        "P9b", "Ignition learned rungs (ignition_v1)", "2026-11-05",
        "P9/p9b_ignition_rungs", "README.md",
        "E-45: 100 of 100 fits (R0 x2 at seed 0; r1, r2, r2_cwfis, r2_leaf_ablated, r4, "
        "r4_shuffled 15 each). Matched sets of NFDB natural-cause starts and same-day controls, "
        "conditional logistic loss, noise-free (A-48).",
        (
            Entry("E-45", "experiment", "REFUTED",
                  result="r4 - r4_shuffled +0.008 [-0.006, +0.023] (prediction 1 fails); "
                         "r4 - r2 +0.003 [-0.010, +0.016]; r2 - r0 +0.052 [+0.035, +0.068] "
                         "(prediction 2 refuted); r2_leaf_ablated - r2 +0.003 [-0.006, +0.010] "
                         "(prediction 3 inconclusive); r2_cwfis - r2 -0.002. 1,292 sets.",
                  conclusion="Imagery adds no measurable ignition skill beyond the CFFDRS "
                             "inputs, and the leaf-state slot carries none. What lifts ignition "
                             "ranking (0.533 -> 0.586) is learning on fuel and the SCANFI "
                             "structure slots, not the bands."),
        ),
    ),
    Phase(
        "P12a", "Band options: the consensus sets (E-46, Q38)", "2026-11-05",
        "P12/p12_bands", "README.md",
        "The 15 searches per k counted by region (Q38 option 1): Sentinel-2 regions by band "
        "role, AVIRIS-NG SWIR by 50 nm bins. Every consensus set re-scored as a fixed set on "
        "the same folds and seeds (bands_consensus + bands_consensus_v2; hs_consensus).",
        (
            Entry("E-46", "experiment", "SUPPORTED",
                  result="Sentinel-2 consensus stable at k=1 (B12, 11 of 15) and k=5 (B4, B5, "
                         "B8A, B11, B12; weakest region 10 of 15); 6-9 of 15 at the other k. "
                         "Re-scored as fixed sets (2026-11-09, all 8 k, 15/15 each): each is "
                         "within ~2 SE of its own search; stable k=5 is 0.010 +- 0.003 below "
                         "the best (0.4158), only the unstable k=8 ties. AVIRIS-NG: no SWIR "
                         "consensus is stable; the configured standard-InGaAs slots lead every "
                         "standard placement.",
                  conclusion="Red edge (B5) and B11 hold their slots in the stable k=5 set and "
                             "in k=6, so the hypothesis stands. The choice between stable k=5 "
                             "and tied k=8 is James's (A-49)."),
            Entry("E-23", "experiment", "MIXED",
                  result="Best measured standard-InGaAs 4-band set: the configured 1240, 1550, "
                         "1610, 1680 nm (0.2853), the predicted placement, ahead of every "
                         "searched and consensus standard set (best 0.2796); DFA L4 L6 L9 L11 "
                         "within 0.002. The broad searches converge on 1500-1630 nm instead "
                         "(8-9 of 15, not stable), with no band near 1240.",
                  conclusion="The predicted placement holds as the best fixed set; a broad "
                             "search does not recover it, so SWIR filters must be fixed in "
                             "advance, not searched (as Q38). Read 2026-11-11 from hs_v4, "
                             "hs_consensus and sensors_fixed."),
        ),
    ),
    Phase(
        "P12c", "The onboard model's size (E-47, arch_mantis_std)", "2026-11-09",
        "P12/p12_arch", "README.md",
        "TinyEcologyUNet's 12 rungs (base_ch 4-32 x depth 1-3) at B2 B3 B4 B7 B8A, a "
        "Sentinel-2 stand-in for the Mantis standard block CUBICS flies; raw + indices with "
        "noise, eco_v3's folds and seeds, 15 of 15 tasks. Then the same ladder at the "
        "stand-in + B11 and at E-46's k=5 and k=8 sets (15/15 each).",
        (
            Entry("E-47", "experiment", "REFUTED",
                  result="Best rung 32x1 (0.413, 107k params, 65 GMAC/scene); 8x2 is 0.011 +- "
                         "0.002 below, 16x1 0.005 +- 0.001; only base_ch 32 ties. Per head "
                         "8x2 -> 32x1: conifer RMSE 23.7 -> 23.2, closure 13.8 -> 13.5, "
                         "height 4.54 -> 4.44 m. Stand-in 8x2 is 0.004 +- 0.002 below E-46's "
                         "stable SWIR set.",
                  conclusion="Size and board are one decision: 32x1 runs in 0.1 s on the Q8 "
                             "but 138 s on the Q7 at minimal folding; 16x1 fits the Q7 in 35 s. "
                             "Options for James (A-49)."),
        ),
    ),
    Phase(
        "P12d", "VNIR against SWIR: the Mantis cameras' models at every size (hs_arch)",
        "2026-11-10", "P12/p12_vnir_swir", "README.md",
        "E-67 on AVIRIS-NG (hs_v4's folds and seeds): the VNIR standard block, DFA's SWIR "
        "filters L4 L6 L9 L11, and both, each at seven per-pixel model sizes (16x2-256x3), with "
        "noise; 15 of 15 tasks, 64x2 reproducing sensors_fixed exactly. The Sentinel-2 half "
        "(stand-in + B11) is in P12c.",
        (
            Entry("E-67", "experiment", "MIXED",
                  result="(1) VNIR - SWIR +0.032 to +0.042 at every size, lowest CI bound "
                         "+0.001: SUPPORTED. (2) VNIR+SWIR - VNIR at 256x3 +0.032 [-0.002, "
                         "+0.066]: REFUTED narrowly. (3) best minus 64x2: VNIR +0.002, SWIR "
                         "+0.004, both +0.007: REFUTED. (4) Sentinel-2 + B11, best vs best "
                         "+0.013 [+0.010, +0.016]: SUPPORTED.",
                  conclusion="VNIR beats SWIR at every size; SWIR adds +0.025 to +0.033 to VNIR "
                             "at every size; model size changes little on the pixel model. "
                             "SWIR alone is not an option; VNIR or VNIR + SWIR are (A-49)."),
        ),
    ),
    Phase(
        "P6f2", "LFMC with priors narrowed inside each fold (lfmc_v2)", "2026-11-06",
        "P6/p6f_lfmc_v2", "README.md",
        "E-65 (A-51, step 2 of fixing the forward model): the lfmc_v1 simulation pool cut, in "
        "each outer site fold, to the training records' LFMC range by species and season; the "
        "training stratum mean as the control. 3 seeds, complete; every v1 arm reran and "
        "matches v1.",
        (
            Entry("E-65", "experiment", "MIXED",
                  result="Conifers (1,584 records, 31 sites): narrowed GP RMSE 13.2, bias +4.2 "
                         "(1 SUPPORTED); minus the stratum mean +1.09 [+0.59, +1.60] (2 "
                         "REFUTED); minus FBP -0.80 [-1.66, -0.01] (3 SUPPORTED), but the "
                         "stratum mean beats FBP by -1.89 [-2.57, -1.21]; no B12 minus all 10 "
                         "+0.07 [-0.02, +0.21] (4 REFUTED).",
                  conclusion="The +31 bias was the prior. With a right-sized prior the "
                             "spectra add nothing beyond a species-and-season mean, so T1 "
                             "brings no band requirement on current evidence. The mean itself "
                             "beats FBP's equation, an option for G1 that needs only the fuel "
                             "map and the date."),
        ),
    ),
    Phase(
        "P12e", "The Mantis-track onboard model on the Q7 and Q8 (local builds)", "2026-11-11",
        "P12/p12_hw_mantis", "README.md",
        "E-48 on the Mantis track (A-55): 16x1, 32x1 and 32x2 at the real input counts (11 for "
        "the VNIR stand-in, 16 with B11), untrained, through hls4ml, FINN W4A4 (estimate only, "
        "minimal folding and about 6 tiles/s) and the Vitis AI DPU; and E-27, 32x1 at 3, 11, "
        "16, 22 and 96 inputs.",
        (
            Entry("E-48", "experiment", "PARTIAL",
                  result="Mantis track: every candidate fits both boards on these estimates. "
                         "Q8 DPU: one subgraph each, 0.03-0.19 s per scene. Q7 FINN W4A4: "
                         "34.6 s per scene (width 32 folded), largest share 18-46 %. hls4ml: "
                         "217-1424 % of the Q8's BRAM. The general track waits for E-68.",
                  conclusion="The registered prediction holds on the Mantis track: the "
                             "chosen model fits a Q8 at <= 80 %. The Q7 is an option too, "
                             "provisional until a Vivado build sizes FINN's FIFOs. Options "
                             "(A-49): Q8 + DPU at 32x1/32x2, Q7 + FINN at 32x1, Q7 + FINN "
                             "at 16x1."),
            Entry("E-27", "experiment", "REFUTED",
                  result="32x1 from 3 to 96 inputs: FINN BRAM +16 %, LUT +14 %, DPU work "
                         "+42 %, throughput unchanged; 11 to 16 inputs costs 1 BRAM and "
                         "about 80 LUTs.",
                  conclusion="Cost is strongly sub-linear in input channels: the network "
                             "after the first convolution dominates. A wide input, even "
                             "96 HS channels, is cheap on the board; band count is not a "
                             "hardware constraint."),
        ),
    ),
    Phase(
        "P12f", "SWIR2 on the general track (E-68)", "2026-11-11",
        "P12/p12_swir2", "README.md",
        "E-68: the Sentinel-2 consensus sets k=5 and k=8 with and without B12, "
        "each through E-47's 12-size U-Net ladder on eco_v3's folds and seeds "
        "(15/15 each). Not on the Mantis track (A-55).",
        (
            Entry("E-68", "experiment", "REFUTED",
                  result="Best rung without B12 minus with: k=5 -0.0025 [-0.0041, -0.0009]; k=8 "
                         "+0.0001 [-0.0015, +0.0018]. At 8x2: -0.0064 and -0.0062.",
                  conclusion="B12 adds a little to the five-band set and nothing to the "
                             "eight-band set at its best size; its value is largest for "
                             "small models (about 0.006 at 8x2), which is why the band "
                             "searches at 8x2 ranked it first."),
        ),
    ),
    Phase(
        "P12g", "SWIR band placement and spectral resolution (E-24, E-25)", "2026-11-12",
        "P12/p12_swir_res", "README.md",
        "hs_e24_e25 on AVIRIS-NG (aviris_v4), hs_v4's folds and seeds, 64x2, 15/15: the "
        "configured SWIR slots with 1210/20 in place of 1240/20 (E-24), and the custom VNIR "
        "block with all 99 rule-7-clean 5 nm SWIR channels against its 4 SWIR bands (E-25). "
        "The shared sets reproduce sensors_fixed exactly.",
        (
            Entry("E-24", "experiment", "SUPPORTED",
                  result="1210 - 1240: +0.0014 [-0.0037, +0.0065] combined; height -0.014 "
                         "[-0.025, -0.003] (0/5 folds); % conifer +0.016 (ns).",
                  conclusion="The two centres tie on combined skill; 1240 wins height, 1210 "
                             "gains O2 margin. Either is defensible; the choice is an "
                             "option for James (A-49)."),
            Entry("E-25", "experiment", "SUPPORTED",
                  result="99 SWIR channels - 4 bands: +0.0078 [-0.0105, +0.0260], within one "
                         "SE; % conifer +0.038 [+0.008, +0.068]; noise-free +0.003.",
                  conclusion="SWIR hyperspectral buys little over 4 well-placed bands, as "
                             "E-66 found for VNIR; its only clear gain is % conifer. Read at "
                             "64x2 only."),
        ),
    ),
    Phase(
        "P12b", "What each Dragonfly Mantis mode would offer (sensors_v1)", "2026-11-06",
        "P12/p12_sensors", "README.md",
        "E-66 on AVIRIS-NG (aviris_v4), hs_v4's folds and seeds: RGB, the MS standard block "
        "(as published, Q39) and its clean subset, the custom block, all 81 HS channels and 6 "
        "chosen in orbit, SWIR alone (4 of DFA's 10 usable filters), and each MS block with 4 "
        "searched filters. 75 of 75 tasks; spectral only (no SNR published). Follow-up "
        "sensors_fixed: DFA's filters as fixed sets, 15 of 15.",
        (
            Entry("E-66", "experiment", "MIXED",
                  result="(1) custom - standard MS +0.013 [-0.003, +0.029] REFUTED as "
                         "registered; (2) MS custom - SWIR alone +0.047 [+0.026, +0.067] "
                         "SUPPORTED; (3) HS all - MS custom +0.004 [-0.005, +0.014] "
                         "SUPPORTED; (4) MS custom + searched DFA SWIR - MS custom +0.008 "
                         "[-0.000, +0.017] REFUTED as registered; (5) RGB 0.095 below the "
                         "lowest MS row SUPPORTED. At the fixed configured slots SWIR adds "
                         "+0.016 [+0.004, +0.029].",
                  conclusion="MS over SWIR if only one; 6 well-placed bands match 81 HS "
                             "channels; SWIR adds at a fixed filter set but searched per fold "
                             "it loses its gain to search noise. sensors_fixed (2026-11-09): "
                             "DFA's L4 L6 L9 L11 add +0.025 [+0.006, +0.045] to the standard "
                             "block, which then ties the custom block and nears Sentinel-2."),
        ),
    ),
)


def by_pid(pid: str) -> Phase:
    for p in PHASES:
        if p.pid == pid:
            return p
    raise KeyError(pid)
