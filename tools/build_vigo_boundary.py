"""Municipal boundary of Vigo as a GeoSPARQL geometry (kg/places/vigo_boundary.ttl).

Same method as the TFM-IA (section on GeoSPARQL, figure "poligono_vigo"; scripts
varios/coordenadasCNIG.py and coordenadasCNIG_v2.py): the INSPIRE municipal boundary
lines of the CNIG/IGN ("Lineas limite municipales", ETRS89) whose NAME_BOUND contains
"Vigo" are merged and polygonized with shapely, and the result is stored as a WKT
literal with an explicit CRS84 IRI.

Input: the WKT text export produced by coordenadasCNIG.py ("<NAME_BOUND>:\\n<WKT>" blocks),
e.g. TFM-traballo/00.CousasDefinitivas/CodigosPython/geo/salidas/Vigo_wkt.txt

Usage:
    python tools/build_vigo_boundary.py <Vigo_wkt.txt> [--tolerance 0.0001]
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from shapely import wkt
from shapely.geometry import MultiPolygon
from shapely.ops import polygonize, unary_union

ROOT = Path(__file__).resolve().parents[1]
CRS84 = "<http://www.opengis.net/def/crs/OGC/1.3/CRS84>"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("wkt_export", type=Path)
    ap.add_argument("--tolerance", type=float, default=0.0001,
                    help="Douglas-Peucker tolerance in degrees (0.0001 deg ~ 10 m)")
    a = ap.parse_args()

    txt = a.wkt_export.read_text(encoding="utf-8")
    blocks = re.findall(r"^(.+?):\n((?:MULTI)?LINESTRING .+)$", txt, re.M)
    lines = [wkt.loads(w) for name, w in blocks if "vigo" in name.lower()]
    polys = sorted(polygonize(unary_union(lines)), key=lambda p: -p.area)
    if not polys:
        raise SystemExit("no closed polygons could be built from the boundary lines")
    mp = MultiPolygon(polys).simplify(a.tolerance, preserve_topology=True)
    if mp.geom_type == "Polygon":
        mp = MultiPolygon([mp])
    wkt_text = wkt.dumps(mp, rounding_precision=6)

    out = ROOT / "kg/places/vigo_boundary.ttl"
    out.write_text(f"""@prefix vcl:  <http://example.org/vcl#> .
@prefix geo:  <http://www.opengis.net/ont/geosparql#> .
@prefix sf:   <http://www.opengis.net/ont/sf#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .

# Municipal boundary of Vigo (mainland + Illas Cies and islets), built with
# tools/build_vigo_boundary.py from the CNIG/IGN INSPIRE municipal boundary lines
# (ETRS89, treated as CRS84 at this scale), polygonized with shapely as in the TFM-IA.
# {len(lines)} boundary lines -> {len(polys)} polygons; simplified with tolerance {a.tolerance} deg.
# Source: Instituto Geografico Nacional / CNIG, "Lineas limite municipales", CC BY 4.0.

vcl:Vigo geo:hasGeometry vcl:Vigo_boundary .

vcl:Vigo_boundary a sf:MultiPolygon ;
    rdfs:label "Termino municipal de Vigo"@gl ;
    dcterms:source <https://centrodedescargas.cnig.es/> ;
    dcterms:license <https://creativecommons.org/licenses/by/4.0/> ;
    geo:asWKT "{CRS84} {wkt_text}"^^geo:wktLiteral .
""", encoding="utf-8")
    print(f"{len(lines)} lines -> {len(polys)} polygons; largest {polys[0].area:.5f} deg2; "
          f"{len(wkt_text) / 1024:.0f} KiB WKT -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
