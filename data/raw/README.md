# Raw data (not redistributed)

The sky-brightness and meteorological data are public and must be downloaded
from **MeteoGalicia** (Xunta de Galicia): https://www.meteogalicia.gal →
Observación → Rede meteorolóxica → station → 10-minute data ("diezminutal").
Night-sky-brightness information: https://www.meteogalicia.gal/web/ica/brillo-do-ceo

They are **not** included in this repository. Place the exports in
`data/raw/meteogalicia/`, gzipped or not, named

    meteogalicia_<station>_<start>_<end>.csv[.gz]

with `<station>` in `porto_vigo, illas_cies, illa_ons, forcarei, campolongo`
(see `config/stations.yaml`). Periods used in the study (UTC):

| Season | Start | End |
|---|---|---|
| 2023–24 | 2023-08-31 | 2024-03-01 |
| 2024–25 | 2024-08-31 | 2025-03-01 |
| 2025–26 | 2025-08-31 | 2026-03-01 |

| Station | MeteoGalicia id | lat | lon | alt (m) |
|---|---|---|---|---|
| Porto de Vigo | 14001 | 42.241670 | −8.727587 | 7 |
| Illas Cíes | 10125 | 42.213900 | −8.906000 | 25 |
| Illa de Ons (Bueu) | 10126 | 42.382084 | −8.936188 | 121 |
| Forcarei | 10163 | 42.610943 | −8.370965 | 674 |
| Pontevedra-Campolongo | 10156 | 42.425896 | −8.643984 | 20 |

Format: UTF-8 with BOM, one preamble line ("Período de consulta…"), then
`Fecha;Variable;Valor;Código validación;Unidad` (`,` separator also accepted).
Timestamps are UTC. Codes: `-9999` = missing, `0` = outside MeteoGalicia's night flag.
`pipeline/csv_to_rdf.py` reads both formats.
