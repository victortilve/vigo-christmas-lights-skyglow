"""Descriptive statistics of the sky-brightness measurements used in the study.

MeteoGalicia publishes the SQM data but no summary of them, so this script gives a first
picture of the measurements: how many dark nights each station has, the typical level and its
spread, and how the level changes from month to month.

Input: results/tables/nightly_levels.csv (analysis/diagnostics.py): for each station and night,
the median zenith brightness of the dark readings (Sun <= -18 deg, Moon below the horizon,
21:00-04:00 UTC), the number of readings, and the clear-sky flag of the station's weather
(relative humidity <= 90 % and no rain). Precipitation values below 0 are missing-data codes.

Outputs: results/tables/descriptive_stats.csv, results/tables/descriptive_by_winter.csv,
         results/figures/descriptive.png

Usage:
    python analysis/descriptive.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labels import NAMES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITES = ["porto_vigo", "illas_cies", "illa_ons", "forcarei"]
# categorical slots 1-4 of the validated reference palette, in fixed order
COLOR = dict(zip(SITES, ["#257de0", "#f47230", "#00b894", "#f2a600"]))
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"


def winter(night: pd.Series) -> pd.Series:
    y = np.where(night.dt.month >= 8, night.dt.year, night.dt.year - 1)
    return pd.Series([f"{a}–{str(a + 1)[2:]}" for a in y], index=night.index)


def summary(g: pd.DataFrame) -> pd.Series:
    m = g["mag"]
    rain = g["precip"].where(g["precip"] >= 0)
    return pd.Series({
        "nights": len(g),
        "readings": int(g["n"].sum()),
        "readings_per_night": round(g["n"].mean(), 1),
        "mean": round(m.mean(), 2), "sd": round(m.std(), 2), "median": round(m.median(), 2),
        "p25": round(m.quantile(.25), 2), "p75": round(m.quantile(.75), 2),
        "p5": round(m.quantile(.05), 2), "p95": round(m.quantile(.95), 2),
        "min": round(m.min(), 2), "max": round(m.max(), 2),
        "median_clear": round(g.loc[g["clear"], "mag"].median(), 2),
        "pct_clear": round(100 * g["clear"].mean()),
        "pct_rain": round(100 * (rain > 0).sum() / rain.notna().sum()),
    })


def main() -> None:
    d = pd.read_csv(ROOT / "results/tables/nightly_levels.csv", parse_dates=["night"])
    d["clear"] = d["clear"].astype(bool)
    d["winter"] = winter(d["night"])

    tab = d.groupby("site").apply(summary, include_groups=False).loc[SITES]
    tab.insert(0, "station", [NAMES[s] for s in tab.index])
    tab.to_csv(ROOT / "results/tables/descriptive_stats.csv", index_label="site")
    byw = d.groupby(["site", "winter"]).apply(summary, include_groups=False).loc[SITES]
    byw.to_csv(ROOT / "results/tables/descriptive_by_winter.csv")
    print(tab.to_string())

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                         "xtick.color": INK2, "ytick.color": INK2})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw=dict(width_ratios=[1, 1.6]))

    # (a) distribution of the nightly medians: one box per station, clear nights as dots
    for i, s in enumerate(SITES):
        g = d[d.site == s]
        a1.boxplot(g["mag"], positions=[i], widths=0.5, patch_artist=True, showfliers=False,
                   boxprops=dict(facecolor=COLOR[s] + "55", edgecolor=COLOR[s], lw=1.2),
                   medianprops=dict(color=INK, lw=2), whiskerprops=dict(color=COLOR[s], lw=1.2),
                   capprops=dict(color=COLOR[s], lw=1.2))
        rng = np.random.default_rng(i)
        x = i + rng.uniform(-0.17, 0.17, len(g))
        a1.scatter(x[~g["clear"].values], g["mag"][~g["clear"]], s=9, color="#9c9c9c", alpha=.45,
                   lw=0, zorder=3)
        a1.scatter(x[g["clear"].values], g["mag"][g["clear"]], s=12, color=COLOR[s], ec="white",
                   lw=.4, zorder=4)
    a1.set_xticks(range(len(SITES)), [NAMES[s] for s in SITES])
    a1.set_ylabel("Nightly median brightness (mag/arcsec²)")
    a1.invert_yaxis()  # brighter sky (smaller magnitude) at the top
    a1.set_title("(a) Distribution of the nightly medians", loc="left", color=INK)
    a1.text(0.02, 0.02, "coloured dots: clear nights; grey dots: other nights\n"
            "box: 25–75 %; whiskers: 1.5 × IQR; top = brighter sky",
            transform=a1.transAxes, fontsize=7.5, color=INK2)

    # (b) monthly median per station, three winters side by side
    d["month"] = d["night"].dt.to_period("M")
    mon = d.groupby(["site", "month"]).agg(mag=("mag", "median"), nights=("mag", "size")).reset_index()
    mon = mon[mon.nights >= 5]  # skip months with only a few nights at the edges of each period
    for s in SITES:
        m = mon[mon.site == s]
        for w, mm in m.groupby(m["month"].apply(lambda p: p.year if p.month >= 8 else p.year - 1)):
            t = mm["month"].dt.to_timestamp() + pd.Timedelta(days=14)
            a2.plot(t, mm["mag"], "-o", color=COLOR[s], lw=2, ms=4, mec="white", mew=.6)
        last = m.iloc[-1]
        a2.annotate(NAMES[s], (last["month"].to_timestamp() + pd.Timedelta(days=14), last["mag"]),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
    for a, b in [("2023-11-24", "2024-01-14"), ("2024-11-16", "2025-01-12"), ("2025-11-15", "2026-01-11")]:
        a2.axvspan(pd.Timestamp(a), pd.Timestamp(b), color="#fbe7b5", zorder=0, lw=0)
    a2.invert_yaxis()
    a2.set_ylabel("Monthly median of the nightly medians (mag/arcsec²)")
    a2.set_title("(b) Monthly evolution (shaded: Christmas lighting campaigns)", loc="left", color=INK)
    a2.set_xlim(pd.Timestamp("2023-08-20"), pd.Timestamp("2026-05-01"))
    for a in (a1, a2):
        a.grid(axis="y", color=GRID, lw=.8)
        a.set_axisbelow(True)
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "results/figures/descriptive.png", dpi=300, bbox_inches="tight")


if __name__ == "__main__":
    main()
