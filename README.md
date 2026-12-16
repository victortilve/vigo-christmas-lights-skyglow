# Do Vigo's Christmas lights brighten the night sky?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25291632.svg)](https://doi.org/10.5281/zenodo.25291632)

A knowledge-graph-driven analysis of MeteoGalicia Sky Quality Meter (SQM)
data around the switch-off of Vigo's Christmas lighting (seasons 2023–24,
2024–25 and 2025–26).

**Questions**
1. Do the Christmas lights measurably brighten the zenith sky at **Porto de Vigo** (≈ 0.5 km from Porta do Sol)?
2. Is there a residual effect at the **Illas Cíes** (Atlantic Islands National Park, 15 km away)?

**Design**: event study of the scheduled switch-off with difference-in-differences against
lights-free control nights, site differencing against Forcarei / Illa de Ons, astronomical night
(Sun ≤ −18°) and no Moon. See [`docs/methods.md`](docs/methods.md).

Everything starts from the graph: measurements, sensors and lighting schedules are RDF
(SOSA/SSN, OWL-Time, Event ontology, GeoSPARQL) and the analysis tables are SPARQL results.
The modelling builds on the knowledge-representation work in
[TFM-IA](https://github.com/victortilve/TFM-IA) (thesis: Tilve 2025, doi:[10.5281/zenodo.18679318](https://doi.org/10.5281/zenodo.18679318)).

## Repository layout

```
config/            stations.yaml (sites, files), analysis.yaml (pre-specified parameters)
data/raw/          MeteoGalicia CSV exports (see data/raw/README.md)
data/external/     original TFM-IA graphs (provenance)
kg/schema/         vocabulary (vcl:) and sensor descriptions
kg/events/         Christmas-lighting campaigns, one OWL-Time interval per night
kg/queries/        SPARQL used to build every analysis table
pipeline/          csv_to_rdf.py -> query_graph.py
analysis/          models.py (estimators, tests), event_study.py (runs everything)
docs/              methods.md (maths), knowledge_graph.md, bibliography.md
paper/             manuscript.md, references.bib (Zotero-importable)
results/           generated tables, figures and summary (not versioned)
tools/             one-off converters (TFM-IA lighting graphs -> kg/events)
```

## Reproduce

```bash
pip install -r requirements.txt
python tools/convert_tfm_lights_graph.py    # only if the TFM-IA event graphs change
python pipeline/csv_to_rdf.py               # CSV -> data/graph/observations_*.nt.gz
python pipeline/query_graph.py --rebuild    # load Oxigraph store, run SPARQL -> data/tables/
python analysis/event_study.py              # -> results/
python analysis/map_sensors.py              # map (TFM Fig. 4.2 style) + distances to Porta do Sol
python tools/export_gpkg.py                 # graph geometries -> results/gis/vigo_skyglow.gpkg (QGIS)
```

## Places with Christmas lighting

`kg/places/vigo_christmas_lighting_places.ttl` holds the main elements of the installation as
`vcl:LightingElement` places with GeoSPARQL geometries and `wgs84:alt`: the tree in Porta do Sol,
the gift box (Gran Vía × Urzáiz), the decorations of Rúa Policarpo Sanz (line), the Ferris wheel
(Colón × Praza de Compostela), the bauble at A Farola (Rúa do Príncipe) and the public square of
Vialia (polygon). `tools/build_lighting_places.py` builds it from OpenStreetMap (read through the
Overture Maps release on AWS; OSM ids are kept in `rdfs:seeAlso`) and the AWS Terrain Tiles
(Copernicus EU-DEM) for ground altitudes. `analysis/map_lighting_places.py` draws
`results/figures/map_lighting_places.png` with the SQM of Porto de Vigo.

## Export to QGIS

`tools/export_gpkg.py` runs SPARQL over the graph (`kg/*/*.ttl`) and writes the geometries to
`results/gis/vigo_skyglow.gpkg` (EPSG:4326), ready to drag into QGIS or publish with GeoServer:

| layer | content |
|---|---|
| `sqm_sensors` | SQM points, study role, distance to Porta do Sol (km) |
| `reference_centre` | Porta do Sol |
| `vigo_boundary` | municipal polygon of Vigo (IGN/CNIG) |
| `lighting_places_points`, `_lines`, `_polygons` | places with Christmas lighting, with ground altitude (m) |

```bash
pip install rdflib shapely geopandas pyproj   # already in requirements.txt
python tools/export_gpkg.py                   # or --out other/path.gpkg
```
No MeteoGalicia CSV is needed: only the `.ttl` graphs in `kg/`.

## Status

- [x] Graph pipeline and event-study models (tested on Cíes and Forcarei, 2023–25)
- [x] Bibliography (`paper/references.bib`)
- [ ] Porto de Vigo, Illa de Ons, 2025–26 data and meteorology
- [ ] 2025–26 lighting schedule graph
- [ ] Full results and manuscript

## Data

Night-sky brightness and meteorological data: © MeteoGalicia (Xunta de Galicia).
Lighting schedules: Concello de Vigo announcements (theoretical, not verified with telemetry).
Map geometries (stored in `kg/places/`, read from the graph):
- Municipal boundary of Vigo: Instituto Geográfico Nacional / CNIG, *Líneas límite municipales*, CC BY 4.0 (`tools/build_vigo_boundary.py`).
- Porta do Sol: OpenStreetMap relation 20016804 (© OpenStreetMap contributors, ODbL) and Wikidata Q126946339 (CC0).

## How to cite and licences

Cite this repository with the metadata in [`CITATION.cff`](CITATION.cff) (Zenodo, all versions:
[10.5281/zenodo.25291632](https://doi.org/10.5281/zenodo.25291632); version 1.0.0, cited in the article:
[10.5281/zenodo.25291633](https://doi.org/10.5281/zenodo.25291633)). Code: MIT ([`LICENSE`](LICENSE)). Text, figures and the RDF graph:
CC BY 4.0. Raw sky-brightness and weather data: MeteoGalicia (not redistributed here).
Map geometries: IGN/CNIG (CC BY 4.0) and © OpenStreetMap contributors (ODbL).
Steps to publish on Zenodo: [`docs/zenodo.md`](docs/zenodo.md).
