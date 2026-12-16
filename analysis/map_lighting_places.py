"""Map of the places with Christmas lighting in Vigo and the SQM of Porto de Vigo, with altitudes.

Same method and style as analysis/map_sensors.py (TFM-IA, Figura 4.2): every geometry is read
from the RDF graph with SPARQL (geo:hasGeometry/geo:asWKT, wgs84:alt), parsed with shapely and
drawn with geopandas on the IGN/CNIG municipal polygon (lightgreen, black edges, no basemap).
Left: the municipality with the zoom window. Right: the city centre with the lighting elements
(kg/places/vigo_christmas_lighting_places.ttl) and the SQM.

Outputs: results/figures/map_lighting_places.png, results/tables/lighting_places.csv

Usage:
    python analysis/map_lighting_places.py
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib
import pandas as pd
from matplotlib.patches import Rectangle
from rdflib import Graph
from shapely import wkt

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

Q_ELEMENTS = """
PREFIX geo:   <http://www.opengis.net/ont/geosparql#>
PREFIX rdfs:  <http://www.w3.org/2000/01/rdf-schema#>
PREFIX wgs84: <http://www.w3.org/2003/01/geo/wgs84_pos#>
PREFIX vcl:   <http://example.org/vcl#>
SELECT ?e ?label ?wkt ?alt WHERE {
  ?e a vcl:LightingElement ; rdfs:label ?label ; geo:hasGeometry ?g .
  ?g geo:asWKT ?wkt . OPTIONAL { ?g wgs84:alt ?alt }
  FILTER (lang(?label) = "en")
}"""
Q_SQM = """
PREFIX geo:   <http://www.opengis.net/ont/geosparql#>
PREFIX wgs84: <http://www.w3.org/2003/01/geo/wgs84_pos#>
PREFIX vcl:   <http://example.org/vcl#>
SELECT ?wkt ?alt WHERE {
  ?s vcl:studyRole vcl:TargetSite ; geo:hasGeometry ?g . ?g geo:asWKT ?wkt ; wgs84:alt ?alt .
}"""
Q_VIGO = """
PREFIX geo:  <http://www.opengis.net/ont/geosparql#>
PREFIX vcl:  <http://example.org/vcl#>
SELECT ?wkt WHERE { vcl:Vigo geo:hasGeometry/geo:asWKT ?wkt . }"""

SHORT = {  # short labels for the map
    "Christmas tree": "Christmas tree (Porta do Sol)",
    "Gift box": "Gift box (Gran Vía × Urzáiz)",
    "Decorative elements along Rúa Policarpo Sanz": "Decorations (Rúa Policarpo Sanz)",
    "Ferris wheel": "Ferris wheel (Colón × Pr. Compostela)",
    "Christmas bauble": "Bauble (A Farola, Rúa do Príncipe)",
    "Public square of the Vialia shopping centre": "Vialia public square",
}
# label offsets in points, chosen so that the labels do not overlap
OFFSET = {
    "Christmas tree": (-60, -40), "Gift box": (-190, -30), "Ferris wheel": (12, 10),
    "Christmas bauble": (-170, -30), "Decorative elements along Rúa Policarpo Sanz": (-10, 22),
    "Public square of the Vialia shopping centre": (-60, 40),
}
MARKER = {"Christmas tree": "^", "Gift box": "s", "Ferris wheel": "o", "Christmas bauble": "D"}
EL = "#c45a00"     # one colour for all elements: identity is given by marker shape and label
SQM = "#d00000"


def strip_crs(s: str) -> str:
    s = s.strip()
    return s[s.find(">") + 1:].strip() if s.startswith("<") else s


def main() -> None:
    g = Graph()
    for ttl in sorted((ROOT / "kg").glob("*/*.ttl")):
        if "derived" not in ttl.parts:
            g.parse(ttl)
    els = [(str(r.label), wkt.loads(strip_crs(str(r.wkt))), int(float(r.alt)))
           for r in g.query(Q_ELEMENTS)]
    s = list(g.query(Q_SQM))[0]
    sqm, sqm_alt = wkt.loads(strip_crs(str(s.wkt))), int(float(s.alt))
    vigo = wkt.loads(strip_crs(str(list(g.query(Q_VIGO))[0].wkt)))

    pd.DataFrame([dict(element=n, geometry=e.geom_type, lon=round(e.centroid.x, 6),
                       lat=round(e.centroid.y, 6), altitude_m=a) for n, e, a in els]
                 + [dict(element="SQM Porto de Vigo", geometry="Point", lon=sqm.x, lat=sqm.y,
                         altitude_m=sqm_alt)]).to_csv(ROOT / "results/tables/lighting_places.csv",
                                                       index=False)

    poly = gpd.GeoDataFrame(geometry=[vigo], crs="OGC:CRS84")
    x0, x1, y0, y1 = -8.7300, -8.7080, 42.2325, 42.2435
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw=dict(width_ratios=[1, 1.45]))

    poly.plot(ax=a1, edgecolor="black", facecolor="lightgreen")
    a1.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="black", lw=1.2))
    a1.plot(sqm.x, sqm.y, "o", color=SQM, ms=5)
    a1.set_title("Municipality of Vigo", fontsize=10)
    a1.set_aspect(1 / 0.74)   # cos(42.2°)

    poly.plot(ax=a2, edgecolor="black", facecolor="lightgreen")
    for name, e, alt in els:
        txt = f"{SHORT.get(name, name)}, {alt} m"
        if e.geom_type == "Point":
            a2.plot(e.x, e.y, MARKER.get(name, "o"), color=EL, mec="black", mew=0.6, ms=9, zorder=4)
            at = (e.x, e.y)
        elif e.geom_type == "LineString":
            a2.plot(*e.xy, "-", color=EL, lw=3.2, solid_capstyle="round", zorder=3)
            at = e.interpolate(0.5, normalized=True).coords[0]
        else:
            a2.fill(*e.exterior.xy, fc=EL, alpha=0.35, ec=EL, lw=1.5, zorder=3)
            at = (e.centroid.x, e.centroid.y)
        a2.annotate(txt, at, xytext=OFFSET.get(name, (8, 8)), textcoords="offset points", fontsize=8.5,
                    arrowprops=dict(arrowstyle="-", color="0.3", lw=0.6),
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="0.6", lw=0.5))
    a2.plot(sqm.x, sqm.y, "o", color=SQM, mec="black", mew=0.6, ms=10, zorder=5)
    a2.annotate(f"SQM Porto de Vigo, {sqm_alt} m", (sqm.x, sqm.y), xytext=(-60, 16),
                textcoords="offset points", fontsize=8.5, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color="0.3", lw=0.6),
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=SQM, lw=0.8))
    a2.set_xlim(x0, x1)
    a2.set_ylim(y0, y1)
    a2.set_aspect(1 / 0.74)
    a2.set_title("City centre: places with Christmas lighting and the SQM", fontsize=10)
    a2.text(0.01, 0.01, "Altitudes: ground level (m), AWS Terrain Tiles / EU-DEM; SQM: MeteoGalicia.\n"
            "Geometries: © OpenStreetMap contributors. Boundary: IGN/CNIG.",
            transform=a2.transAxes, fontsize=7, color="0.25", va="bottom")
    for ax in (a1, a2):
        ax.tick_params(labelsize=7)
        ax.set_xlabel("")  # plain degree ticks, as in the TFM figure
        ax.set_ylabel("")
    fig.suptitle("Places with Christmas lighting in Vigo and the SQM of Porto de Vigo", fontsize=12)
    fig.tight_layout()
    fig.savefig(ROOT / "results/figures/map_lighting_places.png", dpi=300, bbox_inches="tight")
    print(pd.read_csv(ROOT / "results/tables/lighting_places.csv").to_string(index=False))


if __name__ == "__main__":
    main()
