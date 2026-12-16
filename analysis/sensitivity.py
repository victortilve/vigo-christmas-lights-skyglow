"""Sensitivity analyses of the primary contrast (Sun-Wed switch-off).

For porto_vigo and illas_cies, alone and minus Forcarei, by season set:
  * window half-width 60 / 90 / 120 min;
  * dry nights only: no precipitation at the site in [T-w, T+w] (lights and control nights);
  * dry and humidity <= 95 % at the site.
Writes results/tables/sensitivity.csv and prints it.

Usage:
    python analysis/sensitivity.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import models as M  # noqa: E402
from event_study import analysed_series, load_inputs, meteo_covariates  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def effect(tab: pd.DataFrame, es: dict, rng) -> dict:
    n_l, n_c = (tab.group == "lights").sum(), (tab.group == "control").sum()
    if n_l < 3 or n_c < 3:
        return dict(n_lights=n_l, n_control=n_c)
    tau = M.did(tab)
    p, _ = M.permutation_test(tab, es["n_permutations"], rng)
    lo, hi, se = M.bootstrap_ci(tab, es["n_bootstrap"], rng, es["alpha"])
    return dict(n_lights=n_l, n_control=n_c, tau_mag=tau, ci_lo=lo, ci_hi=hi, p_perm_one_sided=p,
                f_lights=float(M.lights_fraction(tau)))


def interaction(cov: pd.DataFrame, label: str, set_name: str) -> dict | None:
    """OLS: delta ~ L + wet + L:wet (+ season FE), HC3. Tests whether the switch-off effect
    differs between nights with and without rain at the site in the window."""
    import statsmodels.formula.api as smf
    d = cov.assign(L=(cov.group == "lights").astype(int), wet=(cov.Precipitation.fillna(0) > 0).astype(int))
    if d.wet.nunique() < 2:
        return None
    f = "delta ~ L * wet" + (" + C(season)" if d.season.nunique() > 1 else "")
    fit = smf.ols(f, data=d).fit(cov_type="HC3")
    return dict(analysis=label, season_set=set_name, n=int(fit.nobs),
                tau_dry=fit.params["L"], se_tau_dry=fit.bse["L"],
                extra_tau_wet=fit.params["L:wet"], se_extra_wet=fit.bse["L:wet"],
                p_interaction_two_sided=fit.pvalues["L:wet"],
                n_wet_lights=int(((d.L == 1) & (d.wet == 1)).sum()),
                n_wet_control=int(((d.L == 0) & (d.wet == 1)).sum()))


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config/analysis.yaml").read_text())
    stations = yaml.safe_load((ROOT / "config/stations.yaml").read_text())["stations"]
    es = cfg["event_study"]
    rng = np.random.default_rng(es["random_seed"] + 1)
    sched, camp, sky, met = load_inputs(stations)
    season_sets = {"exploratory": cfg["seasons"]["exploratory"], "confirmatory": cfg["seasons"]["confirmatory"],
                   "all": cfg["seasons"]["exploratory"] + cfg["seasons"]["confirmatory"]}
    stypes = es["schedule_types"]
    rows, interactions = [], []
    for site in (es["target"], es["secondary"]):
        for ref in (None, es["primary_reference"], *es.get("alt_references", [])):
            y = analysed_series(sky, site, ref, cfg)
            label = site if ref is None else f"{site}-{ref}"
            for set_name, seasons in season_sets.items():
                s = sched[sched.season.isin(seasons)]
                c = camp[camp.season.isin(seasons)]
                L = M.lights_events(s, stypes)
                C = M.control_events(s, c, stypes, es["control_nights"]["weeks_before_campaign"],
                                     es["control_nights"]["weeks_after_campaign"])
                for w in (60, 90, 120):
                    tab = pd.concat([M.steps_table(y, L, w, es["min_readings_per_side"]),
                                     M.steps_table(y, C, w, es["min_readings_per_side"])], ignore_index=True)
                    variants = {"all nights": tab}
                    if w == 90:
                        cov = meteo_covariates(met, site, tab, w)
                        if "Precipitation" in cov:
                            dry = cov[cov.Precipitation.fillna(0) <= 0]
                            variants["dry"] = dry
                            variants["wet"] = cov[cov.Precipitation.fillna(0) > 0]
                            interactions.append(interaction(cov, label, set_name))
                            if "RelativeHumidity" in cov:
                                variants["dry & RH<=95%"] = dry[dry.RelativeHumidity <= 95]
                    for vname, t in variants.items():
                        r = dict(analysis=label, season_set=set_name, window_min=w, subset=vname)
                        r.update(effect(t, es, rng))
                        rows.append(r)
    out = pd.DataFrame(rows)
    (RES / "tables").mkdir(parents=True, exist_ok=True)
    out.to_csv(RES / "tables/sensitivity.csv", index=False)
    print(out.round(3).to_markdown(index=False))
    inter = pd.DataFrame([r for r in interactions if r])
    inter.to_csv(RES / "tables/interaction_lights_x_rain.csv", index=False)
    print(inter.round(3).to_markdown(index=False))


if __name__ == "__main__":
    main()
