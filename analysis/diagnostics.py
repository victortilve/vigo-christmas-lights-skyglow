"""Diagnostics of the sky-brightness level at each site (stability of the sensors
and of the background lighting), independent of the switch-off events.

Outputs
  results/tables/nightly_levels.csv   nightly median magnitude per site, 21-04 UTC,
                                      dark (Sun <= -18), Moon below horizon,
                                      with clear-sky flag from the site's own meteorology
  results/tables/monthly_levels.csv   monthly medians (all / clear nights) and
                                      site - Forcarei differences
  results/figures/levels_timeseries.png

Clear-sky proxy (no cloud data): nightly median relative humidity <= 90 % and
no precipitation in 21-04 UTC at the same site; if the site has no meteorology,
Forcarei's is used.

Usage:
    python analysis/diagnostics.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from event_study import clean_series, load_inputs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
SITES = ["porto_vigo", "illas_cies", "illa_ons", "forcarei"]


def night_key(t: pd.Series) -> pd.Series:
    """Evening date of a reading (readings after midnight belong to the previous evening)."""
    return (t - pd.Timedelta(hours=12)).dt.date


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config/analysis.yaml").read_text())
    stations = yaml.safe_load((ROOT / "config/stations.yaml").read_text())["stations"]
    _, camp, sky, met = load_inputs(stations)
    clear_cfg = cfg["meteorology"]["clear_sky_filter"]

    rows = []
    for site in SITES:
        s = clean_series(sky, site, cfg)
        s = s[(s.index.hour >= 21) | (s.index.hour < 4)]
        if s.empty:
            continue
        df = s.rename("mag").reset_index()
        df["night"] = night_key(df.time)
        nightly = df.groupby("night").mag.agg(["median", "count"]).rename(columns={"median": "mag", "count": "n"})
        nightly = nightly[nightly.n >= 6]
        msite = site if (not met.empty and site in set(met.station)) else "forcarei"
        m = met[met.station == msite] if not met.empty else pd.DataFrame()
        if not m.empty:
            m = m[(m.time.dt.hour >= 21) | (m.time.dt.hour < 4)].copy()
            m["night"] = night_key(m.time)
            rh = m[m.property == "RelativeHumidity"].groupby("night").value.median()
            pr = m[m.property == "Precipitation"].groupby("night").value.sum()
            nightly["rh"] = rh
            nightly["precip"] = pr
            nightly["clear"] = (nightly.rh <= clear_cfg["max_relative_humidity"]) & \
                               (nightly.precip.fillna(0) <= clear_cfg["max_precipitation_mm"])
        else:
            nightly["clear"] = np.nan
        nightly["site"] = site
        rows.append(nightly.reset_index())
    nl = pd.concat(rows, ignore_index=True)
    nl["night"] = pd.to_datetime(nl.night)
    in_campaign = np.zeros(len(nl), bool)
    for c in camp.itertuples():
        in_campaign |= (nl.night >= c.start) & (nl.night <= c.end)
    nl["campaign"] = in_campaign
    (RES / "tables").mkdir(parents=True, exist_ok=True)
    nl.to_csv(RES / "tables/nightly_levels.csv", index=False)

    nl["month"] = nl.night.dt.to_period("M")
    wide = nl.pivot_table(index="night", columns="site", values="mag")
    for site in SITES:
        if site != "forcarei" and site in wide and "forcarei" in wide:
            wide[f"{site}-forcarei"] = wide[site] - wide["forcarei"]
    clear = nl[nl.site == "forcarei"].set_index("night").clear.reindex(wide.index).fillna(False).astype(bool)
    monthly = []
    for label, sub in (("all", wide), ("clear", wide[clear])):
        g = sub.groupby(sub.index.to_period("M")).median()
        g.columns = [f"{c}_{label}" for c in g.columns]
        monthly.append(g)
    n_all = wide.groupby(wide.index.to_period("M")).size().rename("n_nights_all")
    n_clear = wide[clear].groupby(wide[clear].index.to_period("M")).size().rename("n_nights_clear")
    mon = pd.concat(monthly + [n_all, n_clear], axis=1).round(3)
    mon.to_csv(RES / "tables/monthly_levels.csv", index_label="month")

    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    colours = {"porto_vigo": "#c0392b", "illas_cies": "#2980b9", "illa_ons": "#16a085", "forcarei": "#2c3e50"}
    for site in SITES:
        if site not in wide:
            continue
        axes[0].plot(wide.index, wide[site], ".", ms=2, color=colours[site], alpha=0.5)
        axes[0].plot(wide[clear].index, wide[clear][site].rolling(15, min_periods=5, center=True).median(),
                     color=colours[site], lw=1.2, label=site)
    if "porto_vigo-forcarei" in wide:
        axes[1].plot(wide.index, wide["porto_vigo-forcarei"], ".", ms=2, color="grey", alpha=0.5, label="all nights")
        axes[1].plot(wide[clear].index, wide[clear]["porto_vigo-forcarei"], ".", ms=3, color="#c0392b",
                     label="clear-sky proxy")
    for ax in axes:
        for c in camp.itertuples():
            ax.axvspan(c.start, c.end, color="#f1c40f", alpha=0.2, lw=0)
        ax.invert_yaxis()
    axes[0].set_ylabel("nightly median (mag/arcsec²)")
    axes[1].set_ylabel("Porto de Vigo − Forcarei (mag)")
    axes[0].legend(fontsize=7, frameon=False, ncol=4)
    axes[1].legend(fontsize=7, frameon=False)
    axes[0].set_title("Dark, moonless readings 21–04 UTC; shaded = Christmas-lighting campaigns", fontsize=9)
    fig.tight_layout()
    (RES / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(RES / "figures/levels_timeseries.png", dpi=200)
    print(mon.to_string())


if __name__ == "__main__":
    main()
