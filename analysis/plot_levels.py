"""Figure of nightly sky-brightness levels at Porto de Vigo, one column per winter.

Reads only results/tables/nightly_levels.csv (written by analysis/diagnostics.py), so it can
be redrawn without the raw MeteoGalicia data.

Top row:    nightly median brightness at Porto de Vigo (dark, moonless readings 21-04 UTC).
            Clear nights in blue, other nights in grey; black line = 15-night rolling median
            of the clear nights.
Bottom row: Porto de Vigo minus Forcarei on clear nights, with the median of each winter.
Clear night = relative humidity <= 90 % and no precipitation at Forcarei (as in diagnostics.py).
Shaded band = Christmas lighting campaign.

Output: results/figures/levels_by_winter.png
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CLEAR, OTHER, LINE, SHADE = "#257de0", "#bdbdbd", "#191919", "#fbe7b5"
WINTERS = [("2023–24", "2023-08-31", "2024-03-01"),
           ("2024–25", "2024-08-31", "2025-03-01"),
           ("2025–26", "2025-08-31", "2026-03-01")]


def main() -> None:
    nl = pd.read_csv(ROOT / "results/tables/nightly_levels.csv", parse_dates=["night"])
    wide = nl.pivot(index="night", columns="site", values="mag").sort_index()
    clear = nl[nl.site == "forcarei"].set_index("night").clear.reindex(wide.index).fillna(False).astype(bool)
    camp = nl[nl.site == "porto_vigo"].set_index("night").campaign.reindex(wide.index).fillna(False).astype(bool)
    porto = wide["porto_vigo"]
    diff = wide["porto_vigo"] - wide["forcarei"]
    roll = porto[clear].rolling(15, min_periods=5, center=True).median()

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                         "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), sharey="row",
                             gridspec_kw=dict(height_ratios=[1.5, 1], hspace=0.12, wspace=0.08))
    for j, (name, a, b) in enumerate(WINTERS):
        sel = (wide.index >= a) & (wide.index < b)
        idx = wide.index[sel]
        for ax in axes[:, j]:
            c = camp[sel]
            if c.any():
                ax.axvspan(c[c].index.min(), c[c].index.max() + pd.Timedelta(days=1), color=SHADE, lw=0, zorder=0)
            ax.grid(axis="y", color="#e6e6e6", lw=0.6, zorder=0)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.set_xlim(pd.Timestamp(a), pd.Timestamp(b))
            ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[9, 10, 11, 12, 1, 2]))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        t = axes[0, j]
        cs, os_ = sel & clear.values, sel & ~clear.values
        t.scatter(wide.index[os_], porto[os_], s=9, color=OTHER, lw=0, zorder=2, label="other nights (cloud, humidity or rain)")
        t.scatter(wide.index[cs], porto[cs], s=16, color=CLEAR, edgecolor="white", lw=0.5, zorder=3, label="clear nights")
        r = roll[(roll.index >= a) & (roll.index < b)]
        t.plot(r.index, r.values, color=LINE, lw=2, zorder=4, label="15-night median, clear nights")
        t.set_title(name, fontsize=10, color="#191919")
        t.tick_params(labelbottom=False)
        d = axes[1, j]
        dc = diff[sel & clear.values].dropna()
        d.scatter(dc.index, dc.values, s=16, color=CLEAR, edgecolor="white", lw=0.5, zorder=3)
        if len(dc):
            m = dc.median()
            d.axhline(m, color=LINE, lw=1.5, zorder=4)
            d.text(pd.Timestamp(a) + pd.Timedelta(days=3), -2.45, f"winter median {m:.2f}", ha="left", va="top",
                   fontsize=8, color="#191919")
    axes[0, 0].set_ylabel("Porto de Vigo\n(mag/arcsec², darker ↑)")
    axes[1, 0].set_ylabel("Porto de Vigo − Forcarei,\nclear nights (mag)")
    h, l = axes[0, 0].get_legend_handles_labels()
    h.append(plt.Rectangle((0, 0), 1, 1, color=SHADE)); l.append("Christmas lighting campaign")
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, -0.01))
    fig.subplots_adjust(left=0.1, right=0.99, top=0.94, bottom=0.13)
    out = ROOT / "results/figures/levels_by_winter.png"
    fig.savefig(out, dpi=300)
    print(out.relative_to(ROOT))
    for name, a, b in WINTERS:
        s = (wide.index >= a) & (wide.index < b)
        rr = roll[(roll.index >= a) & (roll.index < b)]
        print(name, "clear nights", int((s & clear.values).sum()), "roll range", round(rr.min(), 2), round(rr.max(), 2),
              "diff median", round(diff[s & clear.values].median(), 2))


if __name__ == "__main__":
    main()
