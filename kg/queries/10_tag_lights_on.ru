# Materialise vcl:christmasLightsOn on brightness observations of the target
# and secondary sensors (English, OWL-Time version of the TFM-IA query
# NavidadVigo/insertLucesNavidadOnOff.sparql). Not needed by the event study,
# which works from the switch-off instants, but kept for exploratory queries
# (e.g. ON vs OFF distributions) and for GraphDB users.
PREFIX vcl:     <http://example.org/vcl#>
PREFIX sosa:    <http://www.w3.org/ns/sosa/>
PREFIX dul:     <http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#>
PREFIX time:    <http://www.w3.org/2006/time#>
PREFIX xsd:     <http://www.w3.org/2001/XMLSchema#>

INSERT { ?obs vcl:christmasLightsOn ?on }
WHERE {
  ?sensor vcl:studyRole ?role .
  VALUES ?role { vcl:TargetSite vcl:SecondarySite }
  ?obs sosa:madeBySensor ?sensor ;
       sosa:observedProperty vcl:NightSkyBrightness ;
       sosa:resultTime ?t ;
       vcl:isAstronomicalNight true .
  ?campaign a vcl:ChristmasLightingCampaign ;
            vcl:campaignStart ?cs ; vcl:campaignEnd ?ce .
  FILTER (xsd:date(SUBSTR(STR(?t), 1, 10)) >= ?cs - "P1D"^^xsd:dayTimeDuration &&
          xsd:date(SUBSTR(STR(?t), 1, 10)) <= ?ce + "P1D"^^xsd:dayTimeDuration)
  BIND (EXISTS {
    ?campaign dul:hasPart/time:hasTime ?i .
    ?i time:hasBeginning/time:inXSDDateTimeStamp ?on0 ;
       time:hasEnd/time:inXSDDateTimeStamp ?off0 .
    FILTER (?t >= ?on0 && ?t < ?off0)
  } AS ?on)
}
