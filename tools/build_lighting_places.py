"""Places of the main Christmas-lighting elements of Vigo (kg/places/vigo_christmas_lighting_places.ttl).

Geometries come from OpenStreetMap, read through the Overture Maps release on AWS
(open data, each feature keeps its OSM way id in ``sources.record_id``):

  * Christmas tree        Porta do Sol, the existing point vcl:PortaDoSol_geom (OSM relation 20016804)
  * Gift box              node shared by Avenida da Gran Vía and Rúa de Urzáiz
  * Decorative elements   Rúa Policarpo Sanz, merged OSM ways (LineString)
  * Ferris wheel          node shared by Rúa Colón and Praza de Compostela
  * Christmas bauble      A Farola de Urzáiz: end of Rúa do Príncipe nearest Rúa de Urzáiz
  * Vialia public square  roof of the Vigo-Urzáiz station / Vialia building (OSM way 403736464, Polygon)

Altitudes (wgs84:alt, metres) come from the AWS Terrain Tiles (Terrarium encoding, zoom 15),
whose source in Spain is the Copernicus EU-DEM (25 m). They are ground altitudes; for a line or
polygon the value is the median over its vertices. The rooftop square of Vialia stands above
the ground altitude given here.

Usage:
    python tools/build_lighting_places.py [--release 2026-11-18.0]
"""
from __future__ import annotations

import argparse
import io
import math
import re
import statistics
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as pafs
import shapely
from PIL import Image
from shapely.geometry import Point
from shapely.ops import linemerge, nearest_points, unary_union

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kg/places/vigo_christmas_lighting_places.ttl"
BBOX = (-8.735, -8.700, 42.225, 42.245)          # lon min, lon max, lat min, lat max
TILE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
Z = 15
PORTA_DO_SOL = Point(-8.7252633, 42.2379176)       # kg/places/vigo_places.ttl
VIALIA_WAY = "w403736464"


def overture(release: str, theme: str, typ: str, cols: list[str]):
    s3 = pafs.S3FileSystem(anonymous=True, region="us-west-2")
    d = ds.dataset(f"overturemaps-us-west-2/release/{release}/theme={theme}/type={typ}/",
                   filesystem=s3, format="parquet")
    x0, x1, y0, y1 = BBOX
    f = ((pc.field("bbox", "xmin") > x0) & (pc.field("bbox", "xmax") < x1)
         & (pc.field("bbox", "ymin") > y0) & (pc.field("bbox", "ymax") < y1))
    return d.to_table(columns=cols, filter=f).to_pylist()


def osm_ids(rows) -> list[str]:
    ids = set()
    for r in rows:
        for s in r["sources"] or []:
            if s.get("dataset") == "OpenStreetMap" and s.get("record_id"):
                ids.add(s["record_id"].split("@")[0])
    return sorted(ids)


@lru_cache(maxsize=None)
def tile(x: int, y: int) -> np.ndarray:
    with urllib.request.urlopen(TILE.format(z=Z, x=x, y=y), timeout=60) as r:
        a = np.asarray(Image.open(io.BytesIO(r.read())).convert("RGB"), dtype=np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def altitude(lon: float, lat: float) -> float:
    n = 2 ** Z
    fx = (lon + 180) / 360 * n
    fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x, y = int(fx), int(fy)
    px, py = (fx - x) * 256, (fy - y) * 256
    a = tile(x, y)
    i, j = min(int(px), 254), min(int(py), 254)      # bilinear inside the tile
    dx, dy = px - i, py - j
    return float(a[j, i] * (1 - dx) * (1 - dy) + a[j, i + 1] * dx * (1 - dy)
                 + a[j + 1, i] * (1 - dx) * dy + a[j + 1, i + 1] * dx * dy)


def alt_of(g) -> float:
    coords = list(g.exterior.coords) if g.geom_type == "Polygon" else list(g.coords)
    return round(statistics.median(altitude(x, y) for x, y in coords))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", default="2026-11-18.0")
    a = ap.parse_args()

    segs = overture(a.release, "transportation", "segment", ["names", "geometry", "sources"])
    blds = overture(a.release, "buildings", "building", ["names", "geometry", "sources"])

    def street(pat: str):
        rows = [r for r in segs if re.search(pat, (r["names"] or {}).get("primary") or "")]
        return unary_union([shapely.from_wkb(r["geometry"]) for r in rows]), rows

    def ids_at(rows, pt) -> list[str]:
        return osm_ids([r for r in rows if shapely.from_wkb(r["geometry"]).distance(pt) < 1e-7])

    granvia, ids_gv = street(r"Avenida da Gran Vía")
    urzaiz, ids_urz = street(r"^Rúa de Urz[aá]iz$")
    colon, ids_col = street(r"^Rúa Colón$")
    compostela, ids_comp = street(r"^Praza de Compostela$")
    principe, ids_pri = street(r"^Rúa do Príncipe$")
    policarpo, ids_pol = street(r"^Rúa Policarpo Sanz$")

    giftbox = granvia.intersection(urzaiz)
    wheel = colon.intersection(compostela)
    assert giftbox.geom_type == "Point" and wheel.geom_type == "Point", (giftbox, wheel)
    bauble = nearest_points(principe, urzaiz)[0]
    ids_gb = ids_at(ids_gv, giftbox) + ids_at(ids_urz, giftbox)
    ids_fw = ids_at(ids_col, wheel) + ids_at(ids_comp, wheel)
    ids_pri, ids_pol = ids_at(ids_pri, bauble), osm_ids(ids_pol)
    line = linemerge(policarpo)
    assert line.geom_type == "LineString", line.geom_type
    vialia_rows = [r for r in blds if any((s.get("record_id") or "").startswith(VIALIA_WAY + "@")
                                          for s in r["sources"] or [])]
    assert len(vialia_rows) == 1
    vialia = shapely.from_wkb(vialia_rows[0]["geometry"])

    elements = [
        ("ChristmasTree_PortaDoSol", "Christmas tree", "Árbore de Nadal", "ChristmasTree",
         PORTA_DO_SOL, "Porta do Sol (OSM relation 20016804), as vcl:PortaDoSol",
         ["relation/20016804"]),
        ("GiftBox_GranViaUrzaiz", "Gift box", "Caixa de agasallo", "GiftBox", giftbox,
         "Junction of Avenida da Gran Vía and Rúa de Urzáiz (shared OSM node)",
         ids_gb),
        ("Decorations_PolicarpoSanz", "Decorative elements along Rúa Policarpo Sanz",
         "Elementos decorativos da Rúa Policarpo Sanz", "StreetDecoration", line,
         "Rúa Policarpo Sanz (merged OSM ways)", ids_pol),
        ("FerrisWheel_ColonCompostela", "Ferris wheel", "Noria", "FerrisWheel", wheel,
         "Junction of Rúa Colón and Praza de Compostela (shared OSM node)",
         ids_fw),
        ("Bauble_FarolaPrincipe", "Christmas bauble", "Bóla de Nadal", "Bauble", bauble,
         "A Farola de Urzáiz, end of Rúa do Príncipe nearest Rúa de Urzáiz", ids_pri),
        ("Square_Vialia", "Public square of the Vialia shopping centre",
         "Praza pública do Centro Comercial Vialia", "PublicSquare", vialia,
         "Roof of the Vigo-Urzáiz station and Vialia building (OSM way 403736464)",
         [VIALIA_WAY]),
    ]

    def osm_url(i: str) -> str:
        if "/" in i:
            return f"https://www.openstreetmap.org/{i}"
        kind = {"w": "way", "n": "node", "r": "relation"}[i[0]]
        return f"https://www.openstreetmap.org/{kind}/{i[1:]}"

    lines = [
        "@prefix vcl:   <http://example.org/vcl#> .",
        "@prefix geo:   <http://www.opengis.net/ont/geosparql#> .",
        "@prefix sf:    <http://www.opengis.net/ont/sf#> .",
        "@prefix wgs84: <http://www.w3.org/2003/01/geo/wgs84_pos#> .",
        "@prefix dul:   <http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#> .",
        "@prefix rdfs:  <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix xsd:   <http://www.w3.org/2001/XMLSchema#> .",
        "@prefix dcterms: <http://purl.org/dc/terms/> .",
        "",
        "# Places with Christmas lighting in Vigo (main elements of the installation).",
        "# Built by tools/build_lighting_places.py. Geometries: (c) OpenStreetMap contributors",
        f"# (ODbL), read from the Overture Maps release {a.release}. Altitudes: AWS Terrain Tiles",
        "# (Copernicus EU-DEM in Spain), ground level in metres; median of vertices for lines",
        "# and polygons. The positions describe where each element was installed, not its size.",
        "",
        "vcl:LightingElement a rdfs:Class ;",
        '    rdfs:label "Christmas lighting element"@en .',
        "",
        "vcl:ChristmasLightingPlaces a dul:Collection ;",
        '    rdfs:label "Places with Christmas lighting in Vigo"@en ;',
        '    rdfs:label "Lugares con iluminación navideña en Vigo"@es .',
        "",
    ]
    for key, en, gl, kind, geom, note, ids in elements:
        gtype = {"Point": "sf:Point", "LineString": "sf:LineString", "Polygon": "sf:Polygon"}[geom.geom_type]
        wkt_txt = shapely.to_wkt(geom, rounding_precision=7, trim=True)
        alt = alt_of(geom)
        see = " ,\n        ".join(f"<{osm_url(i)}>" for i in ids)
        lines += [
            f"vcl:{key} a vcl:LightingElement, dul:Place, geo:Feature ;",
            f'    rdfs:label "{en}"@en ;',
            f'    rdfs:label "{gl}"@gl ;',
            f"    vcl:elementType vcl:{kind} ;",
            "    dul:isMemberOf vcl:ChristmasLightingPlaces ;",
            "    dul:isLocationOf vcl:VigoChristmasLights ;",
            f'    rdfs:comment "{note}"@en ;',
            f"    rdfs:seeAlso {see} ;",
            f"    geo:hasGeometry vcl:{key}_geom .",
            "",
            f"vcl:{key}_geom a {gtype} ;",
            f'    geo:asWKT "{wkt_txt}"^^geo:wktLiteral ;',
            f'    wgs84:alt "{alt}"^^xsd:decimal ;',
            '    dcterms:source "OpenStreetMap via Overture Maps; altitude from AWS Terrain Tiles (EU-DEM)" .',
            "",
        ]
        print(f"{key:30s} {geom.geom_type:10s} alt {alt:4d} m  {wkt_txt[:60]}")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("->", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
