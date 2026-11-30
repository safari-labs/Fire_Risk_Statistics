"""scripts/make_e24_e25_package.py

P12g: two fixed-set contrasts on AVIRIS-NG (aviris_v4, hs_v4's folds and seeds), one
Fire_Risk_FW sweep_hs_arch run at 64x2 (the band-search size):

- E-24, 1210 vs 1240 nm: e24_slots_1210 against sensor_mantis_ms_plus_swir. The two
  differ only in 1210/20 against 1240/20 (WorldView-3's centre against Gao's NDWI band).
- E-25, SWIR spectral resolution: e25_vnir6_swir_all (custom VNIR block + every
  rule-7-clean 5 nm channel from 1005 to 1695 nm) against sensor_mantis_ms_plus_swir
  (custom block + 4 SWIR bands).

sensor_mantis_vnir6 (no SWIR) is in the run as the floor. Both shared sets must
reproduce sensors_fixed exactly (the anchor).

    python scripts/make_e24_e25_package.py --run narval_results/hs_e24_e25/20261111-1848

Writes docs/results/P12/p12_swir_res/: T_sets.csv, T_contrasts.csv, T_predictions.csv,
swir_res.png, summary.json, run.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_band_options import mean_se, paired  # noqa: E402

from safari_bands.config.loader import project_root  # noqa: E402

ROOT = project_root()
OUT = ROOT / "docs" / "results" / "P12" / "p12_swir_res"
SENSORS_FIXED = ROOT / "narval_results" / "sensors_fixed" / "20261106-1645"
SIZE = "64x2"
BASE = "sensor_mantis_ms_plus_swir"
SETS = (("sensor_mantis_vnir6", "Custom VNIR block, no SWIR"),
        (BASE, "+ 1240 1550 1610 1680 (configured slots)"),
        ("e24_slots_1210", "+ 1210 1550 1610 1680 (E-24)"),
        ("e25_vnir6_swir_all", "+ 99 rule-7-clean SWIR channels at 5 nm, 1005-1695 (E-25)"))
#: (name, a, b): a - b, paired by (fold, seed).
CONTRASTS = (("E-24: 1210 - 1240", "e24_slots_1210", BASE),
             ("E-25: 99 channels - 4 bands", "e25_vnir6_swir_all", BASE),
             ("4 SWIR bands - none", BASE, "sensor_mantis_vnir6"),
             ("99 SWIR channels - none", "e25_vnir6_swir_all", "sensor_mantis_vnir6"))
HEADS = ("pc", "closure", "height", "family")
E24_BAND = 0.005                    # E-24's registered equivalence band (2026-11-11)

FIG_BG, AX_BG = "#0f1117", "#1a1d27"
SPINE, INK, INK_BRIGHT, MUTED = "#333344", "#cccccc", "#eeeeee", "#8b8b9a"
BLUE, ORANGE = "#3987e5", "#d95926"


def load(run: Path):
    """{(set, noisy): {(fold, seed): metrics}}, {set: cost}, {set: bands}."""
    rows, cost, bands = {}, {}, {}
    for f in sorted(run.glob("f*s*/eval.jsonl")):
        r0 = json.loads((f.parent / "result.json").read_text(encoding="utf-8"))
        t = (r0["fold"], r0["seed"])
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["mode"] != "raw+indices" or r["size"] != SIZE:
                continue
            rows.setdefault((r["set"], r["noisy"]), {})[t] = r["metrics"]
            cost[r["set"]] = {"in_channels": r["in_channels"], "params": r["params"],
                              "macs_per_px": r["macs_per_px"]}
            bands[r["set"]] = r["bands"]
    return rows, cost, bands


def anchor(rows) -> dict:
    """Max |difference| per shared set against sensors_fixed, noisy, by task."""
    ref = {}
    for f in SENSORS_FIXED.glob("**/f*s*/eval.jsonl"):
        r0 = json.loads((f.parent / "result.json").read_text(encoding="utf-8"))
        t = (r0["fold"], r0["seed"])
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["mode"] == "raw+indices" and r["noisy"]:
                ref.setdefault(r["set"], {})[t] = r["metrics"]["skill_combined"]
    out = {}
    for s in ("sensor_mantis_vnir6", BASE):
        a = {t: m["skill_combined"] for t, m in rows[(s, True)].items()}
        common = set(a) & set(ref.get(s, {}))
        out[s] = {"max_abs_diff": max((abs(a[t] - ref[s][t]) for t in common),
                                      default=float("nan")), "tasks": len(common)}
    return out


def _sk(rows, s, noisy, key="skill_combined"):
    return {t: m[key] for t, m in rows[(s, noisy)].items()}


def build(run: Path) -> dict:
    rows, cost, bands = load(run)
    sets = []
    for s, label in SETS:
        ms = rows[(s, True)].values()
        m, se = mean_se(_sk(rows, s, True))
        sets.append({"set": s, "label": label, **cost[s],
                     "n_swir": sum(1 for b in bands[s] if "@" in b),
                     "skill": m, "se": se,
                     "skill_noise_free": mean_se(_sk(rows, s, False))[0],
                     "rmse_pc": float(np.mean([x["rmse_pc"] for x in ms])),
                     "rmse_closure": float(np.mean([x["rmse_closure"] for x in ms])),
                     "rmse_height": float(np.mean([x["rmse_height"] for x in ms])),
                     "family_ba": float(np.mean([x["balanced_acc_family"] for x in ms])),
                     "n_tasks": len(ms)})
    contrasts = []
    for name, a, b in CONTRASTS:
        for noisy in (True, False):
            for path in ("combined", *HEADS):
                d, se, n = paired(_sk(rows, a, noisy, f"skill_{path}"),
                                  _sk(rows, b, noisy, f"skill_{path}"))
                contrasts.append({"contrast": name, "a": a, "b": b, "noisy": noisy,
                                  "path": path, "d": d, "se": se,
                                  "ci": [d - 1.96 * se, d + 1.96 * se], "n_pairs": n,
                                  "folds_won": _folds_won(rows, a, b, noisy, path)})
    by = {(c["contrast"], c["noisy"], c["path"]): c for c in contrasts}
    c24 = by[("E-24: 1210 - 1240", True, "combined")]
    lo, hi = c24["ci"]
    outside = lo > E24_BAND or hi < -E24_BAND
    inside = lo >= -E24_BAND and hi <= E24_BAND
    c25 = by[("E-25: 99 channels - 4 bands", True, "combined")]
    preds = [
        {"experiment": "E-24",
         "prediction": "1210 - 1240 within +-0.005 (WRONG IF the 95 % CI lies wholly outside)",
         "result": f"{c24['d']:+.4f} [{lo:+.4f}, {hi:+.4f}]"
                   + ("; CI wholly inside the band" if inside else
                      "; CI straddles the band edge" if not outside else ""),
         "verdict": "REFUTED" if outside else "SUPPORTED"},
        {"experiment": "E-25",
         "prediction": "99 channels within one paired SE of 4 bands (WRONG IF they beat "
                       "the 4 bands with a CI excluding 0)",
         "result": f"{c25['d']:+.4f} [{c25['ci'][0]:+.4f}, {c25['ci'][1]:+.4f}], "
                   f"SE {c25['se']:.4f}; {'within' if abs(c25['d']) <= c25['se'] else 'beyond'}"
                   " one SE",
         "verdict": "REFUTED" if c25["ci"][0] > 0 else "SUPPORTED"},
    ]
    return {"run": str(run.relative_to(ROOT)), "size": SIZE, "anchor": anchor(rows),
            "bands": {s: bands[s] for s, _ in SETS}, "sets": sets,
            "contrasts": contrasts, "predictions": preds}


def _folds_won(rows, a, b, noisy, path) -> int:
    """Outer folds (seeds averaged) in which a beats b."""
    A, B = _sk(rows, a, noisy, f"skill_{path}"), _sk(rows, b, noisy, f"skill_{path}")
    won = 0
    for f in sorted({t[0] for t in A}):
        da = np.mean([v for t, v in A.items() if t[0] == f])
        db = np.mean([v for t, v in B.items() if t[0] == f])
        won += int(da > db)
    return won


def _axes(ax):
    ax.set_facecolor(AX_BG)
    for s in ax.spines.values():
        s.set_color(SPINE)
    ax.tick_params(colors=INK, labelsize=8.5)
    ax.grid(True, axis="x", color=SPINE, lw=0.6, alpha=0.6)


def figure(res, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), facecolor=FIG_BG,
                             gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.35})
    # Left: the four contrasts, combined skill, with and without noise.
    ax = axes[0]
    _axes(ax)
    names = [n for n, _, _ in CONTRASTS]
    for noisy, col, lab in ((True, BLUE, "with sensor noise"),
                            (False, MUTED, "noise-free")):
        for i, n in enumerate(names):
            c = next(x for x in res["contrasts"] if x["contrast"] == n
                     and x["noisy"] == noisy and x["path"] == "combined")
            y = len(names) - 1 - i + (0.12 if noisy else -0.12)
            ax.plot(c["ci"], [y, y], color=col, lw=2.2, solid_capstyle="round")
            ax.plot([c["d"]], [y], "o", color=col, ms=7 if noisy else 5,
                    mec=FIG_BG, label=lab if i == 0 else None)
    ax.axvspan(-E24_BAND, E24_BAND, ymin=0.76, ymax=1.0, color=ORANGE, alpha=0.12,
               label="E-24's +-0.005 band")
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(names)), names[::-1], color=INK, fontsize=8.5)
    ax.set_xlabel("paired difference in combined skill (a - b)", color=INK, fontsize=9)
    ax.set_title("Contrasts at 64x2, 95 % CI over folds", color=INK_BRIGHT, fontsize=10,
                 loc="left")
    ax.legend(facecolor=AX_BG, edgecolor=SPINE, labelcolor=INK, fontsize=7.5, ncol=3,
              loc="upper center", bbox_to_anchor=(0.45, -0.14))
    # Right: per-head contrasts with noise.
    ax = axes[1]
    _axes(ax)
    paths = ("combined", *HEADS)
    plabel = {"combined": "combined", "pc": "% conifer", "closure": "closure",
              "height": "height", "family": "fuel family"}
    w = 0.2
    cols = (ORANGE, BLUE, "#199e70", "#b07cd8")
    for j, (n, col) in enumerate(zip(names, cols, strict=True)):
        for i, p in enumerate(paths):
            c = next(x for x in res["contrasts"] if x["contrast"] == n and x["noisy"]
                     and x["path"] == p)
            y = len(paths) - 1 - i + (1.5 - j) * w
            ax.plot(c["ci"], [y, y], color=col, lw=1.8, solid_capstyle="round")
            ax.plot([c["d"]], [y], "o", color=col, ms=5, mec=FIG_BG,
                    label=n if i == 0 else None)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(paths)), [plabel[p] for p in paths][::-1], color=INK, fontsize=8.5)
    ax.set_xlabel("paired difference in skill, with noise", color=INK, fontsize=9)
    ax.set_title("Per head, with sensor noise",
                 color=INK_BRIGHT, fontsize=10, loc="left")
    ax.legend(facecolor=AX_BG, edgecolor=SPINE, labelcolor=INK, fontsize=7.5, ncol=2,
              loc="upper center", bbox_to_anchor=(0.5, -0.14))
    fig.suptitle("E-24 and E-25  SWIR band placement and spectral resolution (AVIRIS-NG, "
                 "hs_v4 folds)", color=INK_BRIGHT, x=0.01, ha="left", fontsize=11)
    fig.text(0.01, -0.16, "Each contrast: a - b paired by (outer fold, seed), 5 folds x 3 seeds; "
             "SE over folds. All sets carry the custom VNIR block (490 560 665 705 740 865). "
             "SCANFI labels; placeholder noise model (A-37). Reconstructed (ours).",
             color=MUTED, fontsize=8.5, ha="left", va="top")
    fig.savefig(out, dpi=150, facecolor=FIG_BG, bbox_inches="tight")
    plt.close(fig)


def _csv(path: Path, rows: list[dict]):
    flat = [{k: (f"{v[0]:.6f};{v[1]:.6f}" if isinstance(v, list) else v) for k, v in r.items()}
            for r in rows]
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat[0]))
        w.writeheader()
        w.writerows(flat)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    run = a.run if a.run.is_absolute() else (ROOT / a.run)
    a.out.mkdir(parents=True, exist_ok=True)
    res = build(run.resolve())
    figure(res, a.out / "swir_res.png")
    _csv(a.out / "T_sets.csv", res["sets"])
    _csv(a.out / "T_contrasts.csv", res["contrasts"])
    _csv(a.out / "T_predictions.csv", res["predictions"])
    (a.out / "summary.json").write_text(json.dumps(res, indent=1, default=float),
                                        encoding="utf-8")
    (a.out / "run.json").write_text(json.dumps({"run": res["run"]}, indent=1),
                                    encoding="utf-8")
    for p in res["predictions"]:
        print(p["experiment"], p["verdict"], p["result"])
    print("anchor", res["anchor"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
