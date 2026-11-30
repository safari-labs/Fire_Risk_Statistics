"""scripts/make_experiment_qual.py

One qualitative view per experiment, into that experiment's results folder, and
docs/results/QUALITATIVE_INDEX.md listing them. What the view is depends on what
the experiment varies:

    tiles       the output differs pixel by pixel, so the same seeded tiles are
                drawn for every arm
    patch map   the experiment moves one number per patch (a weather code, a
                start date). A tile would be flat, so each patch is a dot at its
                location, coloured by what the experiment changed
    line strips AVIRIS-NG packs hold sampled pixels of each flight line, not
                tiles: held-out pixels are binned along and across the track
    existing    a figure the phase's package already draws for this experiment
    none        nothing spatial to look at; QUAL says why

Reads only what the runs saved. Nothing is trained here, and only development
patches are read: every stem comes from a run's per_patch.csv or samples.npz.

    python scripts/make_experiment_qual.py
    python scripts/make_experiment_qual.py --only E-61 E-62
    python scripts/make_experiment_qual.py --only E-61 E-62 \
        --hs-run narval_results/hs_v3/<run> \
        --hs-pack ../Fire_Risk_Model/data/aviris_v3/dev.npz \
        --hs-out docs/results/P6/p6a_hs_v3
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_results_package as R  # noqa: E402

ROOT = R._ROOT
RESULTS = ROOT / "docs" / "results"
INDEX = RESULTS / "QUALITATIVE_INDEX.md"
START, END = "<!-- qual:start -->", "<!-- qual:end -->"

P2_RUN = ROOT / "runs" / "20261024-1430_cffdrs_r0"
P3_RUN = ROOT / "runs" / "20261024-p3_cffdrs_r0_dated"
E18_RUN = ROOT / "runs" / "20261030-e18_s2_startup"
E56_RUN = ROOT / "runs" / "20261101-e56_cohort_2024_qual"
SLOTS_V2 = ROOT / "narval_results" / "slots_v2" / "7289478"
SLOTS_V3 = ROOT / "narval_results" / "slots_v3" / "20261026-2121"
SLOTS_E35 = ROOT / "narval_results" / "slots_e35" / "20261110-1901"
LAGS_V1 = ROOT / "narval_results" / "lags_v1" / "20261105-1625"
IGN_V1 = ROOT / "narval_results" / "ignition_v1" / "20261105-1625"
HS_RUN = ROOT / "narval_results" / "hs_v2_provisional" / "20261030-1755"
HS_PACK = ROOT.parent / "Fire_Risk_Model" / "data" / "aviris_v2" / "dev.npz"
HS_OUT = RESULTS / "P6/p6a_hs_v2_provisional"
E63_B = ROOT / "narval_results" / "e63_regime_b" / "20261101-2054"
PLOTS_RUN = ROOT / "narval_results" / "hs_plots" / "20261101-2024"
LIDAR_RUN = ROOT / "narval_results" / "hs_lidar" / "20261101-2024"
LIDAR_PACK = ROOT.parent / "Fire_Risk_Model" / "data" / "aviris_lidar_v1" / "dev.npz"
EXT_OUT = RESULTS / "P6/p6a_external_labels"

HS_FAMILIES = ("C", "D", "M", "O", "S", "NF", "WA")
STRIP = (200, 36)       # bins along and across a line
HS_TARGETS = (("family", None, "fuel family", 0, ""), ("pc", 0, "percent conifer (%)", 100, "%"),
              ("closure", 1, "crown closure (%)", 100, "%"),
              ("height", 2, "canopy height (m)", 30, "m"))
HS_SETS = {
    "E-61": (("references", "sentinel2_p6_12band", "Sentinel-2 12 bands"),
             ("references", "config_c/VNIR", "fixed VNIR"),
             ("references", "config_a", "config A"), ("references", "config_b", "config B"),
             ("references", "config_c", "config C"), ("swir_std", "k4", "searched std, k = 4"),
             ("swir_ext", "k4", "searched ext, k = 4")),
    "E-62": (("references", "sentinel2_p6_12band", "Sentinel-2 12 bands"),
             ("references", "config_c/VNIR", "fixed VNIR"),
             ("references", "sensor_mantis_vnir6", "Mantis VNIR 6"),
             ("vnir", "k6", "searched VNIR, k = 6"),
             ("vnir_no_red_edge", "k6", "searched, no red edge, k = 6")),
}


# ---- tiles ----------------------------------------------------------------

def _qual(run: Path, stem: str):
    return np.load(run / "qual" / f"{stem}.npz")


def _seq_cmaps():
    from matplotlib.colors import LinearSegmentedColormap
    return (LinearSegmentedColormap.from_list("seq", ["#151b2b", "#1f4f8f", R.BLUE, "#bcd8fb"]),
            LinearSegmentedColormap.from_list("div", [R.ORANGE, "#5a5f70", R.BLUE]))


def _slot_value(Z, f, key):
    """'cfg:field', or 'cfg:field-cfg2:field' for a change in within-tile rank."""
    if "-" in key:
        a, b = key.split("-")
        return R._pct(_slot_value(Z, f, a)) - R._pct(_slot_value(Z, f, b))
    cfg, field = key.split(":")
    return Z[cfg][f][field][0, 0]


def slot_tiles(run: Path, cols, out: Path, name: str, title: str, caption: str,
               delta_max: float = 30.0, delta_label: str = "correction"):
    """One held-out fire tile per fold (seed 0) for the arms in cols; column
    one is the pack's true colour. cols: (key, label), key as _slot_value."""
    from matplotlib.colors import ListedColormap, TwoSlopeNorm
    plt = R._plt()
    seq, div = _seq_cmaps()
    cfgs = sorted({k.split(":")[0] for key, _ in cols for k in key.split("-")})
    Z = {c: [np.load(run / c / f"f{f}s0" / "samples.npz") for f in range(5)] for c in cfgs}
    cols = [("rgb", "Sentinel-2 true colour"), ("label", "NBAC burned on/after D"), *cols]
    fig, axes = plt.subplots(5, len(cols), figsize=(2.05 * len(cols), 2.2 * 5), facecolor=R.FIG_BG,
                             gridspec_kw={"wspace": 0.04, "hspace": 0.16, "top": 0.9,
                                          "bottom": 0.12})
    im_s = im_d = None
    seq_at, div_at = [], []
    for f in range(5):
        base = Z[cfgs[0]][f]
        stem = str(base["stems"][0])
        for c, (k, lab) in enumerate(cols):
            ax = axes[f, c]
            R._blank(ax)
            if k == "rgb":
                ax.imshow(R._stretch(base["rgb"][0]), interpolation="nearest")
            elif k == "label":
                a = base["label"][0, 0]
                ax.imshow(np.where(a < 0, 2, a),
                          cmap=ListedColormap([R.AX_BG, R.INK_BRIGHT, R.MUTED]), vmin=0, vmax=2,
                          interpolation="nearest")
            else:
                for cfg in {x.split(":")[0] for x in k.split("-")}:
                    assert str(Z[cfg][f]["stems"][0]) == stem, (cfg, f)
                a = _slot_value(Z, f, k)
                if ":delta_" in k:
                    im_d = ax.imshow(np.clip(a, -delta_max, delta_max), cmap=div,
                                     norm=TwoSlopeNorm(0, -delta_max, delta_max),
                                     interpolation="nearest")
                    div_at.append(c)
                elif "-" in k:
                    im_d = ax.imshow(np.clip(a, -0.3, 0.3), cmap=div,
                                     norm=TwoSlopeNorm(0, -0.3, 0.3), interpolation="nearest")
                    div_at.append(c)
                else:
                    im_s = ax.imshow(R._pct(a), cmap=seq, vmin=0, vmax=1, interpolation="nearest")
                    seq_at.append(c)
            if f == 0:
                ax.set_title(lab, color=R.INK, fontsize=8, loc="left")
            if c == 0:
                ax.set_ylabel(f"fold {f}\n" + stem.replace("_fire_tile", "\n"), color=R.INK,
                              fontsize=6.5)
    for im, at, lab in ((im_s, seq_at, "score percentile within the tile"),
                        (im_d, div_at, delta_label)):
        if im is not None:
            a, b = axes[-1, min(at)].get_position(), axes[-1, max(at)].get_position()
            cax = fig.add_axes([a.x0 + 0.005, a.y0 - 0.028, b.x1 - a.x0 - 0.01, 0.008])
            cb = fig.colorbar(im, cax=cax, orientation="horizontal")
            cb.set_label(lab, color=R.INK, fontsize=8)
            cb.ax.tick_params(colors=R.INK, labelsize=7.5)
    fig.suptitle(title, color=R.INK_BRIGHT, x=0.01, y=0.975, ha="left", fontsize=12)
    R._caption(fig, "True colour: the v2 pack's pre-fire composite (S2 SR median, D-45..D-1, "
               "B4/B3/B2). White = burned on or after D; grey = ignored or invalid. Scores as "
               "percentiles within the tile, which is what within-patch AUC ranks. " + caption,
               y=0.025)
    R._save(fig, out, name)


#: Fuel family colours for the replace-form views (index = R.FBP_FAMILIES).
FAMILY_COLOURS = ("#199e70", "#a3c94f", "#3aa0b5", R.AMBER, R.PINK, R.MUTED, "#3967b5")


def replace_tiles(run: Path, cols, out: Path, name: str, title: str, caption: str):
    """One held-out tile per fold (seed 0) for the replace-form arms. cols are
    (kind, label, spec): 'fuel' (cfg, field) as families; 'raw' (cfg, field,
    vmin, vmax, unit); 'pct' cfg, the score as a within-tile percentile;
    'drank' (cfg_a, cfg_b), the change in that percentile."""
    from matplotlib.colors import ListedColormap, TwoSlopeNorm
    from matplotlib.patches import Patch
    plt = R._plt()
    seq, div = _seq_cmaps()

    def used(kind, spec):
        return (spec,) if kind == "pct" else spec[:1] if kind in ("fuel", "raw") else spec
    cfgs = sorted({c for k, _, s in cols for c in used(k, s)})
    Z = {c: [np.load(run / c / f"f{f}s0" / "samples.npz") for f in range(5)] for c in cfgs}
    cols = [("rgb", "Sentinel-2 true colour", None), ("label", "NBAC burned on/after D", None),
            *cols]
    fam_cmap = ListedColormap([R.AX_BG, *FAMILY_COLOURS])
    fig, axes = plt.subplots(5, len(cols), figsize=(2.05 * len(cols), 2.2 * 5),
                             facecolor=R.FIG_BG, gridspec_kw={"wspace": 0.04, "hspace": 0.16,
                                                              "top": 0.9, "bottom": 0.14})
    bars, seen = {}, set()
    for f in range(5):
        base = Z[cfgs[0]][f]
        stem = str(base["stems"][0])
        for c, (kind, lab, spec) in enumerate(cols):
            ax = axes[f, c]
            R._blank(ax)
            if kind == "rgb":
                ax.imshow(R._stretch(base["rgb"][0]), interpolation="nearest")
            elif kind == "label":
                a = base["label"][0, 0]
                ax.imshow(np.where(a < 0, 2, a),
                          cmap=ListedColormap([R.AX_BG, R.INK_BRIGHT, R.MUTED]), vmin=0, vmax=2,
                          interpolation="nearest")
            else:
                for cfg in used(kind, spec):
                    assert str(Z[cfg][f]["stems"][0]) == stem, (cfg, f)
                if kind == "fuel":
                    fam = R.fbp_family(Z[spec[0]][f][spec[1]][0, 0])
                    seen |= set(np.unique(fam[fam >= 0]).tolist())
                    ax.imshow(fam + 1, cmap=fam_cmap, vmin=0, vmax=len(FAMILY_COLOURS),
                              interpolation="nearest")
                elif kind == "raw":
                    cfg, field, lo, hi, unit = spec
                    a = Z[cfg][f][field][0, 0].astype(float)
                    a[base["label"][0, 0] < 0] = np.nan
                    bars[c] = (ax.imshow(a, cmap=seq, vmin=lo, vmax=hi,
                                         interpolation="nearest"), unit)
                elif kind == "pct":
                    bars[c] = (ax.imshow(R._pct(Z[spec][f]["pred"][0, 0]), cmap=seq, vmin=0,
                                         vmax=1, interpolation="nearest"),
                               "score percentile in tile")
                else:
                    a = (R._pct(Z[spec[0]][f]["pred"][0, 0])
                         - R._pct(Z[spec[1]][f]["pred"][0, 0]))
                    bars[c] = (ax.imshow(np.clip(a, -0.3, 0.3), cmap=div,
                                         norm=TwoSlopeNorm(0, -0.3, 0.3),
                                         interpolation="nearest"), "change in percentile")
            if f == 0:
                ax.set_title(lab, color=R.INK, fontsize=8, loc="left")
            if c == 0:
                ax.set_ylabel(f"fold {f}\n" + stem.replace("_fire_tile", "\n"), color=R.INK,
                              fontsize=6.5)
    for c, (im, unit) in bars.items():
        p = axes[-1, c].get_position()
        cax = fig.add_axes([p.x0 + 0.004, p.y0 - 0.026, p.width - 0.008, 0.007])
        cb = fig.colorbar(im, cax=cax, orientation="horizontal")
        cb.set_label(unit, color=R.INK, fontsize=7)
        cb.ax.tick_params(colors=R.INK, labelsize=6.5)
    if seen:
        fig.legend(handles=[Patch(color=FAMILY_COLOURS[i], label=R.FBP_FAMILIES[i])
                            for i in sorted(seen)], loc="lower left", ncol=len(seen),
                   frameon=False, labelcolor=R.INK, fontsize=8, bbox_to_anchor=(0.01, 0.06))
    fig.suptitle(title, color=R.INK_BRIGHT, x=0.01, y=0.975, ha="left", fontsize=12)
    R._caption(fig, "True colour: the v2 pack's pre-fire composite (S2 SR median, D-45..D-1, "
               "B4/B3/B2). White = burned on or after D; grey = ignored or invalid. Scores as "
               "percentiles within the tile, which is what within-patch AUC ranks. Every map "
               "is Reconstructed (ours). " + caption, y=0.03)
    R._save(fig, out, name)


def e21_tiles(out: Path):
    S = json.loads((P3_RUN / "summary.json").read_text())
    R._tile_grid(
        S, P3_RUN, out,
        [("nbac", "NBAC burned"), ("scanfi_tree_2010_fuel", "fuel: SCANFI 2010"),
         ("scanfi_tree_2015_fuel", "fuel: SCANFI 2015"),
         ("scanfi_tree_2020_fuel", "fuel: SCANFI 2020"),
         ("scanfi_tree_2010_hfi", "HFI: SCANFI 2010"),
         ("scanfi_tree_2015_hfi", "HFI: SCANFI 2015"),
         ("scanfi_tree_2020_hfi", "HFI: SCANFI 2020")],
        "E-21  The same tiles under older and newer fuel inventories",
        "White = burned (NBAC). Same dated weather on every row, so differences across the "
        "columns are the inventory's age alone. Reconstructed (ours).",
        name="qual_E-21_inventory_age.png")


def e32_tiles(out: Path):
    S = json.loads((P2_RUN / "summary.json").read_text())
    R._tile_grid(
        S, P2_RUN, out,
        [("nbac", "NBAC burned"), ("cwfis_2019_fuel", "fuel: CWFIS 2019"),
         ("scanfi_tree_prefire_fuel", "fuel: SCANFI pre-fire"),
         ("cwfis_2019_hfi", "R0 HFI: CWFIS 2019"),
         ("scanfi_tree_prefire_hfi", "R0 HFI: SCANFI pre-fire")],
        "E-32  CFFDRS as is: R0 intensity against what burned",
        "White = burned (NBAC). R0 is the FBP equations with no learning, so within a tile only "
        "fuel and slope vary. Reconstructed (ours).", name="qual_E-32_r0.png")


def e33_tiles(out: Path):
    S = json.loads((P2_RUN / "summary.json").read_text())
    R._tile_grid(
        S, P2_RUN, out,
        [("nbac", "NBAC burned"), ("cwfis_2014b_fuel", "fuel: CWFIS 2014b"),
         ("cwfis_2019_fuel", "fuel: CWFIS 2019"), ("cwfis_2024_fuel", "fuel: CWFIS 2024"),
         ("scanfi_tree_prefire_fuel", "fuel: SCANFI pre-fire"),
         ("scanfi_a11_prefire_fuel", "fuel: SCANFI A-11")],
        "E-33  Each fuel inventory on the same tiles",
        "White = burned (NBAC). The CWFIS columns are the published layers, and the 2024 layer is "
        "post-fire on burned ground, which shows as fuel changing inside the burn. The SCANFI "
        "columns are our fuel rules applied to SCANFI.",
        name="qual_E-33_inventories.png")


def e49_tiles(out: Path):
    """Legacy (30 June) against dated weather. Two runs, so not _tile_grid."""
    from matplotlib.colors import LinearSegmentedColormap, ListedColormap, LogNorm
    plt = R._plt()
    S = json.loads((P3_RUN / "summary.json").read_text())
    stems = S["config"]["qual_stems"]
    key = "scanfi_tree_prefire_hfi"
    heat = LinearSegmentedColormap.from_list("heat", ["#241a17", "#8a3a1c", R.ORANGE, "#ffd2a6"])
    titles = ["Sentinel-2 true colour", "NBAC burned", "HFI: legacy, 30-June weather",
              "HFI: dated, D-1 weather"]
    fig, axes = plt.subplots(len(stems), 4, figsize=(2.6 * 4, 2.5 * len(stems)), facecolor=R.FIG_BG,
                             gridspec_kw={"wspace": 0.04, "hspace": 0.2, "top": 0.9,
                                          "bottom": 0.05})
    im, sources = None, set()
    for r, stem in enumerate(stems):
        a, b = _qual(P2_RUN, stem), _qual(P3_RUN, stem)
        sources.add(str(b["rgb_source"]))
        cells = (b["rgb"], b["nbac"], a[key], b[key])
        for c, x in enumerate(cells):
            ax = axes[r, c]
            R._blank(ax)
            if c == 0:
                ax.imshow(x, interpolation="nearest")
                ax.set_ylabel(stem.replace("_fire", ""), color=R.INK, fontsize=7.5)
            elif c == 1:
                ax.imshow(x, cmap=ListedColormap([R.AX_BG, R.INK_BRIGHT]), vmin=0, vmax=1,
                          interpolation="nearest")
            else:
                im = ax.imshow(np.clip(x, 10, None), cmap=heat, norm=LogNorm(10, 30000),
                               interpolation="nearest")
            if r == 0:
                ax.set_title(titles[c], color=R.INK, fontsize=8.5, loc="left")
    cb = fig.colorbar(im, ax=axes[:, 2:], fraction=0.03, pad=0.01)
    cb.set_label("head fire intensity (kW/m, log)", color=R.INK, fontsize=8)
    cb.ax.tick_params(colors=R.INK, labelsize=7.5)
    fig.suptitle("E-49  The same tiles under legacy and dated weather", color=R.INK_BRIGHT, x=0.01,
                 y=0.98, ha="left", fontsize=12)
    R._caption(fig, "True colour: " + "; ".join(sorted(sources)) + ". White = burned (NBAC). "
               "Same fuel in both HFI columns, so only the weather date moves. Reconstructed "
               "(ours).", y=0.0)
    R._save(fig, out, "qual_E-49_weather_date.png")


def e56_tiles(out: Path):
    """Reconstructed tiles beside the issued patch mean. CWFIS grids are held as
    patch statistics, so an issued map cannot be drawn."""
    from matplotlib.colors import LinearSegmentedColormap, ListedColormap, LogNorm
    plt = R._plt()
    S = json.loads((E56_RUN / "summary.json").read_text())
    stems = S["config"]["qual_stems"]
    variant = R.E56_R0[0][0]
    heat = LinearSegmentedColormap.from_list("heat", ["#241a17", "#8a3a1c", R.ORANGE, "#ffd2a6"])
    fam_of = {f: i for i, (_, fs, _) in enumerate(R.FAMILY) for f in fs}
    fam_cmap = ListedColormap([c for _, _, c in R.FAMILY] + [R.AX_BG])
    titles = ["Sentinel-2 true colour", "NBAC burned", "Fuel: CWFIS 2024 layer",
              "HFI: " + R.E56_R0[0][1]]
    fig, axes = plt.subplots(len(stems), 4, figsize=(2.6 * 4 + 1.6, 2.5 * len(stems)),
                             facecolor=R.FIG_BG,
                             gridspec_kw={"wspace": 0.04, "hspace": 0.3, "top": 0.87,
                                          "bottom": 0.07, "left": 0.06, "right": 0.86})
    rows = {r["stem"]: r for r in R._e56_rows(E56_RUN)}
    im, sources = None, set()
    for i, stem in enumerate(stems):
        z = _qual(E56_RUN, stem)
        sources.add(str(z["rgb_source"]) if "rgb_source" in z else "")
        for c in range(4):
            ax = axes[i, c]
            R._blank(ax)
            if c == 0:
                ax.imshow(z["rgb"], interpolation="nearest")
                ax.set_ylabel(stem.replace("_fire", ""), color=R.INK, fontsize=7.5)
            elif c == 1:
                ax.imshow(z["nbac"], cmap=ListedColormap([R.AX_BG, R.INK_BRIGHT]), vmin=0, vmax=1,
                          interpolation="nearest")
            elif c == 2:
                idx = np.vectorize(lambda f: fam_of.get(f, len(R.FAMILY)))(z[f"{variant}_fuel"])
                ax.imshow(idx, cmap=fam_cmap, vmin=-0.5, vmax=len(R.FAMILY) + 0.5,
                          interpolation="nearest")
            else:
                im = ax.imshow(np.clip(z[f"{variant}_hfi"], 10, None), cmap=heat,
                               norm=LogNorm(10, 30000), interpolation="nearest")
                r = rows[stem]
                issued = r["issued"]["hfi"]
                ax.set_xlabel(("no HFI ISSUED by CWFIS for this patch" if np.isnan(issued)
                               else f"ISSUED by CWFIS, patch mean: {issued:,.0f} kW/m")
                              + "\nReconstructed (ours), patch mean: "
                              f"{r['R0'][variant]['hfi']:,.0f} kW/m", color=R.INK, fontsize=7)
            if i == 0:
                ax.set_title(titles[c], color=R.INK, fontsize=8.5, loc="left")
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=n) for n, _, c in R.FAMILY],
               loc="upper left", bbox_to_anchor=(0.01, 0.945), ncol=4, frameon=False,
               labelcolor=R.INK, fontsize=8)
    cb = fig.colorbar(im, cax=fig.add_axes([0.915, 0.3, 0.012, 0.4]))
    cb.set_label("head fire intensity (kW/m, log)", color=R.INK, fontsize=8)
    cb.ax.tick_params(colors=R.INK, labelsize=7.5)
    fig.suptitle("E-56  2024 fire tiles: reconstructed maps beside the issued patch mean",
                 color=R.INK_BRIGHT, x=0.01, y=0.985, ha="left", fontsize=12)
    R._caption(fig, "True colour: " + "; ".join(sorted(s for s in sources if s)) + ". White = "
               "burned (NBAC). The tiles are the evaluator's seeded 2024 fire patches. CWFIS "
               "grids are held as patch statistics, so no issued map exists to draw.", y=0.0)
    R._save(fig, out, "qual_E-56_cohort_tiles.png")


# ---- patch maps -----------------------------------------------------------

def _dev_stems(run: Path) -> list[dict]:
    """One row per development patch of a run: stem, lon, lat."""
    seen = {}
    for r in R._read_csv(run / "per_patch.csv"):
        seen.setdefault(r["stem"], {"stem": r["stem"], "lon": float(r["lon"]),
                                    "lat": float(r["lat"])})
    return list(seen.values())


def _lag(stem: str, variant: str, lag: str, code: str) -> float:
    p = R.PATCHES / f"{stem}_fwi_v2.json"
    if not p.exists():
        return float("nan")
    v = json.loads(p.read_text())["variants"].get(variant)
    x = None if v is None else v["lags"].get(lag, {}).get(code)
    return float("nan") if x is None else float(x)


def _symmetric_max(v: np.ndarray) -> float:
    m = float(np.nanpercentile(np.abs(v), 98))
    return m if m > 0 else 1.0


def patch_map(pos, panels, out: Path, name: str, title: str, caption: str,
              clip: float | None = None, what: str = "patch"):
    """Each patch a dot at its location. panels: (values, label, unit). The
    scale is the 98th percentile of the change, or *clip* when given."""
    plt = R._plt()
    fig, axes = plt.subplots(1, len(panels), figsize=(6.4 * len(panels), 4.7), facecolor=R.FIG_BG,
                             squeeze=False)
    lon, lat = np.array([p["lon"] for p in pos]), np.array([p["lat"] for p in pos])
    shared = clip
    if shared is None and len({u for _, _, u in panels}) == 1:
        shared = max(_symmetric_max(v[np.isfinite(v)]) for v, _, _ in panels)
    for ax, (v, lab, unit) in zip(axes[0], panels, strict=True):
        R._axes(ax, lab, "longitude", "latitude")
        ok = np.isfinite(v)
        m = shared or _symmetric_max(v[ok])
        sc = ax.scatter(lon[ok], lat[ok], c=np.clip(v[ok], -m, m), cmap="RdBu_r", vmin=-m, vmax=m,
                        s=14, edgecolors="none")
        plural = f"{what}es" if what.endswith("ch") else f"{what}s"
        ax.text(0.01, 0.02,
                f"median {np.median(v[ok]):+.2g} {unit}; n = {int(ok.sum())} {plural}",
                transform=ax.transAxes, color=R.INK_BRIGHT, fontsize=8)
        cb = fig.colorbar(sc, ax=ax, fraction=0.035, pad=0.02)
        cb.set_label(unit, color=R.INK, fontsize=8)
        cb.ax.tick_params(colors=R.INK, labelsize=7.5)
    fig.suptitle(title, color=R.INK_BRIGHT, x=0.01, y=1.0, ha="left", fontsize=12)
    fig.tight_layout()
    scale = f"clipped at +/-{clip:g}" if clip else "clipped at the 98th percentile of the change"
    R._caption(fig, f"Each dot is one development {what}. Blue is lower, red higher, {scale}. "
               + caption, y=-0.02)
    R._save(fig, out, name)


def e50_map(out: Path):
    pos = _dev_stems(P3_RUN)
    d = np.array([_lag(p["stem"], "c2_daylat", "1", "dmc") - _lag(p["stem"], "c2", "1", "dmc")
                  for p in pos])
    patch_map(pos, [(d, "DMC at D-1: latitude day length minus 46 N table", "DMC units")], out,
              "qual_E-50_patch_map.png", "E-50  Where latitude-correct day length moves DMC",
              "The change is one number per patch, so a tile would be flat. Reconstructed (ours).")


def e51_map(out: Path):
    pos = _dev_stems(P3_RUN)
    panels = [(np.array([_lag(p["stem"], "c2", "1", c) - _lag(p["stem"], "flat", "1", c)
                         for p in pos]), f"{c.upper()} at D-1: C-2 start-up minus flat spin-up",
               f"{c.upper()} units") for c in ("dc", "dmc")]
    patch_map(pos, panels, out, "qual_E-51_patch_map.png",
              "E-51  Where the operational start-up moves the slow codes",
              "The change is one number per patch, so a tile would be flat. Reconstructed (ours).")


def e52_map(out: Path):
    pos = _dev_stems(P3_RUN)
    d = []
    for p in pos:
        f = R.PATCHES / f"{p['stem']}_station.json"
        v = (json.loads(f.read_text()).get("lags") or {}).get("1") or {} if f.exists() else {}
        d.append(float("nan") if v.get("fwi") is None
                 else float(v["fwi"]) - _lag(p["stem"], "c2", "1", "fwi"))
    patch_map(pos, [(np.array(d), "FWI at D-1: nearest station minus ERA5-Land", "FWI")], out,
              "qual_E-52_patch_map.png", "E-52  Where station and ERA5 weather disagree",
              "Weather is one value per patch, so a tile would be flat. Reconstructed (ours) from "
              "both sources.")


def e53_map(out: Path):
    pos = _dev_stems(P3_RUN)
    panels = [(np.array([_lag(p["stem"], "c2", "7", c) - _lag(p["stem"], "c2", "1", c)
                         for p in pos]), f"{c.upper()}: 7 days old minus 1 day old", c.upper())
              for c in ("ffmc", "fwi")]
    patch_map(pos, panels, out, "qual_E-53_patch_map.png",
              "E-53  What a week of staleness does to the codes",
              "Weather is one value per patch, so a tile would be flat. Reconstructed (ours).")


def e55_map(out: Path):
    pos = _dev_stems(P3_RUN)
    d = []
    for p in pos:
        f = R.PATCHES / f"{p['stem']}_cwfis_grid.json"
        layers = json.loads(f.read_text())["layers"] if f.exists() else {}
        v = (layers.get("fwi") or {}).get("mean")
        d.append(float("nan") if v is None else float(v) - _lag(p["stem"], "c2", "1", "fwi"))
    patch_map(pos, [(np.array(d), "FWI on D-1: ISSUED by CWFIS minus Reconstructed (ours)", "FWI")],
              out, "qual_E-55_patch_map.png", "E-55  Where the issued FWI and ours disagree",
              "CWFIS grids are held as patch statistics, so no issued map exists to draw at tile "
              "scale. Red = CWFIS issued a higher FWI than our reconstruction.")


def e18_map(out: Path):
    pos = _dev_stems(E18_RUN)
    by = {r["stem"]: r for r in R._e18_patches([p["stem"] for p in pos])}

    def gap(p, arm):
        r = by.get(p["stem"])
        if not r or not r[f"{arm}_start"] or not r["c2_start"]:
            return float("nan")
        return float((np.datetime64(r[f"{arm}_start"]) - np.datetime64(r["c2_start"]))
                     / np.timedelta64(1, "D"))
    panels = [(np.array([gap(p, a) for p in pos]), f"Season start: {n} minus ERA5 snow", "days")
              for a, n, _ in R.E18_ARMS]
    patch_map(pos, panels, out, "qual_E-18_patch_map.png",
              "E-18  Where the Sentinel-2 snow-off date moves the season start",
              "The start date is one value per patch and the run's saved tiles used the ERA5 "
              "start-up, so a tile would show nothing. Red = imagery starts the season later.")


def e56_map(out: Path):
    rows = R._e56_rows(E56_RUN)
    variant = R.E56_R0[0][0]
    use = [r for r in rows if variant in r["R0"]]
    lon = {r["stem"]: r["lon"] for r in _dev_stems(E56_RUN)}
    pos = [{"stem": r["stem"], "lon": lon[r["stem"]], "lat": r["lat"]} for r in use]
    with np.errstate(divide="ignore", invalid="ignore"):
        d = np.array([np.log10(r["R0"][variant]["hfi"] / r["issued"]["hfi"]) for r in use])
    d[~np.isfinite(d)] = np.nan
    patch_map(pos, [(d, "HFI on D-1: log10 (Reconstructed (ours) / ISSUED by CWFIS)",
                     "log10 ratio")],
              out, "qual_E-56_patch_map.png", "E-56  Where our HFI and the issued HFI disagree",
              "2024 patches where both sources give a positive HFI; 2025 is the frozen time test "
              "and is not read. Near-zero values make extreme ratios, hence the fixed clip (a "
              "factor of 30). Red = our reconstruction is above what CWFIS issued.", clip=1.5)


def e17_map(out: Path):
    W = R._Sweep(SLOTS_V2)
    km = R.station_km()
    pos = [{"stem": p, "lon": float(p.split("_")[0]), "lat": float(p.split("_")[1])}
           for p in W.pat]
    between = R._between_share(W, "r4") - R._between_share(W, "r2")
    within = W.within("r4") - W.within("r2")
    patch_map(pos, [(between, "R4 - R2: share of the between-patch AUC", "share"),
                    (within, "R4 - R2: within-patch AUC (fire patches)", "AUC")], out,
              "qual_E-17_patch_map.png",
              "E-17  Where imagery adds to R2, against where the weather stations are thin",
              f"Development patches of slots_v2, paired by fold and seed. Distance to the nearest "
              f"CWFIS station rises northward (median {np.nanmedian(list(km.values())):.0f} km); "
              "if imagery made up for sparse stations, red would gather in the north. "
              "Reconstructed (ours).")


def e63_map(out: Path):
    Y = R._Year2024(E63_B)
    lonlat = {r["stem"]: (float(r["lon"]), float(r["lat"]))
              for r in R._read_csv(R.E63_R0_2024 / "per_patch.csv")}
    pos = [{"stem": p, "lon": lonlat[p][0], "lat": lonlat[p][1]} for p in Y.pat]
    w = np.nanmean(Y.W["r1"], axis=0) - Y.r0_w
    w[~Y.fire] = np.nan
    sign = np.where(Y.fire, 1.0, -1.0)
    rank = (R._rank(Y.S["r1"].mean(axis=0)) - R._rank(np.nan_to_num(Y.r0_s))) / len(Y.pat)
    patch_map(pos, [(w, "Within-patch AUC: R1 minus R0, 2024 fires", "AUC"),
                    (100 * sign * rank, "Between patches: rank gained by R1 over R0, 2024",
                     "percentile points")], out, "qual_E-63_patch_map.png",
              "E-63  Where R1 beats the physics on a year it never saw",
              "Regime B, 15 models averaged; R0 is HFI on SCANFI 2020 fuel; both Reconstructed "
              "(ours). Right: red means R1 moved the patch the right way (fires up, unburned "
              "down). The runs save tiles from 2019-2023 only, so a 2024 tile needs a job. "
              "2025 is frozen and was not opened.")


def _pool_preds(run: Path, arm: str, names: list[str]) -> dict:
    """Held-out predictions over the five folds, seed 0."""
    keep = ("y", "lon", "lat", "line", "group")
    zs = [np.load(p) for p in sorted((run / arm).glob("f*s0/pred.npz"))]
    return {k: np.concatenate([z[k] for z in zs])
            for k in (*keep, *(f"{n}__{t}" for n in names for t in ("pc", "height")))}


def e22_plots_map(out: Path):
    z = _pool_preds(PLOTS_RUN, "references", ["vnir6", "vnir6_swir1"])
    cell = np.round(z["lon"] * 4) / 4 + 1j * np.round(z["lat"] * 4) / 4
    cells, inv, n = np.unique(cell, return_inverse=True, return_counts=True)
    use = n >= 5
    pos = [{"lon": c.real, "lat": c.imag} for c in cells[use]]
    panels = []
    for t, j, lab, unit in (("pc", 0, "percent conifer", "% conifer"),
                            ("height", 2, "height", "m")):
        ok = np.isfinite(z["y"][:, j])
        gain = (np.abs(z[f"vnir6__{t}"] - z["y"][:, j])
                - np.abs(z[f"vnir6_swir1__{t}"] - z["y"][:, j]))
        cnt = np.bincount(inv[ok], minlength=len(cells))
        v = np.bincount(inv[ok], weights=gain[ok], minlength=len(cells)) / np.maximum(cnt, 1)
        panels.append((v[use], f"{lab}: error removed by adding SWIR1", unit))
    patch_map(pos, panels, out, "qual_E-22_plots_map.png",
              "Ground plots  Where SWIR1 helps most against measured labels",
              "A cell is 0.25 degrees with at least 5 held-out plots, seed 0. Red: "
              "adding 1610 nm to six VNIR bands lowers the absolute error against the ground "
              "measurement. Plots have no image tile; each is one point.", what="cell")


def _bin_median(v, idx, bins=40):
    return np.array([np.median(v[idx == b]) if (idx == b).sum() >= 5 else np.nan
                     for b in range(bins)])


def lidar_tracks(out: Path):
    plt = R._plt()
    names = {"config_c/VNIR": ("VNIR 6", R.ORANGE), "config_b": ("config B", R.BLUE)}
    z = _pool_preds(LIDAR_RUN, "references", list(names))
    top = np.argsort(np.bincount(z["line"]))[::-1][:4]
    fig, axes = plt.subplots(len(top), 1, figsize=(11, 2.1 * len(top)), facecolor=R.FIG_BG)
    pack = np.load(LIDAR_PACK)
    ids = pack["line_ids"]
    for ax, line in zip(axes, top, strict=True):
        i = np.flatnonzero((z["line"] == line) & np.isfinite(z["y"][:, 2]))
        cos, origin, vt, _ = strip_axes(z["lon"][i], z["lat"][i])
        s = ((np.column_stack([z["lon"][i] * cos, z["lat"][i]]) - origin) @ vt.T)[:, 0]
        bins = np.linspace(s.min(), s.max(), 41)
        idx = np.clip(np.digitize(s, bins) - 1, 0, 39)
        mid = (bins[:-1] + bins[1:]) / 2 * 111

        R._axes(ax, f"{ids[line]}: {len(i):,} held-out pixels", "", "height (m)")
        ax.plot(mid, _bin_median(z["y"][i, 2], idx), color=R.INK_BRIGHT, lw=2, label="ATL08 lidar")
        for k, (lab, col) in names.items():
            ax.plot(mid, _bin_median(z[f"{k}__height"][i], idx), color=col, lw=1.6, label=lab)
    axes[0].legend(fontsize=7.5, facecolor=R.AX_BG, edgecolor=R.SPINE, labelcolor=R.INK, ncol=3,
                   loc="upper right")
    axes[-1].set_xlabel("distance along the line (km)", color=R.INK, fontsize=8)
    fig.tight_layout()
    R._caption(fig, "Median in 40 bins along each flight line with the most held-out lidar pixels, "
               "seed 0, bins with at least 5 pixels. Lidar covers tracks, not swaths, so a strip "
               "image would be mostly empty.", y=-0.01)
    R._save(fig, out, "qual_lidar_tracks.png")


# ---- AVIRIS-NG line strips ------------------------------------------------

def strip_axes(lon, lat):
    """The track of a line, as (origin, axes, scale ranges), to bin pixels with
    strip_grid. The first principal axis is the track, so a rotated line becomes
    an upright strip. Ranges are the 0.5-99.5 % of the pixels: where a filter
    removed most of a line, a few strays must not squeeze what is left."""
    cos = np.cos(np.radians(lat.mean()))
    xy = np.column_stack([lon * cos, lat])
    origin = xy.mean(axis=0)
    _, _, vt = np.linalg.svd((xy - origin)[:: max(len(xy) // 5000, 1)], full_matrices=False)
    uv = (xy - origin) @ vt.T
    return cos, origin, vt, np.percentile(uv, [0.5, 99.5], axis=0)


def strip_grid(axes, lon, lat, height: int | None = None, width: int | None = None):
    """Along- and across-track bin of each pixel, on one line's strip_axes, so
    every panel of a line shares its bins."""
    cos, origin, vt, (lo, hi) = axes
    uv = (np.column_stack([lon * cos, lat]) - origin) @ vt.T
    f = np.clip((uv - lo) / np.maximum(hi - lo, 1e-12), 0, 1 - 1e-9)
    return (f[:, 0] * (height or STRIP[0])).astype(int), (f[:, 1] * (width or STRIP[1])).astype(int)


def strip_fill(lon, lat) -> float:
    """Share of along-track rows holding a pixel. A line the bright filter cut
    to two far-apart pieces scores low, and its strip would be nearly empty."""
    r, _ = strip_grid(strip_axes(lon, lat), lon, lat)
    return len(np.unique(r)) / STRIP[0]


def strip_mean(r, c, v, shape) -> np.ndarray:
    total, n = np.zeros(shape), np.zeros(shape)
    np.add.at(total, (r, c), v)
    np.add.at(n, (r, c), 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return total / n


def strip_mode(r, c, v, shape, n_class: int) -> np.ndarray:
    n = np.zeros((n_class, *shape))
    np.add.at(n, (v, r, c), 1)
    out = n.argmax(axis=0).astype(float)
    out[n.sum(axis=0) == 0] = np.nan
    return out


def _hs_true_colour(pack, r, c, shape, keep):
    wl = pack["wavelength"]
    out = []
    for nm in (640, 550, 470):
        i = np.flatnonzero(np.abs(wl - nm) <= 15)
        out.append(strip_mean(r, c, pack["spectra"][keep, :][:, i].mean(axis=1), shape))
    return R._stretch(np.nan_to_num(np.stack(out)))


def _strip_cell(ax, p: dict, values, j, vmax, fcmap):
    """Draw a target on a line's bins; the image, for a regression's colour bar."""
    if j is None:
        g = strip_mode(p["r"], p["c"], values.astype(int), STRIP, len(HS_FAMILIES))
        ax.imshow(np.ma.masked_invalid(g), cmap=fcmap, vmin=-0.5, vmax=len(HS_FAMILIES) - 0.5,
                  interpolation="nearest", aspect="auto")
        return None
    g = strip_mean(p["r"], p["c"], values, STRIP)
    return ax.imshow(np.ma.masked_invalid(g), cmap="viridis", vmin=0, vmax=vmax,
                     interpolation="nearest", aspect="auto")


def hs_strips(run: Path, pack_path: Path, out: Path, eid: str) -> list[str]:
    """For each outer fold, one seeded held-out line: label and each set's
    prediction. A set whose fold has not run shows 'not run'."""
    from matplotlib.colors import ListedColormap
    plt = R._plt()
    sets = HS_SETS[eid]
    pack = np.load(pack_path)
    pack = {k: pack[k] for k in ("wavelength", "spectra", "line", "lon", "lat", "line_ids")}
    folds = sorted({int(p.parent.name[1]) for p in run.glob("references/f*s0/pred.npz")})
    picks, rng = [], np.random.default_rng(0)
    for f in folds:
        z = np.load(run / "references" / f"f{f}s0" / "pred.npz")
        lines = np.unique(z["line"])
        full = [x for x in lines if strip_fill(z["lon"][z["line"] == x],
                                               z["lat"][z["line"] == x]) >= 0.5]
        line = int(rng.choice(full or lines))
        i = np.flatnonzero(z["line"] == line)
        axes = strip_axes(z["lon"][i], z["lat"][i])
        r, c = strip_grid(axes, z["lon"][i], z["lat"][i])
        keep = np.flatnonzero(pack["line"] == line)
        rp, cp = strip_grid(axes, pack["lon"][keep], pack["lat"][keep])
        picks.append({"fold": f, "line": line, "i": i, "r": r, "c": c, "y": z["y"][i],
                      "family": z["family"][i],
                      "rgb": _hs_true_colour(pack, rp, cp, STRIP, keep),
                      "group": int(z["group"][i][0])})
    fcmap = ListedColormap([R.ECO_FAMILY_COL[x] for x in HS_FAMILIES])
    made = []
    for tname, j, lab, vmax, unit in HS_TARGETS:
        cols = 2 + len(sets)
        fig, axes = plt.subplots(len(picks), cols, figsize=(1.55 * cols, 4.2 * len(picks)),
                                 facecolor=R.FIG_BG, squeeze=False,
                                 gridspec_kw={"wspace": 0.05, "hspace": 0.12, "top": 0.94,
                                              "bottom": 0.06})
        im = None
        for row, p in enumerate(picks):
            ax = axes[row, 0]
            R._blank(ax)
            ax.imshow(p["rgb"], interpolation="nearest", aspect="auto")
            ax.set_ylabel(f"fold {p['fold']}, group {p['group']}\n"
                          f"{pack['line_ids'][p['line']]}", color=R.INK, fontsize=7)
            ax = axes[row, 1]
            R._blank(ax)
            label = p["family"] if j is None else p["y"][:, j]
            im = _strip_cell(ax, p, label, j, vmax, fcmap) or im
            if row == 0:
                axes[0, 0].set_title("AVIRIS-NG\ntrue colour", color=R.INK_BRIGHT, fontsize=8,
                                     loc="left")
                ax.set_title("SCANFI\nlabel", color=R.INK_BRIGHT, fontsize=8, loc="left")
            for c, (arm, name, title) in enumerate(sets, start=2):
                ax = axes[row, c]
                R._blank(ax)
                if row == 0:
                    ax.set_title(title.replace(", ", ",\n"), color=R.INK_BRIGHT, fontsize=8,
                                 loc="left")
                f = run / arm / f"f{p['fold']}s0" / "pred.npz"
                z = np.load(f) if f.exists() else None
                if z is None or f"{name}__{tname}" not in z.files:
                    ax.text(0.5, 0.5, "not run", color=R.MUTED, ha="center",
                            transform=ax.transAxes, fontsize=8)
                    continue
                pred = z[f"{name}__{tname}"][p["i"]]
                im = _strip_cell(ax, p, pred, j, vmax, fcmap) or im
                score = (f"{np.mean(pred == label):.0%}" if j is None
                         else f"{np.sqrt(np.mean((pred - label) ** 2)):.1f} {unit}")
                ax.text(0.03, 0.01, score, transform=ax.transAxes, color=R.INK_BRIGHT, fontsize=7,
                        bbox={"facecolor": R.FIG_BG, "alpha": 0.75, "lw": 0, "pad": 1.5})
        if j is None:
            handles = [plt.Rectangle((0, 0), 1, 1, color=R.ECO_FAMILY_COL[x]) for x in HS_FAMILIES]
            fig.legend(handles, HS_FAMILIES, loc="lower center", ncol=len(HS_FAMILIES),
                       frameon=False, labelcolor=R.INK, fontsize=8, bbox_to_anchor=(0.5, 0.025))
        else:
            cax = fig.add_axes([0.3, 0.04, 0.4, 0.006])
            cb = fig.colorbar(im, cax=cax, orientation="horizontal")
            cb.set_label(lab, color=R.INK, fontsize=8)
            cb.ax.tick_params(colors=R.INK, labelsize=7)
        fig.suptitle(f"{eid}  {lab}: held-out AVIRIS-NG lines, each band set (seed 0)",
                     color=R.INK_BRIGHT, x=0.01, y=0.975, ha="left", fontsize=11)
        R._caption(fig, "One seeded held-out line per outer fold, from lines whose pixels fill at "
                   "least half the track; track upright, width stretched to be readable. Sampled "
                   "pixels are binned, so this is a strip view, not an "
                   "image. True colour comes from the line's own 640/550/470 nm reflectance: no "
                   "Sentinel-2 view is held for these lines. Bottom left: pixel agreement or RMSE "
                   f"on this line. Compare only within a row. Pack: {pack_path.parent.name}.",
                   y=0.02)
        name = f"qual_{eid}_{tname}.png"
        R._save(fig, out, name)
        made.append(name)
    return made


# ---- phases without a training run: P0, P1, P8a ----------------------------
# Fire_Risk_Model/scripts/python/export_qual_views.py reads the rasters and runs
# the FBP port (physics, nothing trained) into QUAL_VIEWS/qual/*.npz.

QUAL_VIEWS = ROOT / "runs" / "20261103-qual_views"
FUEL_FAMILIES = ("C", "D", "M", "O", "S")


def _code_family(codes: np.ndarray) -> np.ndarray:
    """CWFIS fuel codes -> 0 none, 1-5 = FUEL_FAMILIES. 1-9 conifer, 10-19
    deciduous, 20-29 slash, 30-39 grass, 100-199 non-fuel and water, 400+
    mixedwood (the 2014b, 2019 and 2024 layers share this scheme)."""
    c = np.asarray(codes)
    fam = np.zeros(c.shape, np.int8)
    for k, (lo, hi) in enumerate(((1, 9), (10, 19), (400, 999), (30, 39), (20, 29)), start=1):
        fam[(c >= lo) & (c <= hi)] = k
    return fam


def _family_cmap():
    from matplotlib.colors import ListedColormap
    return ListedColormap([R.AX_BG] + [R.ECO_FAMILY_COL[f] for f in FUEL_FAMILIES])


def _family_legend(fig, y=0.06):
    plt = R._plt()
    names = {"C": "conifer", "D": "deciduous", "M": "mixedwood", "O": "grass", "S": "slash"}
    handles = [plt.Rectangle((0, 0), 1, 1, color=R.ECO_FAMILY_COL[f]) for f in FUEL_FAMILIES]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=R.AX_BG, ec=R.SPINE))
    leg = fig.legend(handles, [names[f] for f in FUEL_FAMILIES] + ["non-fuel, water"],
                     loc="lower center", ncol=6, frameon=False, fontsize=8,
                     bbox_to_anchor=(0.5, y))
    for t in leg.get_texts():
        t.set_color(R.INK)


def p0_inventory(out: Path):
    """P0-2 and P0-3: what each fuel inventory shows on ground that burned."""
    from matplotlib.colors import ListedColormap
    plt = R._plt()
    seq, _ = _seq_cmaps()
    z = np.load(QUAL_VIEWS / "qual" / "p0_inventory.npz")
    cols = (("rgb", "S2 pre-fire composite"), ("nbac", "NBAC burned"),
            ("closure_2015", "SCANFI 2015 closure"), ("closure_2020", "SCANFI 2020 closure"),
            ("closure_2025", "SCANFI 2025 closure"), ("fuel_2019", "CWFIS 2019 fuel"),
            ("fuel_2024", "CWFIS 2024 fuel"))
    n = len(z["stems"])
    fig, axes = plt.subplots(n, len(cols), figsize=(2.05 * len(cols), 2.15 * n),
                             facecolor=R.FIG_BG, gridspec_kw={"wspace": 0.04, "hspace": 0.1,
                                                              "top": 0.92, "bottom": 0.13})
    im = None
    for i in range(n):
        for j, (k, lab) in enumerate(cols):
            ax = axes[i, j]
            R._blank(ax)
            a = z[k][i]
            if k == "rgb":
                ax.imshow(R._stretch(np.moveaxis(a, -1, 0)), interpolation="nearest")
            elif k == "nbac":
                ax.imshow(a, cmap=ListedColormap([R.AX_BG, R.INK_BRIGHT]), vmin=0, vmax=1,
                          interpolation="nearest")
            elif k.startswith("closure"):
                im = ax.imshow(a, cmap=seq, vmin=0, vmax=80, interpolation="nearest")
            else:
                ax.imshow(_code_family(a), cmap=_family_cmap(), vmin=0, vmax=5,
                          interpolation="nearest")
            if i == 0:
                ax.set_title(lab, color=R.INK, fontsize=8, loc="left")
        stem = str(z["stems"][i])
        axes[i, 0].set_ylabel(f"{stem.split('_')[2]} fire\n{stem.rsplit('_', 2)[0]}\n"
                              f"{z['burned_share'][i]:.0%} burned", color=R.INK, fontsize=7)
    a, b = axes[-1, 2].get_position(), axes[-1, 4].get_position()
    cax = fig.add_axes([a.x0 + 0.005, a.y0 - 0.03, b.x1 - a.x0 - 0.01, 0.008])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("SCANFI crown closure (%)", color=R.INK, fontsize=8)
    cb.ax.tick_params(colors=R.INK, labelsize=7.5)
    _family_legend(fig, y=0.02)
    fig.suptitle("P0  Which inventories already show the fire? One development fire per year",
                 color=R.INK_BRIGHT, x=0.01, y=0.975, ha="left", fontsize=12)
    R._caption(fig, "A fire scar in an inventory dated after the fire is leakage: the closure "
               "drop, or the change of fuel family, inside the white NBAC area. SCANFI 2015 is "
               "before every fire; 2020 already shows the 2019-2020 fires; 2025 shows all of "
               "them; CWFIS 2024 has the scars written in (P0-2, P0-3). Fuel codes grouped by "
               "family. Development fires only.", y=0.0)
    R._save(fig, out, "qual_P0_inventory_vintage.png")


def p1_slots(out: Path):
    """P1-3: what each FBP slot moves, mapped over one development patch."""
    from matplotlib.colors import LogNorm, TwoSlopeNorm
    plt = R._plt()
    _, div = _seq_cmaps()
    z = np.load(QUAL_VIEWS / "qual" / "p1_slots.npz")
    base = z["hfi_base"]
    burn = base > 0
    changes = (("hfi_pc0", "percent conifer 0"), ("hfi_pc100", "percent conifer 100"),
               ("hfi_green", "leaves on (green)"), ("hfi_fmc120", "FMC 120 %"))
    fig, axes = plt.subplots(1, 3 + len(changes), figsize=(2.3 * (3 + len(changes)), 3.2),
                             facecolor=R.FIG_BG, gridspec_kw={"wspace": 0.05, "bottom": 0.3})
    for ax in axes:
        R._blank(ax)
    axes[0].imshow(R._stretch(np.moveaxis(z["rgb"][0], -1, 0)), interpolation="nearest")
    axes[0].set_title("S2 pre-fire composite", color=R.INK, fontsize=8, loc="left")
    axes[1].imshow(z["family"], cmap=_family_cmap(), vmin=0, vmax=5, interpolation="nearest")
    axes[1].set_title("fuel (CWFIS 2019)", color=R.INK, fontsize=8, loc="left")
    hm = axes[2].imshow(np.where(burn, base, np.nan), cmap=_seq_cmaps()[0],
                        norm=LogNorm(100, 50000), interpolation="nearest")
    axes[2].set_title("HFI as mapped", color=R.INK, fontsize=8, loc="left")
    dm = None
    for ax, (k, lab) in zip(axes[3:], changes, strict=True):
        d = np.where(burn, np.log10(np.maximum(z[k], 1) / np.maximum(base, 1)), np.nan)
        dm = ax.imshow(np.clip(d, -1, 1), cmap=div, norm=TwoSlopeNorm(0, -1, 1),
                       interpolation="nearest")
        moved = np.nanmean(np.abs(d[burn]) > 0.05)
        ax.set_title(f"{lab}\n{moved:.0%} of pixels move", color=R.INK, fontsize=8, loc="left")
    for im, at, lab in ((hm, (2, 2), "HFI (kW/m, log)"),
                        (dm, (3, len(axes) - 1), "HFI change, log10 (orange = lower)")):
        a, b = axes[at[0]].get_position(), axes[at[1]].get_position()
        cax = fig.add_axes([a.x0 + 0.005, a.y0 - 0.06, b.x1 - a.x0 - 0.01, 0.025])
        cb = fig.colorbar(im, cax=cax, orientation="horizontal")
        cb.set_label(lab, color=R.INK, fontsize=8)
        cb.ax.tick_params(colors=R.INK, labelsize=7.5)
    _family_legend(fig, y=-0.02)
    ffmc, bui, ws = z["weather"]
    fig.suptitle(f"P1  What each slot moves: patch {z['stem']}, day {int(z['doy'])}",
                 color=R.INK_BRIGHT, x=0.01, y=1.02, ha="left", fontsize=12)
    R._caption(fig, f"The ported FBP equations on a reference high-danger day (FFMC {ffmc:.0f}, "
               f"BUI {bui:.0f}, wind {ws:.0f} km/h); the patch's own day was calm, and on a "
               "calm day no slot moves anything. Each change panel moves one slot over the "
               "whole patch and keeps the rest. Percent conifer moves only mixedwood; leaf "
               "state only deciduous and mixedwood. FMC 120 % cuts full crowning from 31 % to "
               "18 % of burnable pixels here, but HFI moves by less than the 12 % (0.05 log10) "
               "a pixel needs to count as moved. Reconstructed (ours).", y=-0.1)
    R._save(fig, out, "qual_P1_slot_maps.png")


def p8a_progression(out: Path):
    """E-41: observed day of burning, and FBP ROS against observed daily
    spread, for the development fires with the most fire-days."""
    plt = R._plt()
    seq, _ = _seq_cmaps()
    z = np.load(QUAL_VIEWS / "qual" / "p8a_progression.npz")
    ids = [str(x) for x in z["ids"]]
    fig, axes = plt.subplots(len(ids), 2, figsize=(12, 3.6 * len(ids)), facecolor=R.FIG_BG,
                             gridspec_kw={"width_ratios": [1, 1.5], "wspace": 0.38,
                                          "hspace": 0.35, "top": 0.915})
    for i, fid in enumerate(ids):
        m, s = axes[i]
        R._blank(m)
        dob = z[f"dob_{i}"]
        x0, x1, y0, y1 = z[f"extent_{i}"]
        im = m.imshow(dob, cmap=seq, extent=(x0, x1, y0, y1), interpolation="nearest")
        px0, py0, px1, py1 = z[f"patch_{i}"]
        m.add_patch(plt.Rectangle((px0, py0), px1 - px0, py1 - py0, fill=False,
                                  ec=R.AMBER, lw=1.6))
        m.set_xlim(min(x0, px0) - 2000, max(x1, px1) + 2000)
        m.set_ylim(min(y0, py0) - 2000, max(y1, py1) + 2000)
        m.set_title(f"fire {fid}: day of burning (CFSDS)", color=R.INK, fontsize=9, loc="left")
        cb = fig.colorbar(im, ax=m, fraction=0.04, pad=0.02)
        cb.set_label("day of year", color=R.INK, fontsize=8)
        cb.ax.tick_params(colors=R.INK, labelsize=7.5)
        days, obs, ros = z[f"days_{i}"], z[f"spread_{i}"], z[f"ros_{i}"]

        def pct(v):
            return (np.argsort(np.argsort(v)) + 0.5) / len(v) * 100

        s.set_facecolor(R.AX_BG)
        for sp in s.spines.values():
            sp.set_color(R.SPINE)
        s.plot(days, pct(obs), color=R.INK_BRIGHT, lw=1.6, marker="o", ms=3,
               label="observed daily spread (CFSDS)")
        s.plot(days, pct(ros), color=R.BLUE, lw=1.6, marker="o", ms=3,
               label="FBP ROS (R0, its own weather)")
        r = np.corrcoef(pct(obs), pct(ros))[0, 1]
        s.set_title(f"{len(days)} fire-days, Spearman {r:.2f}", color=R.INK, fontsize=9,
                    loc="left")
        s.set_ylabel("percentile within the fire", color=R.INK, fontsize=8)
        s.set_ylim(0, 100)
        s.tick_params(colors=R.INK, labelsize=7.5)
        s.grid(color=R.SPINE, lw=0.5)
        if i == len(ids) - 1:
            s.set_xlabel("day of year", color=R.INK, fontsize=8)
    leg = fig.legend(*axes[0, 1].get_legend_handles_labels(), loc="upper right", ncol=2,
                     fontsize=8, frameon=False, bbox_to_anchor=(0.9, 0.975))
    for t in leg.get_texts():
        t.set_color(R.INK)
    fig.suptitle("E-41  FBP spread against observed daily progression: the three development "
                 "fires with the most fire-days", color=R.INK_BRIGHT, x=0.01, y=0.995,
                 ha="left", fontsize=12)
    R._caption(fig, "Left: CFSDS day of burning (kriged from hotspots, 90 m); amber box = the "
               "11.2 km image patch, which is why only 805 of 4,925 fire-days lie on imagery "
               "(P8a-M1). Right: both series as percentiles within the fire, because ROS is "
               "per minute and CFSDS spread per day; Spearman ranks the same way. Fire-days "
               "without weather are left out. Reconstructed (ours).", y=0.0)
    R._save(fig, out, "qual_E-41_progression.png")


def p9_sets(out: Path):
    """E-44: three matched sets, one per outcome (R0 ranked the start above every
    control, tied it, ranked it below), each start beside three of its controls."""
    plt = R._plt()
    z = np.load(QUAL_VIEWS / "qual" / "p9_sets.npz")
    cases = [str(c) for c in z["cases"]]
    rows = list(dict.fromkeys(cases))
    per = max(cases.count(c) for c in rows)
    fig, axes = plt.subplots(len(rows), 2 * per, figsize=(1.75 * 2 * per, 2.25 * len(rows)),
                             facecolor=R.FIG_BG, gridspec_kw={"wspace": 0.04, "hspace": 0.75,
                                                              "top": 0.84, "bottom": 0.14,
                                                              "left": 0.01, "right": 0.99})
    axes = np.atleast_2d(axes)
    for ax in axes.flat:
        R._blank(ax)
    say = {"above": "R0 ranked the start above every control",
           "tied": "R0 tied the start with every control",
           "below": "R0 ranked the start below every control"}
    for i, case in enumerate(rows):
        idx = [k for k, c in enumerate(cases) if c == case]
        for j, k in enumerate(idx):
            a, f = axes[i, 2 * j], axes[i, 2 * j + 1]
            a.imshow(R._stretch(np.moveaxis(z["rgb"][k], -1, 0)), interpolation="nearest")
            f.imshow(_code_family(z["fuel"][k]), cmap=_family_cmap(), vmin=0, vmax=5,
                     interpolation="nearest")
            h, w = z["fuel"][k].shape
            for ax in (a, f):
                ax.add_patch(plt.Rectangle((w // 2 - 2.5, h // 2 - 2.5), 5, 5, fill=False,
                                           ec=R.AMBER, lw=1.4))
            kind = str(z["kinds"][k])
            cat = R.BW_NAMES.get(str(z["cats"][k]), str(z["cats"][k])).replace("\n", " ")
            head = (f"START, {str(z['stems'][k]).split('_')[2]}" if kind == "start"
                    else "control")
            a.set_title(f"{head}\n{cat}, P {z['p'][k]:.2f}",
                        color=R.INK_BRIGHT if kind == "start" else R.INK, fontsize=7.5, loc="left")
        fig.text(0.01, axes[i, 0].get_position().y1 + 0.07, say[case], color=R.AMBER,
                 fontsize=9, ha="left")
    _family_legend(fig, y=0.03)
    fig.suptitle("E-44  Lightning starts and their matched controls, as R0 sees them",
                 color=R.INK_BRIGHT, x=0.01, y=0.975, ha="left", fontsize=12)
    R._caption(fig, "Each pair of panels: the pre-start Sentinel-2 composite (2.56 km) and the "
               "SCANFI fuel family from the step before the start; the amber box is the 100 m "
               "window R0 reads. Controls share the start's day and weather, so only the fuel "
               "category moves P(sustained flaming) (Beverly & Wotton 2007). Sets chosen by "
               "outcome, then at random within it (seed 0). Development blocks only. "
               "Reconstructed (ours).", y=0.0)
    R._save(fig, out, "qual_E-44_sets.png")


def p9b_map(out: Path):
    """E-45: each matched set at its start, coloured by how far learning on the
    CFFDRS inputs (R1) moved the start above its own controls, against R0."""
    S, _ = R._ign_sets(IGN_V1)
    a, b = S["r1"], S["r0_scanfi"]
    sets = sorted(set(a) & set(b))
    pos = [{"lon": float(a[s][2].split("_")[0]), "lat": float(a[s][2].split("_")[1])}
           for s in sets]
    d = np.array([a[s][0] / a[s][1] - b[s][0] / b[s][1] for s in sets])
    patch_map(pos, [(d, "share of controls the start outranks: R1 minus R0", "share")], out,
              "qual_E-45_sets_map.png",
              "E-45  Where learning on the CFFDRS inputs moves the start above its controls",
              "Dots sit at the NFDB start (development blocks only; the "
              "ignition freeze is unread). Red: R1 ranks the start above more of its own "
              "controls than R0 does. R1 uses no imagery. Reconstructed (ours).",
              clip=1.0, what="set")


# ---- the register of views ------------------------------------------------

SV2, SV3 = SLOTS_V2, SLOTS_V3
BUILD = {
    "E-32": lambda: e32_tiles(RESULTS / "P2/p2_r0"),
    "E-33": lambda: e33_tiles(RESULTS / "P2/p2_r0"),
    "E-21": lambda: e21_tiles(RESULTS / "P3/p3_dated"),
    "E-49": lambda: e49_tiles(RESULTS / "P3/p3_dated"),
    "E-50": lambda: e50_map(RESULTS / "P3/p3_dated"),
    "E-51": lambda: e51_map(RESULTS / "P3/p3_dated"),
    "E-52": lambda: e52_map(RESULTS / "P3/p3_dated"),
    "E-53": lambda: e53_map(RESULTS / "P3/p3_dated"),
    "E-55": lambda: e55_map(RESULTS / "P7/p7b_operational"),
    "E-18": lambda: e18_map(RESULTS / "P6/p6d_startup"),
    "E-56": lambda: (e56_map(RESULTS / "P6/p6b_cohort"), e56_tiles(RESULTS / "P6/p6b_cohort")),
    "E-63": lambda: e63_map(RESULTS / "P6/p6e_out_of_time"),
    "E-17": lambda: e17_map(RESULTS / "P7/p7f_station_distance"),
    "P0-3": lambda: p0_inventory(RESULTS / "P0/p0_verify"),
    "P1-3": lambda: p1_slots(RESULTS / "P1/p1_physics"),
    "E-41": lambda: p8a_progression(RESULTS / "P8/p8a_spread"),
    "E-44": lambda: p9_sets(RESULTS / "P9/p9_ignition"),
    "E-45": lambda: p9b_map(RESULTS / "P9/p9b_ignition_rungs"),
    "E-22": lambda: (e22_plots_map(EXT_OUT), lidar_tracks(EXT_OUT)),
    "E-36": lambda: (slot_tiles(
        SV2, [("r2:pred", "R2"), ("r3_pc:pred", "R3 PC"), ("r3_pc:delta_pc", "PC correction"),
              ("r3_pc_shuffled:delta_pc", "twin's correction")], RESULTS / "P7/p7_slots",
        "qual_E-36_pc.png", "E-36  Percent-conifer slot: one held-out tile per fold (seed 0)",
        "Flat orange is real: the correction sits pinned at its -30 bound (see corrections.png). "
        "The twin's imagery is shuffled, so it learns only that constant.",
        delta_label="correction (points)"),
        replace_tiles(
        SLOTS_E35, [("fuel", "fuel: inventory (SCANFI)", ("r3_fuel_replace", "fuel_inventory")),
                    ("raw", "% conifer: inventory", ("r2", "slot_pc", 0, 100, "% conifer")),
                    ("raw", "% conifer: imagery",
                     ("r3_pc_replace", "slot_pc", 0, 100, "% conifer")),
                    ("pct", "R2", "r2"), ("pct", "R3 % conifer from imagery", "r3_pc_replace"),
                    ("drank", "imagery arm minus R2", ("r3_pc_replace", "r2"))],
        RESULTS / "P7/p7e_fuel_slot", "qual_E-36_pc_replace.png",
        "E-36  % conifer replaced by the ecology estimator: one held-out tile per fold (seed 0)",
        "FBP reads % conifer only on M-1/M-2 pixels (teal in the fuel column); elsewhere the "
        "slot is carried but unused.")),
    "E-37": lambda: (slot_tiles(
        SV2, [("r2:pred", "R2"), ("r3_cbh:pred", "R3 CBH"), ("r3_cbh:delta_cbh", "CBH correction"),
              ("r3_cbh_shuffled:delta_cbh", "twin's correction")], RESULTS / "P7/p7_slots",
        "qual_E-37_cbh.png", "E-37  Crown-base-height slot: one held-out tile per fold (seed 0)",
        "The flat blue is real: the correction sits pinned at its +0.7 bound on most tiles (see "
        "corrections.png). The twin's imagery is shuffled, so it learns only that constant.",
        delta_max=0.7, delta_label="correction (log factor)"),
        replace_tiles(
        SLOTS_E35, [("fuel", "fuel: inventory (SCANFI)", ("r3_fuel_replace", "fuel_inventory")),
                    ("raw", "CBH: ST-X-3 default", ("r2", "slot_cbh", 0, 12, "CBH (m)")),
                    ("raw", "CBH: from imagery height",
                     ("r3_cbh_replace", "slot_cbh", 0, 12, "CBH (m)")),
                    ("pct", "R2", "r2"), ("pct", "R3 CBH from imagery", "r3_cbh_replace"),
                    ("drank", "imagery arm minus R2", ("r3_cbh_replace", "r2"))],
        RESULTS / "P7/p7e_fuel_slot", "qual_E-37_cbh_replace.png",
        "E-37  CBH from the ecology estimator's height: one held-out tile per fold (seed 0)",
        "A-53's PLACEHOLDER form: ST-X-3 default x eco height / the fuel's median SCANFI height, "
        "bounded 0.25-4. CBH acts only where FBP can crown (C and M).")),
    "E-35": lambda: replace_tiles(
        SLOTS_E35, [("fuel", "fuel: inventory (SCANFI)", ("r3_fuel_replace", "fuel_inventory")),
                    ("fuel", "fuel: imagery (eco_v3)", ("r3_fuel_replace", "fuel_used")),
                    ("pct", "R2", "r2"), ("pct", "R3 fuel from imagery", "r3_fuel_replace"),
                    ("pct", "shuffled twin", "r3_fuel_replace_shuffled"),
                    ("drank", "imagery arm minus R2", ("r3_fuel_replace", "r2"))],
        RESULTS / "P7/p7e_fuel_slot", "qual_E-35_fuel.png",
        "E-35  Fuel type replaced by the ecology estimator: one held-out tile per fold (seed 0)",
        "A pixel whose estimated family differs from the inventory's takes the family default "
        "(A-45): C-2, D-1/D-2, M-1/M-2 50 %, O-1 (O is open ground: shrub, bryoid or herb under "
        "10 % closure). The twin scores with another tile's estimate; its fuel map is not "
        "drawn because run_slots saves the unpermuted one."),
    "E-20": lambda: (slot_tiles(
        SV2, [("r2:pred", "R2, 1-day codes"), ("r2_lag7:pred", "R2, 7-day codes"),
              ("r2_lag7:pred-r2:pred", "change in rank")], RESULTS / "P7/p7_slots",
        "qual_E-20_staleness.png", "E-20  Staleness: fresh and week-old codes (seed 0)",
        "Last column: within-tile rank with 7-day codes minus 1-day codes.",
        delta_label="change in percentile"),
        slot_tiles(
        LAGS_V1, [("r2:pred", "R2, trained on D-1 weather"),
                  ("r2_age7:pred", "R2, trained 7 days stale"),
                  ("r2_age7:pred-r2:pred", "change in rank")], RESULTS / "P7/p7d_weather_age",
        "qual_E-20_trained_stale.png", "E-20  Training on week-old weather (seed 0)",
        "Both scored with the weather they were trained on (lag 1 and lag 7). Weather is one "
        "value per tile, so within a tile only the learned fuel and slot terms move the rank.",
        delta_label="change in percentile")),
    "E-38": lambda: slot_tiles(
        SV3, [("r2_cwfis:pred", "R2, CWFIS fuel"), ("r3_curing_cwfis:pred", "R3 curing"),
              ("r3_curing_cwfis:delta_curing", "curing correction"),
              ("r3_curing_cwfis_shuffled:delta_curing", "twin's correction")],
        RESULTS / "P7/p7c_slots_v3", "qual_E-38_curing.png",
        "E-38  Curing slot: one held-out tile per fold (seed 0)",
        "Both score columns use CWFIS fuel, so the blocks are that layer's coarse cells. Curing "
        "acts on O-1 grass only, and these tiles hold little of it.",
        delta_label="correction (points)"),
    "E-57": lambda: slot_tiles(
        SV3, [("r2:pred", "R2"), ("r3_pc_offset:pred", "R3 PC, offset"),
              ("r3_pc_offset:delta_pc", "PC: imagery part"),
              ("r3_pc_offset_shuffled:delta_pc", "twin's part")], RESULTS / "P7/p7c_slots_v3",
        "qual_E-57_pc_offset.png", "E-57  PC correction with an imagery-free offset (seed 0)",
        "The PC columns show only the imagery part, without the learned offset.",
        delta_label="imagery part of the PC correction (points)"),
    "E-58": lambda: slot_tiles(
        SV3, [("r1:pred", "R1"), ("r2:pred", "R2 zero start"), ("r2_warm:pred", "R2 from R1"),
              ("r2_lr10:pred", "R2 10x rate")], RESULTS / "P7/p7c_slots_v3",
        "qual_E-58_r2_gap.png", "E-58  Closing R2's gap to R1 (seed 0)",
        "All maps are our models."),
}

#: (experiment, folder, kind, files or reason). "none" states why nothing exists.
QUAL = [
    ("E-32", "P2/p2_r0", "tiles", ["qual_E-32_r0.png", "tiles.png"]),
    ("E-33", "P2/p2_r0", "tiles", ["qual_E-33_inventories.png"]),
    ("E-21", "P3/p3_dated", "tiles", ["qual_E-21_inventory_age.png"]),
    ("E-49", "P3/p3_dated", "tiles", ["qual_E-49_weather_date.png"]),
    ("E-50", "P3/p3_dated", "patch map", ["qual_E-50_patch_map.png"]),
    ("E-51", "P3/p3_dated", "patch map", ["qual_E-51_patch_map.png"]),
    ("E-52", "P3/p3_dated", "patch map", ["qual_E-52_patch_map.png"]),
    ("E-53", "P3/p3_dated", "patch map", ["qual_E-53_patch_map.png"]),
    ("E-43", "P3/p3_dated", "none", "Control on date features alone: it uses no imagery and "
     "produces no per-pixel or per-location output to view."),
    ("E-54", "P4/p4_prefire", "tiles", ["composite_tiles.png"]),
    ("E-34", "P7/p7_slots", "tiles", ["tiles.png"]),
    ("E-36", "P7/p7_slots", "tiles", ["qual_E-36_pc.png"]),
    ("E-37", "P7/p7_slots", "tiles", ["qual_E-37_cbh.png"]),
    ("E-20", "P7/p7_slots", "tiles", ["qual_E-20_staleness.png"]),
    ("E-55", "P7/p7b_operational", "patch map", ["qual_E-55_patch_map.png"]),
    ("E-58", "P7/p7c_slots_v3", "tiles", ["qual_E-58_r2_gap.png"]),
    ("E-57", "P7/p7c_slots_v3", "tiles", ["qual_E-57_pc_offset.png"]),
    ("E-38", "P7/p7c_slots_v3", "tiles", ["qual_E-38_curing.png"]),
    ("E-22", "P6/p6a_ecology", "tiles", ["maps_pc.png", "maps_closure.png", "maps_height.png",
                                      "maps_family.png", "tiles.png"]),
    ("E-59", "P6/p6a_ecology", "none", "NEEDS A JOB: the saved maps use one input mode (raw + "
     "indices). Maps per mode come with eco_v3 (sweep_eco_maps.sh MODE=raw and MODE=indices), "
     "and the package draws them from maps_raw and maps_indices."),
    ("E-22", "P6/p6a_ecology_v3", "tiles", ["maps_pc.png", "maps_closure.png", "maps_height.png",
                                         "maps_family.png", "tiles.png"]),
    ("E-59", "P6/p6a_ecology_v3", "tiles", [f"maps_{t}_{m}.png" for m in ("raw", "indices")
                                         for t in ("pc", "closure", "height", "family")]),
    ("E-62", "P6/p6a_ecology_v3", "tiles", ["maps_pc.png", "maps_closure.png"]),
    ("E-61", "P6/p6a_hs_v4", "line strips", [f"qual_E-61_{t[0]}.png" for t in HS_TARGETS]),
    ("E-62", "P6/p6a_hs_v4", "line strips", [f"qual_E-62_{t[0]}.png" for t in HS_TARGETS]),
    ("E-22", "P6/p6a_external_labels_v2", "cell map and lidar tracks",
     ["qual_E-22_plots_map.png", "qual_lidar_tracks.png"]),
    ("E-62", "P6/p6a_ecology", "tiles", ["maps_family.png"]),
    ("E-60", "P6/p6c_snow", "station map", ["series_map.png", "series.png"]),
    ("E-61", "P6/p6a_hs_v3", "line strips", [f"qual_E-61_{t[0]}.png" for t in HS_TARGETS]),
    ("E-62", "P6/p6a_hs_v3", "line strips", [f"qual_E-62_{t[0]}.png" for t in HS_TARGETS]),
    ("E-22", "P6/p6a_external_labels", "cell map and lidar tracks",
     ["qual_E-22_plots_map.png", "qual_lidar_tracks.png"]),
    ("E-61", "P6/p6a_hs_v2_provisional", "line strips",
     [f"qual_E-61_{t[0]}.png" for t in HS_TARGETS]),
    ("E-62", "P6/p6a_hs_v2_provisional", "line strips",
     [f"qual_E-62_{t[0]}.png" for t in HS_TARGETS]),
    ("E-61", "P6/p6a_hs_provisional", "none", "Void run: its labels came from the wrong "
     "ground (A-40 amendment), so a map would only show that error."),
    ("E-62", "P6/p6a_hs_provisional", "none", "Void run, as E-61 here."),
    ("E-56", "P6/p6b_cohort", "tiles and patch map", ["qual_E-56_cohort_tiles.png",
                                                   "qual_E-56_patch_map.png"]),
    ("E-63", "P6/p6e_out_of_time", "patch map", ["qual_E-63_patch_map.png"]),
    ("E-18", "P6/p6d_startup", "patch map", ["qual_E-18_patch_map.png"]),
    ("E-41", "P8/p8a_spread", "fire progression", ["qual_E-41_progression.png"]),
    ("E-44", "P9/p9_ignition", "matched sets", ["qual_E-44_sets.png"]),
    ("E-45", "P9/p9b_ignition_rungs", "set map", ["qual_E-45_sets_map.png"]),
    ("E-20", "P7/p7d_weather_age", "tiles", ["qual_E-20_trained_stale.png"]),
    ("E-17", "P7/p7f_station_distance", "patch map", ["qual_E-17_patch_map.png"]),
    ("E-46", "P12/p12_bands", "band placement", ["qual_E-46_band_placement.png"]),
    ("E-23", "P12/p12_bands", "band placement", ["qual_E-46_band_placement.png"]),
    ("E-48", "P12/p12_hw_mantis", "existing", ["hw_mantis.png"]),
    ("E-27", "P12/p12_hw_mantis", "existing", ["hw_mantis.png"]),
    ("E-20", "P7/p7g_weather_inputs", "existing", ["weather_inputs.png"]),
    ("E-19", "P7/p7h_daylat", "existing", ["daylat.png"]),
    ("E-1", "P7/p7i_legacy_v2", "existing", ["pool_vnir.png"]),
    ("E-2", "P7/p7i_legacy_v2", "existing", ["pool_all11.png"]),
    ("E-3", "P7/p7i_legacy_v2", "existing", ["matched_k.png"]),
    ("E-4", "P7/p7i_legacy_v2", "existing", ["pool_swir_only.png"]),
    ("E-5", "P7/p7i_legacy_v2", "existing", ["pool_all11.png"]),
    ("E-6", "P7/p7i_legacy_v2", "existing", ["pool_vnir.png"]),
    ("E-7", "P7/p7i_legacy_v2", "existing", ["arms_gsd.png"]),
    ("E-10", "P7/p7i_legacy_v2", "existing", ["arms_neg.png"]),
    ("E-11", "P7/p7i_legacy_v2", "existing", ["arms_idx.png"]),
    ("E-12", "P7/p7i_legacy_v2", "existing", ["arms_idx.png"]),
    ("E-26", "P7/p7i_legacy_v2", "existing", ["arms_cond.png"]),
    ("E-28", "P7/p7i_legacy_v2", "existing", ["shift_tolerance.png"]),
    ("E-68", "P12/p12_swir2", "existing", ["swir2.png"]),
    ("E-43", "P7/p7j_date_only", "existing", ["date_only.png"]),
    ("E-24", "P12/p12_swir_res", "existing", ["swir_res.png"]),
    ("E-25", "P12/p12_swir_res", "existing", ["swir_res.png"]),
    ("P6f-C2", "P6/p6f_reference", "spectra", ["qual_P6f_spectra.png"]),
    ("E-65", "P6/p6f_lfmc_v2", "site series", ["qual_E-64_series.png"]),
    ("E-66", "P12/p12_sensors", "band placement", ["qual_E-66_sensor_bands.png"]),
    ("E-47", "P12/p12_arch", "family confusion", ["qual_E-47_family_confusion.png"]),
    ("E-67", "P12/p12_vnir_swir", "family confusion", ["qual_E-67_family_confusion.png"]),
    ("P0-3", "P0/p0_verify", "tiles", ["qual_P0_inventory_vintage.png"]),
    ("P1-3", "P1/p1_physics", "patch map", ["qual_P1_slot_maps.png"]),
    ("P5-M1", "P5/p5_slotnet", "existing", ["tiles.png"]),
    ("P6hs-C1", "P6/p6a_hs_provisional", "existing", ["placement.png"]),
    ("E-35", "P7/p7e_fuel_slot", "tiles", ["qual_E-35_fuel.png", "slot_change.png"]),
    ("E-36", "P7/p7e_fuel_slot", "tiles", ["qual_E-36_pc_replace.png"]),
    ("E-37", "P7/p7e_fuel_slot", "tiles", ["qual_E-37_cbh_replace.png"]),
    ("E-64", "P6/p6f_lfmc", "site series", ["qual_E-64_series.png", "lfmc_scatter.png"]),
    ("E-29", "P6/p6f_lfmc", "site series", ["qual_E-64_series.png"]),
    ("E-45", "P9/p9_ignition", "none", "PENDING: the ignition sweep has not run (A-48). The view "
     "will be E-44's matched sets with the R4 map and its shuffled twin's."),
]


def _ref_name(ref: str) -> str:
    """An experiment's register name, or a phase entry's title (P0-3, P5-M1)."""
    from safari_bands.experiments import by_id
    from safari_bands.phases import PHASES
    try:
        return by_id(ref).name
    except KeyError:
        return next(e.title for p in PHASES for e in p.entries if e.ref == ref)


def write_index():
    lines = ["# Qualitative output per experiment", "",
             "Generated by `scripts/make_experiment_qual.py`; do not edit by hand.", "",
             "| Experiment | Name | Folder | View | Files or reason |", "|---|---|---|---|---|"]
    for eid, folder, kind, what in QUAL:
        cell = what if isinstance(what, str) else ", ".join(
            f"[{f}]({folder}/{f})" for f in what)
        lines.append(f"| {eid} | {_ref_name(eid)} | [{folder}]({folder}/) | {kind} | {cell} |")
    INDEX.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def write_readmes():
    """One block in each pack's README, replaced on every run."""
    for folder in sorted({q[1] for q in QUAL}):
        p = RESULTS / folder / "README.md"
        if not p.exists():
            continue
        block = [START, "## Qualitative view per experiment", ""]
        for eid, f, kind, what in QUAL:
            if f == folder:
                cell = what if isinstance(what, str) else ", ".join(f"[{x}]({x})" for x in what)
                block.append(f"- **{eid}** {_ref_name(eid)} ({kind}): {cell}")
        block.append(END)
        t = p.read_text(encoding="utf-8")
        body = "\n".join(block)
        if START in t:
            head, rest = t.split(START, 1)
            t = head + body + rest.split(END, 1)[1]
        else:
            t = t.rstrip() + "\n\n" + body + "\n"
        p.write_text(t, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    global LIDAR_RUN, LIDAR_PACK, EXT_OUT
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", nargs="*", default=None, help="experiment ids (default: all)")
    ap.add_argument("--hs-run", type=Path, default=HS_RUN)
    ap.add_argument("--hs-pack", type=Path, default=HS_PACK)
    ap.add_argument("--hs-out", type=Path, default=HS_OUT)
    ap.add_argument("--lidar-run", type=Path, default=LIDAR_RUN, help="E-22: the hs_lidar run")
    ap.add_argument("--lidar-pack", type=Path, default=LIDAR_PACK, help="E-22: its lidar pack")
    ap.add_argument("--ext-out", type=Path, default=EXT_OUT, help="E-22: the P6x package folder")
    args = ap.parse_args(argv)
    LIDAR_RUN, LIDAR_PACK, EXT_OUT = (args.lidar_run.resolve(), args.lidar_pack.resolve(),
                                      args.ext_out.resolve())
    want = set(args.only) if args.only else {*BUILD, *HS_SETS}
    for eid in sorted(want):
        if eid in HS_SETS:
            print(eid, hs_strips(args.hs_run.resolve(), args.hs_pack.resolve(),
                                 args.hs_out.resolve(), eid), flush=True)
        else:
            BUILD[eid]()
            print(eid, "done", flush=True)
    if args.only is None:
        write_index()
        write_readmes()
    return 0


if __name__ == "__main__":
    sys.exit(main())
