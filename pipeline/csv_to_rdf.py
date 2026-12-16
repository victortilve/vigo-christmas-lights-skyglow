"""Step 1 - Serialise MeteoGalicia CSV files as SOSA observations (N-Triples).

Adapted from TFM-IA/serializacionMedidasCSV2XML/CSV2RDFXML-6.py with three
changes that matter for the study:

* astronomical night is computed with the Sun at or below -18 deg (the TFM flag
  `esNocheAstronomica` used astral's default dusk/dawn, i.e. -6 deg);
* the Sun and Moon topocentric altitudes and the lunar illuminated fraction are
  stored on every observation, so the selection is a SPARQL filter instead of
  a hard-coded flag;
* meteorological variables in the same CSV format are serialised too, each as
  its own sosa:ObservableProperty.

Output: data/graph/observations_<station>.nt.gz (one file per station).

Usage:
    python pipeline/csv_to_rdf.py [--stations porto_vigo illas_cies ...]
"""
from __future__ import annotations

import argparse
import glob
import gzip
import math
import re
import unicodedata
from pathlib import Path

import ephem
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data/graph"

VCL = "http://example.org/vcl#"
SOSA = "http://www.w3.org/ns/sosa/"
RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
XSD = "http://www.w3.org/2001/XMLSchema#"

# MeteoGalicia variable names (Galician/Spanish) -> observable property.
# Anything not listed gets a slug-based property and a warning.
VARIABLE_MAP = {
    "brillo do ceo nocturno": "NightSkyBrightness",
    "brillo del cielo nocturno": "NightSkyBrightness",
    "temperatura media a 1.5m": "AirTemperature",
    "temperatura do aire a 1.5m": "AirTemperature",
    "humidade relativa media a 1.5m": "RelativeHumidity",
    "humidade relativa a 1.5m": "RelativeHumidity",
    "temperatura de orvallo media a 1.5m": "DewPoint",
    "punto de orvallo": "DewPoint",
    "precipitacion": "Precipitation",
    "chuvia": "Precipitation",
    "temperatura a 1.5m": "AirTemperature",
    "humidade relativa media a 1.5m": "RelativeHumidity",
    "temperatura de orballo a 1.5m": "DewPoint",
    "presion": "AtmosphericPressure",
    "presion reducida": "AtmosphericPressure",
    "velocidade do vento a 10m": "WindSpeed",
    "irradiacion global": "SolarIrradiance",
}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s.strip().lower())


def property_for(variable: str) -> str:
    key = _norm(variable)
    if key in VARIABLE_MAP:
        return VARIABLE_MAP[key]
    slug = "".join(w.capitalize() for w in re.findall(r"[a-z0-9]+", key))
    print(f"  ! unmapped variable '{variable}' -> vcl:{slug}")
    return slug


def read_meteogalicia_csv(path: str) -> pd.DataFrame:
    """Read a MeteoGalicia 10-min export (',' or ';' separated, optional gzip,
    optional 'Período de consulta' preamble line before the header)."""
    import io
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8-sig") as fh:
        lines = fh.read().splitlines()
    start = next(i for i, ln in enumerate(lines)
                 if _norm(ln).lstrip('"').startswith(("fecha", "data utc", "data")) and "variable" in _norm(ln))
    header = lines[start]
    sep = ";" if header.count(";") > header.count(",") else ","
    df = pd.read_csv(io.StringIO("\n".join(lines[start:])), sep=sep, dtype=str)
    df.columns = [_norm(c.strip('"')) for c in df.columns]
    out = pd.DataFrame({
        "time": pd.to_datetime(df[df.columns[0]], format="%d/%m/%Y %H:%M", utc=True),  # Fecha / Data UTC
        "variable": df["variable"],
        "value": pd.to_numeric(df["valor"].str.replace(",", ".", regex=False), errors="coerce"),
        "quality": df.get("codigo validacion", pd.Series([None] * len(df), index=df.index)),
    })
    return out


def ephemerides(times: pd.DatetimeIndex, lat: float, lon: float, alt_m: float) -> pd.DataFrame:
    """Topocentric apparent altitudes (deg) of Sun and Moon, and lunar phase (0-1)."""
    obs = ephem.Observer()
    obs.lat, obs.lon, obs.elevation = str(lat), str(lon), float(alt_m or 0)
    obs.pressure = 0  # geometric altitude; refraction is irrelevant at -18 deg / 0 deg thresholds
    sun, moon = ephem.Sun(), ephem.Moon()
    sun_alt = np.empty(len(times))
    moon_alt = np.empty(len(times))
    moon_ill = np.empty(len(times))
    for i, t in enumerate(times):
        obs.date = ephem.Date(t.to_pydatetime().replace(tzinfo=None))
        sun.compute(obs)
        moon.compute(obs)
        sun_alt[i] = math.degrees(sun.alt)
        moon_alt[i] = math.degrees(moon.alt)
        moon_ill[i] = moon.phase / 100.0
    return pd.DataFrame({"sun_alt": sun_alt, "moon_alt": moon_alt, "moon_ill": moon_ill}, index=times)


def lit(value, dtype: str) -> str:
    return f'"{value}"^^<{XSD}{dtype}>'


def serialise_station(key: str, cfg: dict) -> Path | None:
    files = sorted({f for pat in cfg["files"] for f in glob.glob(str(ROOT / pat))})
    if not files:
        print(f"[{key}] no CSV files found - skipped")
        return None
    if cfg.get("lat") is None:
        print(f"[{key}] coordinates missing in config/stations.yaml - skipped")
        return None
    print(f"[{key}] {len(files)} file(s)")
    df = pd.concat([read_meteogalicia_csv(f) for f in files], ignore_index=True)
    df = df.drop_duplicates(subset=["time", "variable"]).sort_values("time")
    eph = ephemerides(pd.DatetimeIndex(df["time"].unique()), cfg["lat"], cfg["lon"], cfg.get("alt_m"))
    df = df.join(eph, on="time")

    sensor = f"<{cfg['sensor_iri']}>"
    sensor_key = key
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"observations_{key}.nt.gz"
    n = 0
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        for var, sub in df.groupby("variable"):
            prop = property_for(var)
            prop_iri = f"<{VCL}{prop}>"
            for row in sub.itertuples(index=False):
                if pd.isna(row.value):
                    continue
                ts = row.time.strftime("%Y%m%dT%H%MZ")
                o = f"<{VCL}obs_{sensor_key}_{prop}_{ts}>"
                stamp = row.time.strftime("%Y-%m-%dT%H:%M:%SZ")
                triples = [
                    (o, f"<{RDF_TYPE}>", f"<{SOSA}Observation>"),
                    (o, f"<{SOSA}madeBySensor>", sensor),
                    (o, f"<{SOSA}observedProperty>", prop_iri),
                    (o, f"<{SOSA}resultTime>", lit(stamp, "dateTime")),
                    (o, f"<{SOSA}hasSimpleResult>", lit(repr(float(row.value)), "decimal")),
                    (o, f"<{VCL}sunAltitude>", lit(f"{row.sun_alt:.3f}", "decimal")),
                    (o, f"<{VCL}moonAltitude>", lit(f"{row.moon_alt:.3f}", "decimal")),
                    (o, f"<{VCL}moonIllumination>", lit(f"{row.moon_ill:.3f}", "decimal")),
                    (o, f"<{VCL}isAstronomicalNight>", lit(str(row.sun_alt <= -18.0).lower(), "boolean")),
                    (o, f"<{VCL}isMoonAboveHorizon>", lit(str(row.moon_alt > 0.0).lower(), "boolean")),
                ]
                if isinstance(row.quality, str) and row.quality:
                    triples.append((o, f"<{VCL}qualityCode>", lit(row.quality, "string")))
                for s, p, ob in triples:
                    fh.write(f"{s} {p} {ob} .\n")
                n += 1
    print(f"[{key}] {n} observations -> {out.relative_to(ROOT)}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stations", nargs="*", help="subset of station keys (default: all)")
    args = ap.parse_args()
    stations = yaml.safe_load((ROOT / "config/stations.yaml").read_text())["stations"]
    for key, cfg in stations.items():
        if args.stations and key not in args.stations:
            continue
        serialise_station(key, cfg)


if __name__ == "__main__":
    main()
