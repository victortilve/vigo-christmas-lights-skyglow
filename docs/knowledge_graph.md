# Knowledge graph

Figure 1 of the manuscript. Prefixes: `sosa:` SOSA/SSN, `time:` OWL-Time, `event:` Event
ontology, `dul:` DOLCE+DnS Ultralite, `geo:` GeoSPARQL, `vcl:` study vocabulary
(`kg/schema/vcl_vocabulary.ttl`), `ex:` sensor IRIs inherited from TFM-IA.

```mermaid
graph LR
  OBS["sosa:Observation<br/>vcl:sunAltitude, vcl:moonAltitude<br/>vcl:isAstronomicalNight, vcl:isMoonAboveHorizon"]
  SEN["sosa:Sensor (SQM-LR)<br/>vcl:studyRole, vcl:distanceToLightsKm"]
  PROP["sosa:ObservableProperty<br/>vcl:NightSkyBrightness, vcl:RelativeHumidity, ..."]
  GEOM["sf:Point<br/>geo:asWKT, wgs84:alt"]
  NET["ex:SQM_Network_MeteoGalicia<br/>sosa:Platform"]
  CAMP["vcl:ChristmasLightingCampaign<br/>vcl:campaignStart, vcl:campaignEnd"]
  NIGHT["vcl:LightingNight (event:Event)<br/>dcterms:date"]
  STYPE["vcl:ScheduleType<br/>Weekday / Weekend / AllNight"]
  INT["time:ProperInterval"]
  ON["time:Instant<br/>switch-on (UTC)"]
  OFF["time:Instant<br/>switch-off (UTC)"]
  SRC["vcl:ScheduleSource<br/>vcl:verified false"]
  VIGO["wd:Q8745 Vigo"]

  OBS -- sosa:madeBySensor --> SEN
  OBS -- sosa:observedProperty --> PROP
  OBS -- "sosa:resultTime (xsd:dateTime)" --> OBS
  SEN -- geo:hasGeometry --> GEOM
  SEN -- dcterms:isPartOf --> NET
  CAMP -- dul:hasPart --> NIGHT
  CAMP -- dul:hasLocation --> VIGO
  CAMP -- vcl:scheduleSource --> SRC
  NIGHT -- vcl:scheduleType --> STYPE
  NIGHT -- time:hasTime --> INT
  INT -- time:hasBeginning --> ON
  INT -- time:hasEnd --> OFF
```

The link between observations and nights is made at query time by comparing
`sosa:resultTime` with the instants (`kg/queries/10_tag_lights_on.ru` materialises it as
`vcl:christmasLightsOn` if needed). The event study uses the switch-off instants directly
(`kg/queries/01_lighting_schedule.rq`).

## Changes with respect to TFM-IA

| TFM-IA | This study | Reason |
|---|---|---|
| `ex:esNocheAstronomica` from astral dusk/dawn (−6°) | `vcl:isAstronomicalNight` with Sun ≤ −18° + stored altitude | the TFM flag was civil twilight |
| `ex:hayBrilloLuna` (Moon zones/centroids) | `vcl:moonAltitude`, `vcl:isMoonAboveHorizon` | moonlit readings excluded outright |
| one shared `time:Interval` per day type with `xsd:time` ends | one `time:ProperInterval` per night with `time:Instant` ends | OWL-Time compliant; no string arithmetic in SPARQL |
| Spanish labels | English labels (Spanish kept as `@es` where useful) | publication |
