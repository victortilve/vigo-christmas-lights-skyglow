"""Export the geometries of the knowledge graph to a GeoPackage for QGIS / GeoServer.

Every layer is the result of a SPARQL query over kg/*/*.ttl (geo:hasGeometry/geo:asWKT,
CRS84 = EPSG:4326 lon/lat), so QGIS shows exactly what the analysis uses:
  sqm_sensors        sosa:Sensor points with study role and distance to Porta do Sol (km)
  reference_centre   vcl:isReferenceCentre (Porta do Sol)
  vigo_boundary      municipal polygon of Vigo (IGN/CNIG lines, kg/places/vigo_boundary.ttl)
  lighting_places_points / _lines / _polygons  vcl:LightingElement places with altitude
                     (kg/places/vigo_christmas_lighting_places.ttl)

Usage:
    python tools/export_gpkg.py [--out results/gis/vigo_skyglow.gpkg]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import geopandas as gpd
from rdflib import Graph
from shapely import wkt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from map_sensors import Q_CENTRE, Q_SENSORS, Q_VIGO, geodesic_km, strip_crs  # noqa: E402
from map_lighting_places import Q_ELEMENTS as Q_LIGHTING_PLACES  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "results/gis/vigo_skyglow.gpkg")
    a = ap.parse_args()
    g = Graph()
    for ttl in sorted((ROOT / "kg").glob("*/*.ttl")):
        if "derived" not in ttl.parts:
            g.parse(ttl, format="turtle")

    c = list(g.query(Q_CENTRE))[0]
    centre = wkt.loads(strip_crs(str(c.wkt)))
    sensors = []
    for r in g.query(Q_SENSORS):
        p = wkt.loads(strip_crs(str(r.wkt)))
        sensors.append(dict(iri=str(r.s), label=str(r.label),
                            role=str(r.role).rsplit("#", 1)[-1] if r.role else "",
                            distance_to_porta_do_sol_km=round(geodesic_km(centre.x, centre.y, p.x, p.y), 2),
                            geometry=p))
    layers = {
        "sqm_sensors": gpd.GeoDataFrame(sensors, crs="EPSG:4326"),
        "reference_centre": gpd.GeoDataFrame([dict(iri=str(c.c), label=str(c.label), geometry=centre)],
                                             crs="EPSG:4326"),
        "vigo_boundary": gpd.GeoDataFrame([dict(label="Vigo", source="IGN/CNIG, CC BY 4.0",
                                                geometry=wkt.loads(strip_crs(str(r.wkt))))
                                           for r in g.query(Q_VIGO)], crs="EPSG:4326"),
    }
    el = [dict(iri=str(r.e), label=str(r.label), altitude_m=float(r.alt) if r.alt else None,
               geometry=wkt.loads(strip_crs(str(r.wkt)))) for r in g.query(Q_LIGHTING_PLACES)]
    for gtype, suffix in (("Point", "points"), ("LineString", "lines"), ("Polygon", "polygons")):
        part = [e for e in el if e["geometry"].geom_type == gtype]
        if part:  # one layer per geometry type, as QGIS expects
            layers[f"lighting_places_{suffix}"] = gpd.GeoDataFrame(part, crs="EPSG:4326")

    a.out.parent.mkdir(parents=True, exist_ok=True)
    if a.out.exists():
        a.out.unlink()  # regenerated output of this script only
    for name, gdf in layers.items():
        gdf.to_file(a.out, layer=name, driver="GPKG")
        print(f"{name}: {len(gdf)} features")
    print(f"-> {a.out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
