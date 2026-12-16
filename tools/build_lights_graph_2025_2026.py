"""Build the 2025-26 Christmas-lighting graph from the announced schedule.

Sources (press, not verified against telemetry):
  * La Voz de Galicia, 2025-11-14,
    https://www.lavozdegalicia.es/noticia/vigo/vigo/2025/11/14/guia-encendido-luces-navidad-vigo-2025/00031763123117384144227.htm
  * Vigopeques, https://www.vigopeques.com/navidad-de-vigo-2025-guia-para-no-perderte-nada/

Announced rules (local time, CET = UTC+1 during the whole campaign):
  * campaign: evening of Sat 15 Nov 2025 to evening of Sun 11 Jan 2026;
  * switch-on 18:00 every day;
  * Sun-Wed evenings: switch-off 01:00            -> vcl:WeekdaySchedule
  * Thu-Sat evenings, holiday eves and holidays: 04:00 -> vcl:WeekendSchedule
  * evenings of 23, 24, 25, 30, 31 Dec and 1, 5, 6 Jan: all night -> vcl:AllNightSchedule
    (La Voz writes "1, 5 y 6 de diciembre", an evident slip for January).
Holidays in the period: 6 Dec (Sat), 8 Dec (Mon), 25 Dec, 1 Jan, 6 Jan;
holiday eves: 5 Dec (Fri), 7 Dec (Sun), 24 Dec, 31 Dec, 5 Jan.
All-night nights are assumed to end at 08:00 local (07:00 UTC), as in the
2023-24 and 2024-25 graphs.

Usage:
    python tools/build_lights_graph_2025_2026.py
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace
from rdflib.namespace import DCTERMS, RDF, RDFS, XSD

ROOT = Path(__file__).resolve().parents[1]
VCL = Namespace("http://example.org/vcl#")
EVENT = Namespace("http://purl.org/NET/c4dm/event.owl#")
DUL = Namespace("http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#")
TIME = Namespace("http://www.w3.org/2006/time#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
WD = Namespace("http://www.wikidata.org/entity/")

SEASON = "2025_2026"
START, END = dt.date(2025, 11, 15), dt.date(2026, 1, 11)
UTC_OFFSET = dt.timedelta(hours=1)  # CET
ALL_NIGHT = {dt.date(2025, 12, d) for d in (23, 24, 25, 30, 31)} | {dt.date(2026, 1, d) for d in (1, 5, 6)}
HOLIDAYS_AND_EVES = {dt.date(2025, 12, d) for d in (5, 6, 7, 8)}  # remaining ones are all-night nights


def schedule(day: dt.date):
    """Return (schedule type, local switch-off as datetime)."""
    if day in ALL_NIGHT:
        return VCL.AllNightSchedule, dt.datetime.combine(day + dt.timedelta(days=1), dt.time(8, 0))
    if day.weekday() in (3, 4, 5) or day in HOLIDAYS_AND_EVES:  # Thu, Fri, Sat
        return VCL.WeekendSchedule, dt.datetime.combine(day + dt.timedelta(days=1), dt.time(4, 0))
    return VCL.WeekdaySchedule, dt.datetime.combine(day + dt.timedelta(days=1), dt.time(1, 0))


def utc_stamp(local: dt.datetime) -> Literal:
    return Literal((local - UTC_OFFSET).strftime("%Y-%m-%dT%H:%M:%SZ"), datatype=XSD.dateTimeStamp)


def main() -> None:
    g = Graph()
    for p, ns in [("vcl", VCL), ("event", EVENT), ("dul", DUL), ("time", TIME), ("geo", GEO),
                  ("wd", WD), ("dcterms", DCTERMS)]:
        g.bind(p, ns)
    campaign = VCL[f"campaign_{SEASON}"]
    g.add((campaign, RDF.type, EVENT.Event))
    g.add((campaign, RDF.type, VCL.ChristmasLightingCampaign))
    g.add((campaign, RDFS.label, Literal("Vigo Christmas lighting campaign 2025-2026", lang="en")))
    g.add((campaign, RDFS.label, Literal("Navidad en Vigo 2025-2026", lang="es")))
    g.add((campaign, DCTERMS.publisher, WD.Q18221282))
    g.add((campaign, DUL.hasLocation, WD.Q8745))
    g.add((campaign, VCL.isPartOf, VCL.VigoChristmasLights))
    g.add((campaign, VCL.campaignStart, Literal(START.isoformat(), datatype=XSD.date)))
    g.add((campaign, VCL.campaignEnd, Literal(END.isoformat(), datatype=XSD.date)))
    g.add((campaign, GEO.asWKT, Literal("POINT(-8.727501 42.240278)", datatype=GEO.wktLiteral)))
    src = VCL[f"source_{SEASON}"]
    g.add((campaign, VCL.scheduleSource, src))
    g.add((src, RDF.type, VCL.ScheduleSource))
    g.add((src, VCL.verified, Literal(False)))
    g.add((src, RDFS.comment, Literal(
        "Schedule announced in the press (La Voz de Galicia 2025-11-14; Vigopeques). "
        "Not verified against municipal telemetry.", lang="en")))

    day = START
    while day <= END:
        stype, off_local = schedule(day)
        on_local = dt.datetime.combine(day, dt.time(18, 0))
        night = VCL[f"night_{day.isoformat()}"]
        interval = VCL[f"night_{day.isoformat()}_interval"]
        g.add((campaign, DUL.hasPart, night))
        g.add((night, RDF.type, EVENT.Event))
        g.add((night, RDF.type, VCL.LightingNight))
        g.add((night, DCTERMS.date, Literal(day.isoformat(), datatype=XSD.date)))
        g.add((night, VCL.scheduleType, stype))
        g.add((night, TIME.hasTime, interval))
        g.add((interval, RDF.type, TIME.ProperInterval))
        for prop, t in ((TIME.hasBeginning, on_local), (TIME.hasEnd, off_local)):
            inst = BNode()
            g.add((interval, prop, inst))
            g.add((inst, RDF.type, TIME.Instant))
            g.add((inst, TIME.inXSDDateTimeStamp, utc_stamp(t)))
        day += dt.timedelta(days=1)

    out = ROOT / f"kg/events/vigo_christmas_lights_{SEASON}.ttl"
    g.serialize(out, format="turtle")
    print(f"{out.relative_to(ROOT)}: {len(g)} triples")


if __name__ == "__main__":
    main()
