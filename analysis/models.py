"""Statistical models of the event study (see docs/methods.md for the maths).

Notation
--------
m_s(t)      SQM reading of site s at time t (mag/arcsec^2; larger = darker)
F_s(t)      relative radiance, F = 10^(-0.4 m)
T_n         scheduled switch-off instant of night n (from the knowledge graph)
w           half-window (minutes)
y_n         series analysed on night n: m_target(t) or m_target(t) - m_ref(t)
Delta_n     step at the switch-off:  median{y_n(t): T_n < t <= T_n + w}
                                   - median{y_n(t): T_n - w <= t < T_n}
tau         difference-in-differences effect:
            mean(Delta_n | lights nights) - mean(Delta_n | control nights)
f           share of the pre-switch-off sky radiance due to the lights:
            f = 1 - 10^(-0.4 tau)
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Photometric conversions
# ---------------------------------------------------------------------------

def mag_to_flux(m):
    """Relative radiance from SQM magnitude (arbitrary but common zero point)."""
    return 10.0 ** (-0.4 * np.asarray(m, dtype=float))


def lights_fraction(tau_mag):
    """Fraction of the (lights-on) zenith radiance removed by switching off.

    If the sky darkens by tau magnitudes when the lights go off,
    F_off / F_on = 10^(-0.4 tau), hence f = 1 - 10^(-0.4 tau).
    """
    return 1.0 - 10.0 ** (-0.4 * np.asarray(tau_mag, dtype=float))


# ---------------------------------------------------------------------------
# Event construction
# ---------------------------------------------------------------------------

@dataclass
class Event:
    night: pd.Timestamp     # evening date
    t0: pd.Timestamp        # (real or counterfactual) switch-off instant, UTC
    season: str
    group: str              # 'lights' | 'control' | 'placebo'
    schedule: str


def season_of(date: pd.Timestamp, campaigns: pd.DataFrame, weeks_before: int, weeks_after: int):
    for c in campaigns.itertuples():
        lo = c.start - pd.Timedelta(weeks=weeks_before)
        hi = c.end + pd.Timedelta(weeks=weeks_after)
        if lo <= date <= hi:
            return c.season
    return None


def is_weekday_evening(date: pd.Timestamp) -> bool:
    """Sun-Wed evenings (dayofweek: Mon=0 ... Sun=6)."""
    return date.dayofweek in (6, 0, 1, 2)


def lights_events(schedule: pd.DataFrame, schedule_types: list[str]) -> list[Event]:
    sel = schedule[schedule.scheduleType.isin(schedule_types)]
    return [Event(r.date, r.switchOff, r.season, "lights", r.scheduleType) for r in sel.itertuples()]


def control_events(schedule: pd.DataFrame, campaigns: pd.DataFrame, schedule_types: list[str],
                   weeks_before: int, weeks_after: int) -> list[Event]:
    """Counterfactual switch-off instants on nights without lights.

    For each season and schedule type, the modal UTC clock time of the switch-off
    is placed on every lights-free night of the same weekday class within
    `weeks_before` weeks before the campaign start and `weeks_after` weeks after
    its end.
    """
    out = []
    lit_dates = set(schedule.date)
    for c in campaigns.itertuples():
        for stype in schedule_types:
            s = schedule[(schedule.season == c.season) & (schedule.scheduleType == stype)]
            if s.empty:
                continue
            offset = (s.switchOff - s.date.dt.tz_localize("UTC")).mode().iloc[0]
            weekday_class = stype == "WeekdaySchedule"
            days = list(pd.date_range(c.start - pd.Timedelta(weeks=weeks_before), c.start - pd.Timedelta(days=1)))
            days += list(pd.date_range(c.end + pd.Timedelta(days=1), c.end + pd.Timedelta(weeks=weeks_after)))
            for d in days:
                if d in lit_dates or is_weekday_evening(d) != weekday_class:
                    continue
                out.append(Event(d, d.tz_localize("UTC") + offset, c.season, "control", stype))
    return out


# ---------------------------------------------------------------------------
# Step estimator
# ---------------------------------------------------------------------------

def step(y: pd.Series, t0: pd.Timestamp, w_min: int, min_n: int) -> float:
    """Median after minus median before t0 within +/- w minutes (NaN if too few readings)."""
    w = pd.Timedelta(minutes=w_min)
    before = y[(y.index >= t0 - w) & (y.index < t0)]
    after = y[(y.index > t0) & (y.index <= t0 + w)]
    if len(before) < min_n or len(after) < min_n:
        return np.nan
    return float(after.median() - before.median())


def steps_table(y: pd.Series, events: list[Event], w_min: int, min_n: int, shift_min: int = 0) -> pd.DataFrame:
    rows = []
    sh = pd.Timedelta(minutes=shift_min)
    for e in events:
        d = step(y, e.t0 + sh, w_min, min_n)
        rows.append(dict(night=e.night, t0=e.t0 + sh, season=e.season, group=e.group,
                         schedule=e.schedule, delta=d))
    return pd.DataFrame(rows).dropna(subset=["delta"])


# ---------------------------------------------------------------------------
# Inference
# ---------------------------------------------------------------------------

def did(tab: pd.DataFrame) -> float:
    return float(tab.loc[tab.group == "lights", "delta"].mean() - tab.loc[tab.group == "control", "delta"].mean())


def permutation_test(tab: pd.DataFrame, n_perm: int, rng: np.random.Generator) -> tuple[float, np.ndarray]:
    """One-sided p-value for H1: tau > 0, permuting group labels within season."""
    obs = did(tab)
    deltas = tab.delta.to_numpy()
    groups = tab.group.to_numpy()
    strata = [np.flatnonzero(tab.season.to_numpy() == s) for s in tab.season.unique()]
    null = np.empty(n_perm)
    g = groups.copy()
    for b in range(n_perm):
        for idx in strata:
            g[idx] = rng.permutation(groups[idx])
        null[b] = deltas[g == "lights"].mean() - deltas[g == "control"].mean()
    p = (1 + np.sum(null >= obs)) / (n_perm + 1)
    return float(p), null


def bootstrap_ci(tab: pd.DataFrame, n_boot: int, rng: np.random.Generator, alpha: float = 0.05):
    """Percentile CI for tau, resampling nights within (season, group) cells."""
    cells = [tab.loc[(tab.season == s) & (tab.group == g), "delta"].to_numpy()
             for s in tab.season.unique() for g in ("lights", "control")]
    labels = [g for s in tab.season.unique() for g in ("lights", "control")]
    est = np.empty(n_boot)
    for b in range(n_boot):
        lights, ctrl = [], []
        for x, g in zip(cells, labels):
            if len(x) == 0:
                continue
            r = x[rng.integers(0, len(x), len(x))]
            (lights if g == "lights" else ctrl).append(r)
        est[b] = np.concatenate(lights).mean() - np.concatenate(ctrl).mean()
    lo, hi = np.quantile(est, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi), float(est.std(ddof=1))


def scan(y: pd.Series, lights: list[Event], control: list[Event], offsets: range, w_min: int, min_n: int,
         n_perm: int, rng: np.random.Generator) -> tuple[pd.DataFrame, float]:
    """Effect as a function of the assumed switch-off offset, with a max-T corrected p-value.

    The same offset is applied to lights and control nights. The family-wise
    p-value compares the maximum observed tau over offsets with the
    distribution of the maximum under within-season label permutation.
    """
    tabs = {k: pd.concat([steps_table(y, lights, w_min, min_n, k),
                          steps_table(y, control, w_min, min_n, k)]) for k in offsets}
    obs = pd.Series({k: did(t) for k, t in tabs.items()})
    maxnull = np.full(n_perm, -np.inf)
    for k, t in tabs.items():
        _, null = permutation_test(t, n_perm, np.random.default_rng(rng.integers(1 << 32)))
        maxnull = np.maximum(maxnull, null)
    p_fwer = (1 + np.sum(maxnull >= obs.max())) / (n_perm + 1)
    return obs.rename("tau").to_frame(), float(p_fwer)


def placebo_taus(y: pd.Series, lights: list[Event], control: list[Event], offsets: list[int],
                 w_min: int, min_n: int) -> pd.DataFrame:
    """tau at fake switch-off instants where the lights do not change state.

    Negative offsets (lights on on both sides) and offsets larger than the
    window (lights off on both sides) give an empirical null that includes the
    natural evolution of skyglow through the night (curfews of other lighting,
    traffic, airglow), which permutation alone does not capture.
    """
    rows = []
    for k in offsets:
        t = pd.concat([steps_table(y, lights, w_min, min_n, k), steps_table(y, control, w_min, min_n, k)])
        rows.append(dict(offset_min=k, tau=did(t), n_lights=(t.group == "lights").sum(),
                         n_control=(t.group == "control").sum()))
    return pd.DataFrame(rows)


def minimum_detectable_effect(se: float, alpha: float = 0.05, power: float = 0.8) -> float:
    from scipy.stats import norm
    return float((norm.ppf(1 - alpha) + norm.ppf(power)) * se)
