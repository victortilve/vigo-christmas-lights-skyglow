"""Step 3 - Event study of the Christmas-lights switch-off.

Reads only the SPARQL output tables in data/tables/ (see pipeline/query_graph.py)
and the pre-specified parameters in config/analysis.yaml. Writes
results/tables/*.csv, results/figures/*.png and results/summary.md.

Usage:
    python analysis/event_study.py [--target porto_vigo] [--sites porto_vigo illas_cies]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import models as M  # noqa: E402
from labels import SCHEDULES, pretty, season as season_label  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "data/tables"
RES = ROOT / "results"


def local(iri: str) -> str:
    return str(iri).rsplit("#", 1)[-1]


def load_inputs(stations: dict):
    sched = pd.read_csv(TABLES / "lighting_schedule.csv")
    sched["date"] = pd.to_datetime(sched.date)
    sched["switchOff"] = pd.to_datetime(sched.switchOff, utc=True)
    sched["switchOn"] = pd.to_datetime(sched.switchOn, utc=True)
    sched["scheduleType"] = sched.scheduleType.map(local)
    sched["season"] = sched.campaign.map(lambda c: local(c).replace("campaign_", ""))

    camp = pd.read_csv(TABLES / "campaigns.csv", parse_dates=["start", "end"])
    camp["season"] = camp.campaign.map(lambda c: local(c).replace("campaign_", ""))

    sky = pd.read_csv(TABLES / "sky_brightness.csv")
    sky["time"] = pd.to_datetime(sky.time, utc=True)
    iri2key = {v["sensor_iri"]: k for k, v in stations.items()}
    sky["station"] = sky.sensor.map(iri2key)

    met_path = TABLES / "meteorology.csv"
    met = pd.read_csv(met_path) if met_path.exists() else pd.DataFrame()
    if not met.empty:
        met["time"] = pd.to_datetime(met.time, utc=True)
        met["station"] = met.sensor.map(iri2key)
        met["property"] = met.property.map(local)
    return sched, camp, sky, met


def clean_series(sky: pd.DataFrame, station: str, cfg: dict) -> pd.Series:
    s = sky[sky.station == station].set_index("time").mag.sort_index()
    s = s[~s.isin(cfg["selection"]["missing_values"])]
    lo, hi = cfg["selection"]["valid_mag_range"]
    return s[(s >= lo) & (s <= hi)]


def analysed_series(sky, target, ref, cfg):
    y = clean_series(sky, target, cfg)
    if ref is None:
        return y
    r = clean_series(sky, ref, cfg)
    j = pd.concat([y.rename("t"), r.rename("r")], axis=1, join="inner")
    return j.t - j.r


def meteo_covariates(met: pd.DataFrame, station: str, tab: pd.DataFrame, w_min: int) -> pd.DataFrame:
    if met.empty or station not in set(met.station):
        return tab
    m = met[met.station == station].pivot_table(index="time", columns="property", values="value")
    if {"AirTemperature", "DewPoint"} <= set(m.columns):
        m["DewPointDepression"] = m.AirTemperature - m.DewPoint
    w = pd.Timedelta(minutes=w_min)
    cov = []
    for t0 in tab.t0:
        win = m[(m.index >= t0 - w) & (m.index <= t0 + w)]
        row = win.mean(numeric_only=True)
        if "Precipitation" in win:
            row["Precipitation"] = win.Precipitation.sum()
        cov.append(row)
    return pd.concat([tab.reset_index(drop=True), pd.DataFrame(cov).reset_index(drop=True)], axis=1)


def adjusted_effect(tab: pd.DataFrame, covariates: list[str]):
    import statsmodels.formula.api as smf
    cols = [c for c in covariates if c in tab.columns]
    if not cols:
        return None
    d = tab.dropna(subset=cols).assign(L=lambda x: (x.group == "lights").astype(int))
    if d.season.nunique() > 1:
        f = "delta ~ L + C(season) + " + " + ".join(cols)
    else:
        f = "delta ~ L + " + " + ".join(cols)
    fit = smf.ols(f, data=d).fit(cov_type="HC3")
    from scipy.stats import norm
    return dict(tau=fit.params["L"], se=fit.bse["L"], p_one_sided=float(norm.sf(fit.params["L"] / fit.bse["L"])),
                n=int(fit.nobs), covariates=",".join(cols))


def analyse(label, y, sched, camp, met_station, met, cfg, seasons, rng, stypes):
    es = cfg["event_study"]
    w, k = es["window_minutes"], es["min_readings_per_side"]
    s = sched[sched.season.isin(seasons)]
    c = camp[camp.season.isin(seasons)]
    L = M.lights_events(s, stypes)
    C = M.control_events(s, c, stypes, **{
        "weeks_before": es["control_nights"]["weeks_before_campaign"],
        "weeks_after": es["control_nights"]["weeks_after_campaign"]})
    tab = pd.concat([M.steps_table(y, L, w, k), M.steps_table(y, C, w, k)], ignore_index=True)
    n_l, n_c = (tab.group == "lights").sum(), (tab.group == "control").sum()
    if n_l < 3 or n_c < 3:
        return None, tab
    tau = M.did(tab)
    p, _ = M.permutation_test(tab, es["n_permutations"], rng)
    lo, hi, se = M.bootstrap_ci(tab, es["n_bootstrap"], rng, cfg["event_study"]["alpha"])
    plc = M.placebo_taus(y, L, C, es["placebo_offsets_minutes"], w, k)
    z_plc = (tau - plc.tau.mean()) / plc.tau.std(ddof=1) if len(plc) > 2 else np.nan
    row = dict(analysis=label, seasons="+".join(seasons), n_lights=n_l, n_control=n_c,
               tau_mag=tau, ci_lo=lo, ci_hi=hi, se_boot=se, p_perm_one_sided=p,
               f_lights=float(M.lights_fraction(tau)), f_lo=float(M.lights_fraction(lo)),
               f_hi=float(M.lights_fraction(hi)), placebo_mean=plc.tau.mean(), placebo_sd=plc.tau.std(ddof=1),
               z_vs_placebo=z_plc, mde_mag=M.minimum_detectable_effect(se, cfg["event_study"]["alpha"]))
    adj = adjusted_effect(meteo_covariates(met, met_station, tab, w), cfg["meteorology"]["covariates"])
    if adj:
        row.update({f"adj_{kk}": vv for kk, vv in adj.items()})
    tab = tab.assign(analysis=label)
    return row, tab


def plot_event_time(y, sched, camp, cfg, seasons, path, title, stypes):
    es = cfg["event_study"]
    s = sched[sched.season.isin(seasons)]
    L = M.lights_events(s, stypes)
    C = M.control_events(s, camp[camp.season.isin(seasons)], stypes,
                         es["control_nights"]["weeks_before_campaign"], es["control_nights"]["weeks_after_campaign"])
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for evs, colour, name in ((L, "#c0392b", "lights nights"), (C, "#2c3e50", "control nights")):
        curves = []
        for e in evs:
            seg = y[(y.index >= e.t0 - pd.Timedelta(hours=2)) & (y.index <= e.t0 + pd.Timedelta(hours=2))]
            k = es["min_readings_per_side"]
            n_pre = ((seg.index >= e.t0 - pd.Timedelta(minutes=es["window_minutes"])) & (seg.index < e.t0)).sum()
            n_post = ((seg.index > e.t0) & (seg.index <= e.t0 + pd.Timedelta(minutes=es["window_minutes"]))).sum()
            if n_pre < k or n_post < k:  # same inclusion rule as the step estimator
                continue
            rel = ((seg.index - e.t0).total_seconds() / 60).round(-1)
            pre = seg[(seg.index < e.t0) & (seg.index >= e.t0 - pd.Timedelta(minutes=es["window_minutes"]))]
            if pre.empty:
                continue
            curves.append(pd.Series((seg - pre.median()).to_numpy(), index=rel))
        if not curves:
            continue
        df = pd.concat(curves, axis=1)
        med = df.median(axis=1)
        q1, q3 = df.quantile(0.25, axis=1), df.quantile(0.75, axis=1)
        ax.plot(med.index, med, color=colour, label=f"{name} (n={df.shape[1]})")
        ax.fill_between(med.index, q1, q3, color=colour, alpha=0.15, linewidth=0)
    ax.axvline(0, color="grey", lw=0.8, ls="--")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("minutes from scheduled switch-off")
    ax.set_ylabel("change in brightness (mag/arcsec², + = darker)")
    ax.set_title(title, fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_forest(res: pd.DataFrame, path: Path) -> None:
    """Effect (mag) with 95 % CI by site/reference, schedule and season set."""
    d = res[res.season_set.isin(["exploratory", "confirmatory"])].copy()
    d = d.sort_values(["schedule", "analysis", "season_set"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7, 0.32 * len(d) + 1))
    colours = {"exploratory": "#2c3e50", "confirmatory": "#c0392b"}
    for i, r in d.iterrows():
        ax.errorbar(r.tau_mag, i, xerr=[[r.tau_mag - r.ci_lo], [r.ci_hi - r.tau_mag]], fmt="o",
                    color=colours[r.season_set], ms=4, capsize=2)
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels([f"{pretty(r.analysis)} · {r.schedule} · {r.season_set}" for r in d.itertuples()], fontsize=7)
    ax.axvline(0, color="grey", lw=0.8)
    ax.invert_yaxis()
    ax.set_xlabel("τ: darkening at switch-off vs control nights (mag/arcsec²)")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites", nargs="*", help="sites to test (default: target and secondary from config)")
    args = ap.parse_args()
    cfg = yaml.safe_load((ROOT / "config/analysis.yaml").read_text())
    stations = yaml.safe_load((ROOT / "config/stations.yaml").read_text())["stations"]
    es = cfg["event_study"]
    rng = np.random.default_rng(es["random_seed"])
    sched, camp, sky, met = load_inputs(stations)
    available = set(sky.station.dropna())
    sites = args.sites or [es["target"], es["secondary"]]
    refs = [None, es["primary_reference"], *es["alt_references"]]
    season_sets = {
        "exploratory": cfg["seasons"]["exploratory"],
        "confirmatory": cfg["seasons"]["confirmatory"],
        "all": cfg["seasons"]["exploratory"] + cfg["seasons"]["confirmatory"],
    }
    # remove only the outputs of this script (map, distances and other scripts' files are kept)
    for pattern in ("tables/effects.csv", "tables/steps_per_night.csv", "tables/scan_*.csv",
                    "figures/event_time_*.png", "figures/forest_effects.png"):
        for f in RES.glob(pattern):
            f.unlink()
    (RES / "tables").mkdir(parents=True, exist_ok=True)
    (RES / "figures").mkdir(parents=True, exist_ok=True)
    rows, tabs, missing = [], [], []
    schedule_sets = {"weekday": es["schedule_types"], "weekend": es["exploratory_schedule_types"]}
    for site in sites:
        if site not in available:
            missing.append(site)
            continue
        for ref in refs:
            if ref == site or (ref is not None and ref not in available):
                continue
            y = analysed_series(sky, site, ref, cfg)
            label = site if ref is None else f"{site}-{ref}"
            for sch_name, stypes in schedule_sets.items():
                for set_name, seasons in season_sets.items():
                    seasons = [s for s in seasons if s in set(sched.season)]
                    if not seasons or (set_name == "all" and seasons == season_sets["exploratory"]):
                        continue
                    row, tab = analyse(label, y, sched, camp, site, met, cfg, seasons, rng, stypes)
                    if row:
                        row.update(season_set=set_name, schedule=sch_name)
                        rows.append(row)
                        tabs.append(tab.assign(season_set=set_name, schedule_set=sch_name))
                    # change-point scan per season set (schedule is unverified)
                    if ref == es["primary_reference"] or (site == es["secondary"] and ref is not None):
                        s_ = sched[sched.season.isin(seasons)]
                        c_ = camp[camp.season.isin(seasons)]
                        L = M.lights_events(s_, stypes)
                        C = M.control_events(s_, c_, stypes, es["control_nights"]["weeks_before_campaign"],
                                             es["control_nights"]["weeks_after_campaign"])
                        a, b, st = es["scan_offsets_minutes"]
                        sc, p_fwer = M.scan(y, L, C, range(a, b + 1, st), es["window_minutes"],
                                            es["min_readings_per_side"], min(es["n_permutations"], 2000), rng)
                        sc.assign(p_fwer_max=p_fwer).to_csv(
                            RES / "tables" / f"scan_{label}_{sch_name}_{set_name}.csv", index_label="offset_min")
                plot_event_time(y, sched, camp, cfg, [s for s in season_sets["all"] if s in set(sched.season)],
                                RES / "figures" / f"event_time_{label}_{sch_name}.png",
                                f"{pretty(label)}: {SCHEDULES.get(sch_name, sch_name)} switch-off (all winters)", stypes)
                for season in sorted(set(sched.season)):
                    plot_event_time(y, sched, camp, cfg, [season],
                                    RES / "figures" / f"event_time_{label}_{sch_name}_{season}.png",
                                    f"{pretty(label)}: {SCHEDULES.get(sch_name, sch_name)} switch-off, {season_label(season)}", stypes)
    res = pd.DataFrame(rows)
    res.to_csv(RES / "tables/effects.csv", index=False)
    if tabs:
        pd.concat(tabs).to_csv(RES / "tables/steps_per_night.csv", index=False)
    with open(RES / "summary.md", "w") as fh:
        fh.write("# Event-study results (auto-generated)\n\n")
        if missing:
            fh.write(f"**Not run (no data in the graph):** {', '.join(missing)}\n\n")
        if not res.empty:
            cols = ["analysis", "schedule", "season_set", "n_lights", "n_control", "tau_mag", "ci_lo", "ci_hi",
                    "p_perm_one_sided", "f_lights", "z_vs_placebo", "mde_mag"]
            fh.write(res[cols].round(3).to_markdown(index=False))
            fh.write("\n")
    if not res.empty:
        plot_forest(res, RES / "figures" / "forest_effects.png")
    print((RES / "summary.md").read_text())


if __name__ == "__main__":
    main()
