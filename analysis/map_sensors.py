"""Map of the SQMs of Vigo and the Illas Cies on the municipal polygon of Vigo, built from
the graph, and geodesic distances from every SQM to the reference centre (Porta do Sol).

Method and style of the TFM-IA (Tilve 2025, doi:10.5281/zenodo.18679318), section 4.2
"Comparativa de representaciones geoespaciales en RDF", Figura 4.2 "Poligono que representa
Vigo realizado a partir de datos del Instituto Geografico Nacional publicados en formato de
la ontologia geosparql" (p. 49), produced with varios/coordenadasCNIG_v2.py:
  * the municipal boundary of Vigo (CNIG/IGN lines merged and polygonized, stored as a
    GeoSPARQL geo:asWKT MultiPolygon in kg/places/vigo_boundary.ttl);
  * the SQMs and Porta do Sol as geo:Point geometries (geo:hasGeometry/geo:asWKT);
all read from the RDF graph with SPARQL, parsed with shapely, put in a GeoDataFrame and drawn
with geopandas.plot(edgecolor="black", facecolor="lightgreen"), plt.title, plt.axis("equal"),
plain axes in degrees and no basemap, as in the TFM figure.

Outputs: results/figures/map_sensors.png, results/tables/distances_to_centre.csv,
         kg/derived/distances_to_centre.ttl (distances as triples)

Usage:
    python analysis/map_sensors.py
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import XSD
from shapely import wkt

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VCL = Namespace("http://example.org/vcl#")

Q_SENSORS = """
PREFIX geo:  <http://www.opengis.net/ont/geosparql#>
PREFIX sosa: <http://www.w3.org/ns/sosa/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vcl:  <http://example.org/vcl#>
SELECT ?s ?label ?wkt ?role WHERE {
  ?s a sosa:Sensor ; rdfs:label ?label ; geo:hasGeometry/geo:asWKT ?wkt .
  OPTIONAL { ?s vcl:studyRole ?role }
}"""
Q_CENTRE = """
PREFIX geo:  <http://www.opengis.net/ont/geosparql#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vcl:  <http://example.org/vcl#>
SELECT ?c ?label ?wkt WHERE {
  ?c vcl:isReferenceCentre true ; rdfs:label ?label ; geo:hasGeometry/geo:asWKT ?wkt .
  FILTER (lang(?label) = "gl")
}"""
Q_VIGO = """
PREFIX geo:  <http://www.opengis.net/ont/geosparql#>
PREFIX vcl:  <http://example.org/vcl#>
SELECT ?wkt WHERE { vcl:Vigo geo:hasGeometry/geo:asWKT ?wkt . }"""


def geodesic_km(lon1, lat1, lon2, lat2) -> float:
    """Distance on the WGS84 ellipsoid (pyproj if available, else haversine on R = 6371.0088 km)."""
    try:
        from pyproj import Geod
        return Geod(ellps="WGS84").inv(lon1, lat1, lon2, lat2)[2] / 1000
    except ImportError:
        p1, l1, p2, l2 = map(np.radians, (lat1, lon1, lat2, lon2))
        a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin((l2 - l1) / 2) ** 2
        return float(2 * 6371.0088 * np.arcsin(np.sqrt(a)))


def strip_crs(s: str) -> str:
    s = s.strip()
    return s[s.find(">") + 1:].strip() if s.startswith("<") else s


def main() -> None:
    g = Graph()
    for ttl in sorted((ROOT / "kg").glob("*/*.ttl")):
        if "derived" not in ttl.parts:
            g.parse(ttl, format="turtle")
    sensors = [(str(r.s), str(r.label), wkt.loads(strip_crs(str(r.wkt))), str(r.role) if r.role else "")
               for r in g.query(Q_SENSORS)]
    c = list(g.query(Q_CENTRE))[0]
    centre = wkt.loads(strip_crs(str(c.wkt)))
    vigo = wkt.loads(strip_crs(str(list(g.query(Q_VIGO))[0].wkt)))

    rows = []
    out = Graph()
    out.bind("vcl", VCL)
    for iri, label, pt, role in sensors:
        d = geodesic_km(centre.x, centre.y, pt.x, pt.y)
        rows.append(dict(sensor=label, iri=iri, lon=pt.x, lat=pt.y, role=role.rsplit("#", 1)[-1],
                         distance_km=round(d, 2)))
        out.add((URIRef(iri), VCL.distanceToLightsKm,
                 Literal(f"{d:.2f}", datatype=XSD.decimal)))
    dist = pd.DataFrame(rows).sort_values("distance_km")
    (ROOT / "results/tables").mkdir(parents=True, exist_ok=True)
    dist.to_csv(ROOT / "results/tables/distances_to_centre.csv", index=False)
    (ROOT / "kg/derived").mkdir(parents=True, exist_ok=True)
    out.serialize(ROOT / "kg/derived/distances_to_centre.ttl", format="turtle")
    print(dist.to_string(index=False))

    # --- map in the style of TFM Figura 4.2 (coordenadasCNIG_v2.py) -------------------
    poligono = gpd.GeoDataFrame(geometry=[vigo], crs="OGC:CRS84")
    # SQMs of Vigo and Cies: points inside the municipal envelope (Porto de Vigo stands on the quay)
    zona = vigo.envelope.buffer(0.01)
    sqm = dist[[zona.contains(wkt.loads(f"POINT({r.lon} {r.lat})")) for r in dist.itertuples()]]
    puntos = gpd.GeoDataFrame(sqm, geometry=gpd.points_from_xy(sqm.lon, sqm.lat), crs="OGC:CRS84")

    ax = poligono.plot(edgecolor="black", facecolor="lightgreen", figsize=(8, 6))
    puntos.plot(ax=ax, color="red", markersize=30, zorder=3)
    for r in puntos.itertuples():
        ax.annotate(f"{r.sensor}\n{r.distance_km:.2f} km", (r.lon, r.lat), xytext=(6, 6),
                    textcoords="offset points", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
    ax.plot(centre.x, centre.y, marker="*", color="gold", markeredgecolor="black", markersize=14,
            linestyle="None", zorder=4)
    ax.annotate(str(c.label), (centre.x, centre.y), xytext=(6, -14), textcoords="offset points", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
    plt.title("Municipal polygon of Vigo with the Porto de Vigo and Illas Cíes SQMs and Porta do Sol")
    plt.axis("equal")
    ax.set_xlabel("")  # the TFM figure shows plain degree ticks without CRS axis names
    ax.set_ylabel("")
    (ROOT / "results/figures").mkdir(parents=True, exist_ok=True)
    plt.savefig(ROOT / "results/figures/map_sensors.png", dpi=300)


if __name__ == "__main__":
    main()
