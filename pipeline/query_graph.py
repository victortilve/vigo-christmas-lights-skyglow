"""Step 2 - Load the knowledge graph and extract the analysis tables via SPARQL.

Loads into an Oxigraph store (data/graph/store):
    kg/schema/*.ttl, kg/events/*.ttl          (sensors, vocabulary, lighting events)
    data/graph/observations_*.nt.gz           (output of csv_to_rdf.py)

then runs the SELECT queries in kg/queries/ and writes their results to
data/tables/*.csv. The analysis (analysis/event_study.py) reads only these
tables, so every number in the paper is traceable to a SPARQL query.

Usage:
    python pipeline/query_graph.py [--rebuild] [--tag-lights]
"""
from __future__ import annotations

import argparse
import gzip
import shutil
from pathlib import Path

import pandas as pd
import pyoxigraph as ox

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "data/graph/store"
TABLES = ROOT / "data/tables"
QUERIES = ROOT / "kg/queries"

SELECTS = {
    "lighting_schedule": "01_lighting_schedule.rq",
    "campaigns": "02_campaigns.rq",
    "sky_brightness": "03_sky_brightness_dark_night.rq",
    "meteorology": "04_meteorology_night.rq",
}


def build_store(rebuild: bool) -> ox.Store:
    if rebuild and STORE.exists():
        shutil.rmtree(STORE)
    fresh = not STORE.exists()
    store = ox.Store(str(STORE))
    if not fresh:
        return store
    for ttl in sorted((ROOT / "kg").glob("*/*.ttl")):
        store.bulk_load(path=str(ttl), format=ox.RdfFormat.TURTLE)
        print(f"loaded {ttl.relative_to(ROOT)}")
    for nt in sorted((ROOT / "data/graph").glob("observations_*.nt.gz")):
        with gzip.open(nt, "rb") as fh:
            store.bulk_load(input=fh, format=ox.RdfFormat.N_TRIPLES)
        print(f"loaded {nt.relative_to(ROOT)}")
    store.optimize()
    print(f"store: {len(store)} quads")
    return store


def _term(v):
    if v is None:
        return None
    if isinstance(v, ox.Literal):
        return v.value
    return v.value  # NamedNode / BlankNode


def run_select(store: ox.Store, query_file: str) -> pd.DataFrame:
    q = (QUERIES / query_file).read_text()
    res = store.query(q)
    cols = [v.value for v in res.variables]
    rows = [[_term(sol[c]) for c in cols] for sol in res]
    return pd.DataFrame(rows, columns=cols)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="drop and reload the store")
    ap.add_argument("--tag-lights", action="store_true",
                    help="also run kg/queries/10_tag_lights_on.ru (slow; exploratory only)")
    args = ap.parse_args()

    store = build_store(args.rebuild)
    if args.tag_lights:
        store.update((QUERIES / "10_tag_lights_on.ru").read_text())
        print("tagged observations with vcl:christmasLightsOn")

    TABLES.mkdir(parents=True, exist_ok=True)
    for name, qf in SELECTS.items():
        df = run_select(store, qf)
        out = TABLES / f"{name}.csv"
        df.to_csv(out, index=False)
        print(f"{qf} -> {out.relative_to(ROOT)} ({len(df)} rows)")


if __name__ == "__main__":
    main()
