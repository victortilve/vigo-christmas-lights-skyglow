"""Season-by-season assessment and joint (pooled) assessment.

1. Step effect per season (difference-in-differences at the Sun-Wed switch-off),
   for each site/series, all nights and by rain.
2. Level effect per season, subtracting the evolution of Vigo's background sky
   outside Christmas:
       background_s = median level on clear, lights-free nights of season s
                      (Sep-Oct before the campaign + after the campaign to end of Feb),
                      at the clock time just before the weekday switch-off;
       level_s      = median level on clear weekday lighting nights, same clock window;
       contribution_s = background_s - level_s  (mag; > 0 = lights brighten the sky)
   plus the linear trend of the background across seasons (mag/yr).
3. Joint assessment: inverse-variance fixed-effect and DerSimonian-Laird
   random-effects meta-analysis of the per-season estimates, with Cochran's Q and I^2.

Outputs: results/tables/season_effects.csv, season_levels.csv, background_trend.csv,
         pooled_effects.csv; results/figures/season_effects.png

Usage:
    python analysis/seasons.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import yaml
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import models as M  # noqa: E402
from event_study import analysed_series, load_inputs, meteo_covariates  # noqa: E402
from labels import pretty, season as season_label  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


# ---------------------------------------------------------------------------
# Meta-analysis
# ---------------------------------------------------------------------------

def meta(est: np.ndarray, se: np.ndarray) -> dict:
    """Fixed-effect and DerSimonian-Laird random-effects pooling."""
    est, se = np.asarray(est, float), np.asarray(se, float)
    ok = np.isfinite(est) & np.isfinite(se) & (se > 0)
    est, se = est[ok], se[ok]
    if len(est) < 2:
        return dict(k=len(est))
    w = 1 / se**2
    fe = np.sum(w * est) / np.sum(w)
    se_fe = np.sqrt(1 / np.sum(w))
    k = len(est)
    q = float(np.sum(w * (est - fe) ** 2))
    df = k - 1
    p_q = float(stats.chi2.sf(q, df)) if df > 0 else np.nan
    i2 = max(0.0, (q - df) / q) if q > 0 else 0.0
    c = np.sum(w) - np.sum(w**2) / np.sum(w)
    tau2 = max(0.0, (q - df) / c) if c > 0 else 0.0
    wr = 1 / (se**2 + tau2)
    re = np.sum(wr * est) / np.sum(wr)
    se_re = np.sqrt(1 / np.sum(wr))
    z = stats.norm.ppf(0.975)
    return dict(k=k, fe=fe, fe_lo=fe - z * se_fe, fe_hi=fe + z * se_fe, fe_p_one_sided=float(stats.norm.sf(fe / se_fe)),
                re=re, re_lo=re - z * se_re, re_hi=re + z * se_re, re_p_one_sided=float(stats.norm.sf(re / se_re)),
                tau2_between=tau2, Q=q, Q_p=p_q, I2=i2)


# ---------------------------------------------------------------------------
# Level effect with background subtraction
# ---------------------------------------------------------------------------

def nightly_window_levels(y: pd.Series, t0_offset: pd.Timedelta, w_min: int, dates) -> pd.Series:
    """Median of y in [T-w, T) for each evening date, with T = date + t0_offset (UTC)."""
    out = {}
    w = pd.Timedelta(minutes=w_min)
    for d in dates:
        t0 = pd.Timestamp(d).tz_localize("UTC") + t0_offset
        seg = y[(y.index >= t0 - w) & (y.index < t0)]
        if len(seg) >= 4:
            out[pd.Timestamp(d)] = float(seg.median())
    return pd.Series(out, dtype=float)


def clear_nights(met: pd.DataFrame, station: str, cfg: dict) -> set:
    """Evening dates with RH <= threshold (median 21-04 UTC) and no rain, at the station."""
    if met.empty:
        return set()
    m = met[met.station == station]
    if m.empty:
        return set()
    m = m[(m.time.dt.hour >= 21) | (m.time.dt.hour < 4)].copy()
    m["night"] = (m.time - pd.Timedelta(hours=12)).dt.normalize().dt.tz_localize(None)
    rh = m[m.property == "RelativeHumidity"].groupby("night").value.median()
    pr = m[m.property == "Precipitation"].groupby("night").value.sum()
    c = cfg["meteorology"]["clear_sky_filter"]
    ok = (rh <= c["max_relative_humidity"]) & (pr.reindex(rh.index).fillna(0) <= c["max_precipitation_mm"])
    return set(ok[ok].index)


def boot_median_diff(a: np.ndarray, b: np.ndarray, n: int, rng) -> tuple[float, float, float]:
    d = np.array([np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for _ in range(n)])
    lo, hi = np.quantile(d, [0.025, 0.975])
    return float(lo), float(hi), float(d.std(ddof=1))


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config/analysis.yaml").read_text())
    stations = yaml.safe_load((ROOT / "config/stations.yaml").read_text())["stations"]
    es = cfg["event_study"]
    rng = np.random.default_rng(es["random_seed"] + 2)
    sched, camp, sky, met = load_inputs(stations)
    seasons = sorted(set(sched.season))
    stypes = es["schedule_types"]
    w, k = es["window_minutes"], es["min_readings_per_side"]
    series = {}
    for site in (es["target"], es["secondary"]):
        for ref in (None, es["primary_reference"], *es.get("alt_references", [])):
            series[site if ref is None else f"{site}-{ref}"] = (site, analysed_series(sky, site, ref, cfg))

    # 1. step effect per season ------------------------------------------------
    rows = []
    for label, (site, y) in series.items():
        for season in seasons:
            s, c = sched[sched.season == season], camp[camp.season == season]
            L = M.lights_events(s, stypes)
            C = M.control_events(s, c, stypes, es["control_nights"]["weeks_before_campaign"],
                                 es["control_nights"]["weeks_after_campaign"])
            tab = pd.concat([M.steps_table(y, L, w, k), M.steps_table(y, C, w, k)], ignore_index=True)
            cov = meteo_covariates(met, site, tab, w)
            subsets = {"all nights": cov}
            if "Precipitation" in cov:
                subsets["dry"] = cov[cov.Precipitation.fillna(0) <= 0]
                subsets["wet"] = cov[cov.Precipitation.fillna(0) > 0]
            for name, t in subsets.items():
                n_l, n_c = (t.group == "lights").sum(), (t.group == "control").sum()
                r = dict(analysis=label, season=season, subset=name, n_lights=n_l, n_control=n_c)
                if n_l >= 3 and n_c >= 3:
                    tau = M.did(t)
                    p, _ = M.permutation_test(t, es["n_permutations"], rng)
                    lo, hi, se = M.bootstrap_ci(t, es["n_bootstrap"], rng, es["alpha"])
                    r.update(tau_mag=tau, ci_lo=lo, ci_hi=hi, se_boot=se, p_perm_one_sided=p,
                             f_lights=float(M.lights_fraction(tau)))
                rows.append(r)
    se_tab = pd.DataFrame(rows)
    (RES / "tables").mkdir(parents=True, exist_ok=True)
    se_tab.to_csv(RES / "tables/season_effects.csv", index=False)

    # 2. level effect with background subtraction -----------------------------
    lrows, brows = [], []
    for label, (site, y) in series.items():
        clear = clear_nights(met, site, cfg)
        bg_all = []
        for season in seasons:
            s = sched[(sched.season == season) & sched.scheduleType.isin(stypes)]
            c = camp[camp.season == season].iloc[0]
            offset = (s.switchOff - s.date.dt.tz_localize("UTC")).mode().iloc[0]
            y0 = c.start.year
            bg_dates = [d for d in pd.date_range(f"{y0}-09-01", f"{y0 + 1}-02-28")
                        if (d < c.start or d > c.end) and M.is_weekday_evening(d) and d in clear]
            lit_dates = [d for d in s.date if d in clear]
            bg = nightly_window_levels(y, offset, w, bg_dates)
            lit = nightly_window_levels(y, offset, w, lit_dates)
            bg_all.append(bg.rename("level").to_frame().assign(season=season))
            r = dict(analysis=label, season=season, n_background=len(bg), n_lights=len(lit),
                     background_median=bg.median() if len(bg) else np.nan,
                     lights_median=lit.median() if len(lit) else np.nan)
            if len(bg) >= 3 and len(lit) >= 3:
                r["contribution_mag"] = r["background_median"] - r["lights_median"]
                lo, hi, sd = boot_median_diff(bg.to_numpy(), lit.to_numpy(), es["n_bootstrap"], rng)
                r.update(ci_lo=lo, ci_hi=hi, se_boot=sd, f_lights=float(M.lights_fraction(r["contribution_mag"])))
            lrows.append(r)
        bga = pd.concat(bg_all)
        if len(bga) > 5:
            t_years = (bga.index - pd.Timestamp("2023-09-01")).days / 365.25
            fit = stats.linregress(t_years, bga.level)
            brows.append(dict(analysis=label, n=len(bga), slope_mag_per_year=fit.slope, slope_se=fit.stderr,
                              slope_p=fit.pvalue, intercept=fit.intercept))
    lv = pd.DataFrame(lrows)
    for col in ("contribution_mag", "ci_lo", "ci_hi", "se_boot", "f_lights"):
        if col not in lv:
            lv[col] = np.nan
    lv.to_csv(RES / "tables/season_levels.csv", index=False)
    pd.DataFrame(brows).to_csv(RES / "tables/background_trend.csv", index=False)

    # 3. joint assessment -------------------------------------------------------
    prow = []
    for (label, subset), g in se_tab.dropna(subset=["tau_mag"]).groupby(["analysis", "subset"]):
        if len(g) >= 2:
            prow.append(dict(analysis=label, estimator="step DiD", subset=subset,
                             seasons="+".join(g.season), **meta(g.tau_mag, g.se_boot)))
    for label, g in lv.dropna(subset=["contribution_mag"]).groupby("analysis"):
        if len(g) >= 2:
            prow.append(dict(analysis=label, estimator="level minus background", subset="clear nights",
                             seasons="+".join(g.season), **meta(g.contribution_mag, g.se_boot)))
    pooled = pd.DataFrame(prow)
    pooled.to_csv(RES / "tables/pooled_effects.csv", index=False)

    # figure ----------------------------------------------------------------------
    labels = [l for l in ("porto_vigo-forcarei", "illas_cies-forcarei", "illas_cies-illa_ons") if l in series]
    fig, axes = plt.subplots(1, len(labels), figsize=(4.2 * len(labels), 3.6), sharey=True)
    for ax, label in zip(np.atleast_1d(axes), labels):
        g = se_tab[(se_tab.analysis == label) & (se_tab.subset == "all nights")].dropna(subset=["tau_mag"])
        xs = np.arange(len(g))
        ax.errorbar(xs, g.tau_mag, yerr=[g.tau_mag - g.ci_lo, g.ci_hi - g.tau_mag], fmt="o", color="#2c3e50",
                    capsize=3, label="step DiD, per season")
        pr = pooled[(pooled.analysis == label) & (pooled.estimator == "step DiD") & (pooled.subset == "all nights")]
        if not pr.empty:
            p = pr.iloc[0]
            ax.errorbar([len(g)], [p.re], yerr=[[p.re - p.re_lo], [p.re_hi - p.re]], fmt="D", color="#c0392b",
                        capsize=3, label="pooled (random effects)")
        lvg = lv[(lv.analysis == label)].dropna(subset=["contribution_mag"])
        ax.plot(np.arange(len(lvg)) + 0.15, lvg.contribution_mag, "s", color="#16a085", ms=5,
                label="level − background (clear)")
        ax.set_xticks(list(xs) + [len(g)])
        ax.set_xticklabels([season_label(s) for s in g.season] + ["pooled"], fontsize=8)
        ax.axhline(0, color="grey", lw=0.6)
        ax.set_title(pretty(label), fontsize=9)
    np.atleast_1d(axes)[0].set_ylabel("effect of the lights (mag/arcsec²)")
    np.atleast_1d(axes)[0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    (RES / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(RES / "figures/season_effects.png", dpi=200)

    pd.set_option("display.width", 250)
    for name, df in (("season_effects", se_tab), ("season_levels", lv),
                     ("background_trend", pd.DataFrame(brows)), ("pooled_effects", pooled)):
        print(f"\n## {name}\n")
        print(df.round(3).to_markdown(index=False))


if __name__ == "__main__":
    main()
