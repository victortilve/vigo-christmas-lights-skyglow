"""Convert the Christmas-lights event graphs of the TFM-IA repository into the
English, OWL-Time-compliant graphs used by this study.

Source (Spanish, one shared template interval per day type):
    data/external/tfm-ia/Evento_NadalVigo20232024.ttl
    data/external/tfm-ia/Evento_NadalVigo20242025.ttl

Target (English, one explicit interval per night with time:Instant ends):
    kg/events/vigo_christmas_lights_<season>.ttl

Each night of a campaign becomes

    vcl:night_2023-11-27 a event:Event, vcl:LightingNight ;
        dcterms:date "2023-11-27"^^xsd:date ;          # evening date
        vcl:scheduleType vcl:WeekdaySchedule ;
        vcl:scheduleSource vcl:source_<season> ;
        time:hasTime vcl:night_2023-11-27_interval .

    vcl:night_2023-11-27_interval a time:ProperInterval ;
        time:hasBeginning [ a time:Instant ; time:inXSDDateTimeStamp "2023-11-27T17:00:00Z" ] ;
        time:hasEnd       [ a time:Instant ; time:inXSDDateTimeStamp "2023-11-27T23:30:00Z" ] .

so that switch-on/off instants can be retrieved with a plain SPARQL query,
without the string arithmetic needed in the original model.

Usage:
    python tools/convert_tfm_lights_graph.py
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, FOAF, RDF, RDFS, XSD

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/external/tfm-ia"
OUT = ROOT / "kg/events"

EX_OLD = Namespace("http://example.org#")
VCL = Namespace("http://example.org/vcl#")
EVENT = Namespace("http://purl.org/NET/c4dm/event.owl#")
DUL = Namespace("http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#")
TIME = Namespace("http://www.w3.org/2006/time#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
WD = Namespace("http://www.wikidata.org/entity/")

# Spanish template label -> English schedule type
SCHEDULE_TYPES = {
    "semana": VCL.WeekdaySchedule,        # Sun-Wed evenings: early switch-off
    "finsemana": VCL.WeekendSchedule,     # Thu-Sat evenings: late switch-off
    "festivo": VCL.AllNightSchedule,      # holidays / eves: lights on all night
    "inicio_24_nov": VCL.InaugurationSchedule,
}

SEASONS = {
    "2023_2024": ("Evento_NadalVigo20232024.ttl", EX_OLD.NadalVigo20232024),
    "2024_2025": ("Evento_NadalVigo20242025.ttl", EX_OLD.NadalVigo20242025),
}


def _parse_time(lit: Literal) -> dt.time:
    s = str(lit)[:8]
    return dt.time.fromisoformat(s)


def convert(season: str, filename: str, old_campaign: URIRef) -> Graph:
    src = Graph().parse(SRC / filename, format="turtle")
    g = Graph()
    for p, ns in [("vcl", VCL), ("event", EVENT), ("dul", DUL), ("time", TIME),
                  ("geo", GEO), ("wd", WD), ("dcterms", DCTERMS), ("foaf", FOAF)]:
        g.bind(p, ns)

    campaign = VCL[f"campaign_{season}"]
    y0, y1 = season.split("_")
    g.add((campaign, RDF.type, EVENT.Event))
    g.add((campaign, RDF.type, VCL.ChristmasLightingCampaign))
    g.add((campaign, RDFS.label, Literal(f"Vigo Christmas lighting campaign {y0}-{y1}", lang="en")))
    g.add((campaign, RDFS.label, Literal(f"Navidad en Vigo {y0}-{y1}", lang="es")))
    g.add((campaign, DCTERMS.publisher, WD.Q18221282))  # Concello de Vigo
    g.add((campaign, DUL.hasLocation, WD.Q8745))         # Vigo
    g.add((campaign, VCL.isPartOf, VCL.VigoChristmasLights))
    for p in (TIME.hasBeginning, TIME.hasEnd):
        for o in src.objects(old_campaign, p):
            g.add((campaign, VCL.campaignStart if p == TIME.hasBeginning else VCL.campaignEnd,
                   Literal(str(o), datatype=XSD.date)))
    for o in src.objects(old_campaign, GEO.asWKT):
        g.add((campaign, GEO.asWKT, o))
    source = VCL[f"source_{season}"]
    g.add((campaign, VCL.scheduleSource, source))
    g.add((source, RDF.type, VCL.ScheduleSource))
    g.add((source, RDFS.comment, Literal(
        "Theoretical schedule announced by the City Council (press releases), "
        "encoded in the TFM-IA knowledge graph. Not verified against telemetry.", lang="en")))
    g.add((source, VCL.verified, Literal(False)))

    for day in src.objects(old_campaign, DUL.hasPart):
        date = dt.date.fromisoformat(str(src.value(day, DCTERMS.date)))
        old_int = src.value(day, TIME.hasTime)
        key = str(old_int).split("_", 1)[1]  # e.g. 'semana', 'inicio_24_nov'
        t_on = _parse_time(src.value(old_int, TIME.hasBeginning))
        t_off = _parse_time(src.value(old_int, TIME.hasEnd))
        start = dt.datetime.combine(date, t_on, tzinfo=dt.timezone.utc)
        end = dt.datetime.combine(date, t_off, tzinfo=dt.timezone.utc)
        if end <= start:  # crosses midnight
            end += dt.timedelta(days=1)

        night = VCL[f"night_{date.isoformat()}"]
        interval = VCL[f"night_{date.isoformat()}_interval"]
        g.add((campaign, DUL.hasPart, night))
        g.add((night, RDF.type, EVENT.Event))
        g.add((night, RDF.type, VCL.LightingNight))
        g.add((night, DCTERMS.date, Literal(date.isoformat(), datatype=XSD.date)))
        g.add((night, VCL.scheduleType, SCHEDULE_TYPES[key]))
        g.add((night, TIME.hasTime, interval))
        g.add((interval, RDF.type, TIME.ProperInterval))
        for prop, instant_dt in ((TIME.hasBeginning, start), (TIME.hasEnd, end)):
            inst = BNode()
            g.add((interval, prop, inst))
            g.add((inst, RDF.type, TIME.Instant))
            g.add((inst, TIME.inXSDDateTimeStamp,
                   Literal(instant_dt.strftime("%Y-%m-%dT%H:%M:%SZ"), datatype=XSD.dateTimeStamp)))
    return g


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for season, (fname, old) in SEASONS.items():
        g = convert(season, fname, old)
        path = OUT / f"vigo_christmas_lights_{season}.ttl"
        g.serialize(path, format="turtle")
        print(f"{path.relative_to(ROOT)}: {len(g)} triples")


if __name__ == "__main__":
    main()
