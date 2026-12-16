"""Workflow diagram of the study (open data -> RDF knowledge graph -> SPARQL -> statistics -> results).

Output: docs/figures/workflow.png and .pdf
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INK, SUB, EDGE = "#191919", "#666666", "#8a8a8a"
BANDS = [  # (title, band colour, boxes)
    ("1  Open data", "#f2f2f2", ["MeteoGalicia\nSQM sky brightness + weather\n(10-min data)",
                                 "Concello de Vigo\nChristmas lighting schedules\n(press announcements)",
                                 "OpenStreetMap, Wikidata,\nIGN/CNIG: Porta do Sol and\nmunicipal boundary of Vigo"]),
    ("2  RDF knowledge graph", "#e3eefb", ["Observations (SOSA/SSN)\n+ Sun and Moon altitude\n(astronomical night, no Moon)",
                                           "Lighting nights\n(Event, OWL-Time): switch-on\nand switch-off instants (UTC)",
                                           "Places (GeoSPARQL)\nsensor points, Porta do Sol,\nmunicipal polygon"]),
    ("3  SPARQL queries", "#e3eefb", ["Dark, moonless\nsky-brightness readings\n+ meteorology",
                                      "Lighting schedule\nand campaigns",
                                      "Geometries\n→ map, distances,\nGeoPackage for QGIS"]),
    ("4  Statistical study", "#fdf0e6", ["Step at the switch-off\nvs control nights\n(difference-in-differences)",
                                         "Permutation test, bootstrap,\nplacebo times,\nchange-point scan",
                                         "Weather adjustment,\nrain interaction,\neach winter + meta-analysis"]),
    ("5  Results", "#f2f2f2", ["Map of the stations\nand distances\nto Porta do Sol",
                               "Article and\npublic repository\n(code, queries, graphs)",
                               "Effect of the lights at\nPorto de Vigo and Illas Cíes\n(tables and figures)"]),
]
ARROWS = {0: [(0, 0), (1, 1), (2, 2)],   # data -> graph
          1: [(0, 0), (1, 1), (2, 2)],   # graph -> queries
          2: [(0, 0), (1, 0)],           # queries -> statistics
          3: [(2, 2)]}                   # statistics -> results

W, H, BW, BH, GAP_X, ROW = 10.6, 9.4, 2.45, 0.95, 0.28, 1.78
X0 = 2.4


def box_xy(r, c):
    x = X0 + c * (BW + GAP_X)
    y = H - 0.55 - r * ROW - BH
    return x, y


def main():
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    for r, (title, colour, boxes) in enumerate(BANDS):
        _, y = box_xy(r, 0)
        ax.add_patch(FancyBboxPatch((0.15, y - 0.25), W - 0.3, BH + 0.5, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=colour, ec="none", zorder=0))
        ax.text(0.35, y + BH / 2, title.replace("  ", "\n", 1).replace("RDF knowledge graph", "RDF knowledge\ngraph"), ha="left", va="center", fontsize=10.5,
                fontweight="bold", color=INK, linespacing=1.4)
        for c, label in enumerate(boxes):
            x, y = box_xy(r, c)
            ax.add_patch(FancyBboxPatch((x, y), BW, BH, boxstyle="round,pad=0,rounding_size=0.1",
                                        fc="white", ec=EDGE, lw=1, zorder=2))
            ax.text(x + BW / 2, y + BH / 2, label, ha="center", va="center", fontsize=8.3, color=INK,
                    linespacing=1.25, zorder=3)

    def arrow(a, b, **kw):
        (r1, c1), (r2, c2) = a, b
        x1, y1 = box_xy(r1, c1); x2, y2 = box_xy(r2, c2)
        if r1 == r2:  # horizontal
            p, q = (x1 + BW, y1 + BH / 2), (x2, y2 + BH / 2)
        else:
            p, q = (x1 + BW / 2, y1), (x2 + BW / 2, y2 + BH)
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, color=SUB, lw=1.1,
                                     shrinkA=1, shrinkB=1, zorder=1, **kw))

    for r, pairs in ARROWS.items():
        for c1, c2 in pairs:
            arrow((r, c1), (r + 1, c2))
    # results: effect -> article <- map
    x0, y0 = box_xy(4, 0); x1, y1 = box_xy(4, 1); x2, y2 = box_xy(4, 2)
    for p_, q_ in (((x2, y2 + BH / 2), (x1 + BW, y1 + BH / 2)), ((x0 + BW, y0 + BH / 2), (x1, y1 + BH / 2))):
        ax.add_patch(FancyArrowPatch(p_, q_, arrowstyle="-|>", mutation_scale=11, color=SUB, lw=1.1, zorder=1))
    # geometries -> map, routed along the right margin and under the results row
    gx, gy = box_xy(2, 2)
    xr, yb = gx + BW + 0.18, y0 - 0.14
    ax.plot([gx + BW, xr, xr, x0 + BW / 2], [gy + BH / 2, gy + BH / 2, yb, yb], color=SUB, lw=1.1, zorder=1)
    ax.add_patch(FancyArrowPatch((x0 + BW / 2, yb), (x0 + BW / 2, y0), arrowstyle="-|>", mutation_scale=11,
                                 color=SUB, lw=1.1, shrinkA=0, shrinkB=1, zorder=1))
    # statistics flow left -> right
    arrow((3, 0), (3, 1)); arrow((3, 1), (3, 2))
    # the knowledge graph is stored in a triplestore
    x1_, y = box_xy(1, 1)
    ax.text(x1_ + BW + GAP_X / 2, y - 0.17, "stored and queried in an Oxigraph triplestore", ha="center",
            va="center", fontsize=7.5, style="italic", color=SUB,
            bbox=dict(boxstyle="round,pad=0.15", fc="#e3eefb", ec="none"))
    out = ROOT / "docs/figures/workflow"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(f"{out}.png", dpi=300, bbox_inches="tight")
    fig.savefig(f"{out}.pdf", bbox_inches="tight")
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
