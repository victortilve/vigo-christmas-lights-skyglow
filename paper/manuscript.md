---
title: "Festive lighting and urban skyglow: a knowledge-graph-driven event study of Vigo's Christmas lights"
author: "Víctor Tilve"
bibliography: references.bib
status: draft - results sections are filled from results/ once all data are in
---

# Abstract

Christmas lighting is a deliberate, seasonal addition of light at night whose effect on
sky brightness has rarely been measured from the ground. We exploit the nightly scheduled
switch-off of Vigo's Christmas lights (NW Spain) as a repeated natural experiment, using
three seasons (2023–24 to 2025–26) of 10-minute Sky Quality Meter data from the MeteoGalicia
network at the Port of Vigo (≈ 0.5 km from Porta do Sol, the centre of the lighting), the Illas Cíes National Park (15 km)
and two reference sites. All data and schedules are integrated in a knowledge graph
(SOSA/SSN, OWL-Time) and the analysis tables are SPARQL results. A difference-in-differences
event study compares the brightness step at the switch-off with the same clock time on
lights-free nights, with permutation, bootstrap and placebo-time inference. In the first two
seasons the switch-off darkened the zenith sky at the port by 0.60 mag/arcsec² (95 % CI
0.21–1.00; p = 0.002), i.e. the lights contributed ≈ 43 % of the zenith radiance. The effect
was not reproduced in 2025–26 (−0.08; −0.47 to 0.36), a season analysed with pre-specified
methods that had few rainy lighting nights. The effect is concentrated on rainy, overcast
nights (≈ 1.1 mag on wet nights vs ≈ 0.15 mag on dry nights; interaction p = 0.004),
consistent with cloud amplification of upward light. No effect was detected at the Cíes
(upper bound 13–18 % of their zenith radiance). We discuss schedule verification and a
weather-stratified, pre-registered test in the 2026–27 campaign.

# 1. Introduction

Artificial light at night has brightened the sky over most of the populated world
[@Falchi2016Atlas; @Kyba2015Worldwide] and the visibility of stars keeps falling
[@Kyba2023Citizen]. Seasonal festive lighting is a conspicuous, deliberately added source:
satellite data show that Christmas and New Year lighting raises night-time radiance by
20–50 % in many cities [@Roman2015Holidays]. Ground-based evidence on its effect on sky
brightness, however, is scarce. The closest precedent, in Funchal, compared four nights
with a hand-held SQM and found a ≈36 % brighter clear sky with the lights on, with the
authors noting the small sample and the lack of control for weather
[@Czaplicka2026Funchal].

Vigo (≈ 295 000 inhabitants, NW Spain) runs a large and widely publicised Christmas
lighting campaigns, and MeteoGalicia operates a continuous SQM network that includes a
sensor at the Port of Vigo, ≈ 0.5 km from Porta do Sol, and another one at the Illas Cíes,
part of the Atlantic Islands of Galicia National Park, 15 km offshore
[@Bara2016Anthropogenic]. The lights are switched off every night at a scheduled time,
providing a repeated natural experiment similar to planned switch-off studies
[@Bara2019Streetlights; @Kyba2021StreetLighting] and to the COVID-19 lockdowns
[@Jechow2020Lockdown; @BustamanteCalabria2021Lockdown].

We ask (i) whether the switch-off produces a measurable darkening of the zenith sky at
the Port of Vigo and (ii) whether a residual effect reaches the Cíes. Methodologically,
the whole workflow is driven by a knowledge graph [@Hogan2021KG]: measurements, sensors and
lighting schedules are represented with SOSA/SSN [@Janowicz2019SOSA; @Haller2019SSN],
OWL-Time [@W3C2022OWLTime] and GeoSPARQL [@Battle2012GeoSPARQL], and every analysis table
is the result of a SPARQL query.

# 2. Data

## 2.1 Sky-brightness and meteorological data

We use 10-minute data from five stations of the MeteoGalicia network (Table 1) for three
winter periods (31 Aug–1 Mar of 2023–24, 2024–25 and 2025–26). Each station records zenith
night-sky brightness with an SQM-LR photometer and, at the same site, air temperature,
dew point, relative humidity, precipitation and (except Forcarei) pressure. After
serialisation the graph holds 2.1 million observations (23.5 million triples).
Readings are kept only during astronomical night (Sun ≤ −18°) with the Moon below the
horizon, computed for each sensor with PyEphem; this leaves 88 188 sky-brightness readings.
Moonlit readings are discarded rather than modelled (§3).

**Table 1.** Stations. Geodesic (WGS84) distance to Porta do Sol, the centre of the lighting and site of the main Christmas tree (centroid of OpenStreetMap relation 20016804; cf. Wikidata Q126946339). Map: Figure 1b.

| Site | Role | MeteoGalicia id | Lat, lon | Alt. (m) | Distance (km) |
|---|---|---|---|---|---|
| Porto de Vigo | target | 14001 | 42.2417, −8.7276 | 7 | 0.46 |
| Illas Cíes | secondary | 10125 | 42.2139, −8.9060 | 25 | 15.2 |
| Illa de Ons | reference | 10126 | 42.3821, −8.9362 | 121 | 23.6 |
| Forcarei | primary reference | 10163 | 42.6109, −8.3710 | 674 | 50.7 |
| Pontevedra-Campolongo | not used as control | 10156 | 42.4259, −8.6440 | 20 | 21.9 |

## 2.2 Lighting schedules

The City Council announced the schedules in the press; no switching telemetry was available.
All campaigns switch on at 18:00 local time (17:00 UTC). Switch-off times (local) were:

| Season | Campaign | Sun–Wed evenings | Thu–Sat, holidays and eves | All night |
|---|---|---|---|---|
| 2023–24 | 24 Nov–14 Jan | 00:30 | 02:00 | 23–25, 30–31 Dec; 1, 5, 6 Jan |
| 2024–25 | 16 Nov–12 Jan | 00:00 | 02:00 | idem |
| 2025–26 | 15 Nov–11 Jan | 01:00 | 04:00 | idem |

For 2023–24 two newspapers disagree (00:30/02:00 vs 01:00/04:00); we adopt the former, which
the change-point scan supports (§4.1).

## 2.3 Knowledge graph

Every input of the analysis is a node of an RDF graph (Figure 1): observations are
`sosa:Observation`s made by `sosa:Sensor`s with GeoSPARQL geometries; each reading carries the
solar and lunar altitude; each lighting night is an `event:Event`, part of a campaign, whose
`time:ProperInterval` has switch-on and switch-off `time:Instant`s. The graph extends the
knowledge-representation work of a previous master's thesis [@Tilve2025TFM], whose astronomical-night
flag actually corresponded to civil twilight (−6°) and is replaced here by −18°. The analysis
tables are the results of four SPARQL queries (schedule, campaigns, dark-sky readings,
meteorology); no schedule or filter is hard-coded in the statistics.

*Figure 1: graph schema (to be drawn).*

![Figure 2: Municipal polygon of Vigo (IGN/CNIG boundary lines, GeoSPARQL) with the SQMs inside it and Porta do Sol, drawn from the graph as in Tilve (2025, Fig. 4.2).](../results/figures/map_sensors.png)

# 3. Methods

Full specification in `docs/methods.md`; summary:

* **Step estimator.** For night $n$ with scheduled switch-off $T_n$, the step
  $\Delta_n$ is the median of the analysed series in $(T_n, T_n+90\,\text{min}]$ minus the
  median in $[T_n-90\,\text{min}, T_n)$, requiring ≥ 4 readings on each side. The series is
  the site magnitude or its difference with a reference site (Forcarei, or Ons).
* **Difference-in-differences.** $\hat\tau$ = mean step on lighting nights − mean step on
  control nights (lights-free nights of the same weekday class, up to four weeks before and
  after each campaign, at the same UTC clock time). $\hat\tau>0$ means the sky darkens when the
  lights go off. The share of the lights-on zenith radiance due to the lights is
  $f = 1-10^{-0.4\hat\tau}$.
* **Inference** at night level: stratified permutation test (10 000 permutations, one-sided),
  percentile bootstrap CI, placebo switch-off times where the lights do not change state,
  change-point scan over ±120 min with max-T family-wise correction, and OLS adjustment for
  humidity, dew-point depression and precipitation with season fixed effects and HC3 errors
  [@Good2005Permutation; @Efron1993Bootstrap; @Bertrand2004DiD; @Westfall1993Resampling].
* **Pre-specification.** Primary hypothesis: Porto de Vigo − Forcarei, Sun–Wed switch-off.
  2023–24 and 2024–25 were used while developing the method (*exploratory*); 2025–26 was analysed
  afterwards with frozen parameters (*confirmatory*). Thu–Sat switch-offs and the Cíes are
  secondary.

# 4. Results

## 4.1 Porto de Vigo

**Table 2.** Effect of the Sun–Wed switch-off at Porto de Vigo (τ in mag/arcsec²; f =
share of lights-on radiance; p = one-sided permutation p-value).

| Series | Seasons | Nights (lights/control) | τ [95 % CI] | f [95 % CI] | p | τ adjusted for weather |
|---|---|---|---|---|---|---|
| Porto − Forcarei | 2023–25 (exploratory) | 22/27 | **0.60** [0.21, 1.00] | 43 % [17, 60] | 0.002 | 0.76 ± 0.24 |
| Porto − Forcarei | 2025–26 (confirmatory) | 15/15 | −0.08 [−0.47, 0.36] | — | 0.64 | −0.01 ± 0.26 |
| Porto − Forcarei | all three | 37/42 | 0.34 [0.04, 0.64] | 27 % [4, 44] | 0.013 | 0.36 ± 0.18 |
| Porto alone | 2023–25 | 23/28 | 0.55 [0.16, 0.93] | 40 % [14, 57] | 0.002 | 0.69 ± 0.23 |
| Porto alone | 2025–26 | 15/15 | 0.04 [−0.36, 0.45] | 4 % | 0.43 | 0.10 ± 0.25 |
| Porto − Ons | 2023–25 | 23/28 | 0.54 [0.12, 0.99] | 39 % [10, 60] | 0.004 | 0.68 ± 0.26 |
| Porto − Ons | 2025–26 | 15/15 | −0.20 [−0.71, 0.29] | — | 0.77 | −0.17 ± 0.31 |

In the exploratory seasons the sky over the port darkens by about 0.6 mag when the lights are
switched off, relative to the same clock time on lights-free nights; the estimate is the same
with either reference and without a reference, survives the weather adjustment, and lies
3.7–5.7 placebo standard deviations above the null. The change-point scan peaks exactly at the
scheduled instant (max at offset 0; family-wise p = 0.012), rising from about −60 min, which is
consistent with lights being switched off progressively or a few minutes early. The event-time
curves (Figure 2) show the darkening on lighting nights and its absence on control nights.

**The effect does not replicate in 2025–26.** The confirmatory estimate is null with every
reference, no offset within ±120 min shows a step (scan family-wise p = 0.97), and the event-time
curves of lighting and control nights overlap. The confirmatory interval excludes the exploratory
point estimate only marginally (upper limit 0.36 vs 0.60); with 15 + 15 nights the minimum
detectable effect is ≈ 0.5 mag.

Thu–Sat switch-offs (02:00 or 04:00) show no effect in any season (Porto − Forcarei, all seasons:
τ = −0.06 [−0.36, 0.25]).

## 4.2 Level diagnostics at Porto

On clear nights (Forcarei RH ≤ 90 %, no rain) the background brightness at Porto is stable over
the three seasons: Porto − Forcarei is −3.0 to −3.1 mag every September–October and the 15-night
rolling median at Porto stays at 18.2–18.5 mag/arcsec² (Figure 4, `monthly_levels.csv`). The
large night-to-night spread at Porto (14.5–19 mag/arcsec²) comes from cloudy and rainy nights,
when low cloud reflects the city and port lighting back to the sensor [@Kyba2011Clouds]; the ten
brightest Porto nights of 2025–26 were all wet or saturated. The reference sites do not
reproduce this amplification, so site differencing removes only part of the weather signal.
Weather was also unbalanced between groups in 2025–26: 67 % of the control nights had rain at
Porto versus 32 % of the lighting nights (2023–24: 45 % vs 47 %; 2024–25: 26 % vs 23 %).
Level comparisons (lights vs control nights at the same clock time) are therefore dominated by
weather and are not used for inference.

## 4.3 Illas Cíes

No effect is detected at the Cíes in any season or reference (Sun–Wed, Cíes − Forcarei, all seasons:
τ = 0.05 [−0.10, 0.21], p = 0.33; Cíes alone 2025–26: 0.18 [−0.04, 0.41], p = 0.06, not
reproduced with Ons as reference: −0.09 [−0.43, 0.20]). Pooling the three seasons, the upper 95 % limits bound the
contribution of the Christmas lights to the zenith radiance at the Cíes to 13–18 % depending on
the reference. Since the Cíes sky is ≈ 4 mag (≈ 40 times in radiance) darker than the port's,
the absolute radiance that could reach the islands is at most ~1 % of the radiance removed at
the port by the switch-off, consistent with the steep decline of skyglow with distance [@Walker1977;
@Garstang1986; @BaraLima2018Photons].

## 4.4 Sensitivity analyses and the role of rain

The exploratory Porto estimate does not depend on the window (Porto − Forcarei: 0.50, 0.60 and
0.55 mag for ±60, ±90 and ±120 min; all p ≤ 0.003). It does depend strongly on the weather
(Table 3). Splitting nights by rain at Porto within the window, the step is ≈ 1.1 mag on wet
nights (f ≈ 65 %) and ≈ 0.15–0.20 mag, not significant, on dry nights; the lights × rain
interaction is significant in the exploratory seasons (p = 0.004 for Porto alone, 0.010 for
Porto − Forcarei) and over all seasons (p = 0.012 and 0.032). In 2025–26 the wet-night estimate
points in the same direction (0.18–0.28 mag) but rests on only 4 wet lighting nights. The Cíes
show no effect and no interaction in any variant.

**Table 3.** Sun–Wed switch-off effect at Porto by weather (90-min window; τ in mag/arcsec²).

| Series | Seasons | Dry nights: τ [95 % CI] (n L/C) | Wet nights: τ [95 % CI] (n L/C) | Interaction p |
|---|---|---|---|---|
| Porto | 2023–25 | 0.13 [−0.34, 0.59] (15/16) | **1.14** [0.71, 1.61] (8/12) | 0.004 |
| Porto | 2025–26 | −0.01 [−0.57, 0.50] (11/7) | 0.27 [−0.35, 1.16] (4/8) | 0.65 |
| Porto | all | 0.05 [−0.31, 0.39] (26/23) | **0.81** [0.45, 1.20] (12/20) | 0.012 |
| Porto − Forcarei | 2023–25 | 0.18 [−0.30, 0.67] (15/15) | **1.16** [0.65, 1.66] (7/12) | 0.010 |
| Porto − Forcarei | 2025–26 | −0.14 [−0.58, 0.30] (11/7) | 0.18 [−0.63, 1.35] (4/8) | 0.66 |
| Porto − Forcarei | all | 0.03 [−0.30, 0.37] (26/22) | **0.78** [0.31, 1.29] (11/20) | 0.032 |

This pattern is what cloud amplification predicts [@Kyba2011Clouds; @Kyba2012Red;
@Jechow2017Clouds; @Sciezor2020Clouds]: under a low, overcast sky the light emitted upward by
the decorations is scattered back towards the sensor a few hundred metres away, so switching them off produces a
large drop; under a clear sky the zenith-pointing SQM sees little of the near-horizontal and
downward light of the installation. It also explains part of the non-replication: 2025–26 had
few wet lighting nights (4 of 15, against 8 of 23 in 2023–25 combined).

## 4.5 Season-by-season and joint assessment

**Table 4.** Effect of the lights at Porto de Vigo by season and pooled (mag/arcsec²; 95 % CI).
Step = difference-in-differences at the Sun–Wed switch-off (Porto − Forcarei); Level − background
= clear-night level before switch-off time on lighting nights subtracted from the same season's
lights-free clear-night background (Porto alone).

| | Step, all nights | Step, wet nights | Step, dry nights | Level − background (clear) |
|---|---|---|---|---|
| 2023–24 | **0.77** [0.25, 1.31] (13/12) | **1.39** [0.72, 2.08] (6/6) | 0.17 [−0.39, 0.76] | −0.24 [−2.13, 0.75] (11/7) |
| 2024–25 | 0.52 [−0.12, 1.21] (9/15) | — (1 wet lighting night) | 0.22 [−0.51, 0.96] | 0.68 [−0.15, 1.33] (22/7) |
| 2025–26 | −0.08 [−0.48, 0.36] (15/15) | 0.18 [−0.63, 1.33] (4/8) | −0.14 [−0.58, 0.29] | **0.70** [0.10, 1.89] (16/8) |
| Pooled, fixed effect | **0.30** [0.01, 0.59] | **1.02** [0.45, 1.58] | 0.02 [−0.30, 0.34] | **0.54** [0.01, 1.07] |
| Pooled, random effects | 0.38 [−0.18, 0.93] | 0.85 [−0.33, 2.02] | 0.02 [−0.30, 0.34] | **0.54** [0.01, 1.07] |
| Heterogeneity | Q p = 0.037, I² = 70 % | Q p = 0.052, I² = 73 % | I² = 0 | I² = 0 |

*Per season.* The switch-off step is clear in 2023–24 (p = 0.006), borderline in 2024–25
(p = 0.07) and absent in 2025–26. In the two seasons with enough wet lighting nights the wet-night
step is large (1.39 mag in 2023–24) and in every season the dry-night step is small (0.1–0.2 mag).

*Background outside Christmas.* Vigo's clear-night background at Porto shows no trend over the
three seasons (+0.10 ± 0.21 mag yr⁻¹, p = 0.65; relative to Forcarei +0.10 ± 0.19), so the
year-to-year differences are not explained by a changing city background. Subtracting each
season's own background, the lights brighten the clear-night zenith sky at Porto by 0.54 mag
(pooled; 95 % CI 0.01–1.07, f ≈ 39 %), with no heterogeneity between seasons. Relative to Forcarei
the pooled level effect is 0.25 [−0.14, 0.64]. Each season contributes only 7–8 clear lighting
nights, so these level estimates are imprecise.

*Joint assessment.* The two estimators answer slightly different questions — the step measures
what disappears at the switch-off; the level difference measures how much brighter lighting nights
are than the season's background before the switch-off — and they disagree season by season
(the step falls over time, the level effect rises). Pooled, both indicate a positive contribution of
the lights at the port, of the order of 0.3–0.5 mag (25–40 % of the radiance), but the seasons are
heterogeneous for the step (I² = 70 %), so the random-effects estimate (0.38 [−0.18, 0.93]) is the
honest joint summary for that estimator. At the Cíes every estimator and season is null
(pooled step 0.07 [−0.08, 0.23]; level − background 0.02 [−0.10, 0.13]).

# 5. Discussion

**Magnitude.** The exploratory estimate, f ≈ 40 % of the zenith radiance at the port, is of the
same order as the ≈ 36 % brighter clear sky reported for Funchal with the lights on
[@Czaplicka2026Funchal] and as the 20–50 % holiday increases seen from space
[@Roman2015Holidays]. Because the SQM is in the city centre, ≈ 0.5 km from Porta do Sol and closer still to decorated streets, this is a near-field
measurement of the lights' own contribution, not of city-wide skyglow.

**Weather dependence.** The effect at the port is essentially a cloudy-night phenomenon: ≈ 1.1 mag
(≈ 65 % of the zenith radiance) on wet nights and indistinguishable from zero on dry nights.
Christmas lights therefore matter most for skyglow exactly when cloud cover amplifies all
urban light, a point relevant for the ecological impact of festive lighting in a rainy Atlantic
city. Because the weather split was not pre-specified, it should be confirmed with the 2026–27
campaign.

**Non-replication.** We consider four explanations for the null 2025–26 result. (i) *Schedule*:
the announced 01:00 switch-off was not applied; the ±120 min scan makes a simple clock shift
unlikely. (ii) *Installation*: the decoration near the sensor was reduced or changed (2025–26 had
1 161 arches, 2 883 motifs and 2 667 decorated trees; the layout near the port should be
checked). (iii) *Weather*: since the effect appears mainly on wet nights, a season with only 4 wet lighting
nights (and 67 % wet control nights) has little power; the wet-night estimate of 2025–26 is
positive but imprecise. (iv) *Instrument*: no drift or step is visible in the clear-sky
background at Porto, which argues against a sensor change. Distinguishing these
requires municipal switching telemetry and MeteoGalicia's maintenance log.

**Clouds** amplify urban skyglow [@Kyba2011Clouds; @Kyba2012Red; @Jechow2017Clouds; @Sciezor2020Clouds]
and are not measured at the sites; site differencing and the humidity/precipitation adjustment did
not change the conclusions, but a cloud product (ceilometer or satellite) would strengthen them.
The SQM's spectral response to the LED decorations [@SanchezDeMiguel2017SQM] may make the
magnitude scale of the effect differ from a visual or V-band estimate.

**Knowledge graph.** Representing the schedules as OWL-Time instants made the analysis
schedule-agnostic: changing a switch-off time (e.g. adopting the alternative 2023 schedule) is a
graph edit, and every number in this paper is reproducible from four SPARQL queries.

# 6. Conclusions

1. During 2023–24 and 2024–25 the scheduled midnight switch-off of the Christmas lights darkened the
   zenith sky at the Port of Vigo by ≈ 0.6 mag/arcsec² (≈ 40 % of the radiance), with consistent
   results across references, window widths and placebo calibration.
2. The effect is concentrated on rainy, overcast nights (≈ 1.1 mag, ≈ 65 % of the radiance) and is
   not detectable on dry nights, consistent with cloud amplification of upward light.
3. The effect was not reproduced in 2025–26, a season analysed with pre-specified methods. The
   clear-sky background at Porto was stable, so the sensor is not the obvious cause; an unverified
   schedule, changes in the installation near the port and an unfavourable weather balance remain
   as explanations and must be clarified before claiming a general effect.
4. No effect of the Christmas lights is detectable at the Illas Cíes (upper bound 13–18 % of
   their zenith radiance).
5. The current 2026–27 campaign offers a fully pre-registered test, stratified by weather, if the
   real switch-off times are recorded.

# Data and code availability

Code, SPARQL queries and graphs: https://github.com/victortilve/vigo-christmas-lights-skyglow
(to be archived on Zenodo with a DOI at submission). Raw data: MeteoGalicia.

# References
