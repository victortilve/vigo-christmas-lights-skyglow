---
title: "Christmas lighting and night-sky brightness in Vigo (Spain): an event study of the nightly switch-off with a knowledge graph"
bibliography: ../references.bib
csl: ../sage-vancouver-lrt.csl
link-citations: false
---

**Running title:** Christmas lighting and sky brightness in Vigo

**Víctor Tilve**^1,2,3^ (ORCID 0000-0002-9904-7735)

^1^ Calidade do Ceo Nocturno, Galicia, Spain

^2^ Centro Asociado UNED-Pontevedra, Pontevedra, Spain

^3^ Red Española de Estudios sobre la Contaminación Lumínica (REECL), Spain

**Corresponding author:** Víctor Tilve, Calidade do Ceo Nocturno, Galicia, Spain. E-mail: victortilve@calidadedoceo.gal

**Manuscript type:** Special Issue: LPTMM 2026 (Original Research Article)

**Word count:** about 6500 words (main text, excluding tables, figure captions and references); abstract about 265 words; 8 figures; 7 tables

# Abstract

Christmas lighting adds a large amount of artificial light to city centres for several weeks every winter. However, its effect on the brightness of the night sky has rarely been measured from the ground. In this study we use the scheduled nightly switch-off of the Christmas lights of Vigo (north-west Spain) as a repeated natural experiment. We analysed three winters (2023–24 to 2025–26) of 10-minute zenith sky brightness data from the Sky Quality Meter network of MeteoGalicia. The main sensor is in the Port of Vigo, 0.46 km from Porta do Sol, which is the centre of the lighting installation. A second sensor is on the Illas Cíes, 15 km away, and two distant stations are used as references. All data and lighting schedules were stored in a knowledge graph, and every analysis table is the result of a SPARQL query. We estimated the effect with a difference-in-differences design, which compares the change in brightness at the switch-off with the change at the same clock time on nights without lights. In the first two winters the switch-off made the zenith sky darker by 0.60 mag/arcsec² (95% CI 0.21–1.00), so the lights produced about 43% of the zenith radiance at the port. The effect was much larger on rainy, overcast nights (about 1.1 mag) than on dry nights (about 0.15 mag). On the other hand, the effect was not repeated in 2025–26. The pooled estimate for the three winters was 0.38 mag (random effects, 95% CI −0.18 to 0.93), and no effect was found on the Illas Cíes, even relative to the neighbouring island of Ons.

**Keywords:** light pollution, skyglow, Christmas lighting, Sky Quality Meter, event study, clouds, knowledge graph

# 1. Introduction

Artificial light at night has made the night sky brighter over a large part of the populated world.[@Falchi2016Atlas; @Falchi2023Light; @Bara2023Artificial] In addition, observations by citizens show that the number of visible stars continues to fall every year,[@Kyba2023Citizen] and artificial light at night has well-documented effects on many organisms.[@Sanders2021Metaanalysis] Most studies of skyglow consider the permanent lighting of a city, such as street lighting, buildings and advertising. However, many cities also install festive lighting for a few weeks in winter, and this temporary lighting is often very intense in the city centre.

Satellite data show that the lighting of the Christmas and New Year period increases the night-time radiance of many cities by 20–50%,[@Roman2015Holidays] and large cultural celebrations increase night-time light at a global scale.[@Ramirez2023Human] Nevertheless, there is little evidence from the ground about the effect of this lighting on the brightness of the sky. The closest study was carried out in Funchal (Portugal), where a hand-held photometer was used on four nights.[@Czaplicka2026Funchal] In that study the clear sky was about 36% brighter with the Christmas lights on, but the authors noted the small number of nights and the lack of control for weather. For this reason, a study with many nights, fixed instruments and a control for weather is still necessary.

Vigo is a city of about 295 000 inhabitants in Galicia, in the north-west of Spain. Its Christmas lighting has become very large in recent years, and the City Council presents it as a major tourist attraction. At the same time, the regional weather service MeteoGalicia operates a network of Sky Quality Meters (SQM) that measure the brightness of the zenith sky every 10 minutes.[@Tilve2025TFM] One of these sensors is in the Port of Vigo, near the city centre. Another sensor is on the Illas Cíes, which are part of the Atlantic Islands of Galicia National Park. As a result, Vigo offers a good opportunity to measure the effect of festive lighting with continuous data. The visual impact of the installation is clear from the other side of the ría (bay) (Figure 1). In these two photographs, taken with the same camera settings, the lights of the city centre are much more visible when the Christmas lighting is on. In addition, the difference between both images shows that the new light is concentrated in the area of the decorations.

![Figure 1. Vigo seen from O Fiunchal (Moaña), about 4.0 km across the Ría de Vigo (bay) from Porta do Sol, on 23 November 2019, the night of the switch-on: (top) before the switch-on, 20:01; (middle) with the Christmas lighting on, 21:18; (bottom) difference between the two images, with inverted colours, made by the photographer. The red ellipse marks the city centre, where the decorations are concentrated. Sony Alpha 7 with Sigma 135 mm lens, ISO 160, f/6.3, 8 s in both images. Photographs: © Ricardo Lago, reproduced with written permission.](figures/fig1_lago_2019_off_on.jpg){width=95%}

The Christmas lights of Vigo are switched off every night at a time announced in advance. Therefore, every lighting night contains a sudden and planned reduction of light, similar to the planned switch-off experiments with street lighting.[@Bara2019Streetlights; @Kyba2021StreetLighting; @Sciezor2021Effect; @Zamorano2023Controlling] In the same way, ground measurements have shown the skyglow produced by temporary event lighting, such as a large music festival.[@Jechow2024There] This situation is also similar to the reductions of activity during the COVID-19 lockdowns, which were used to study the effect of human activity on skyglow.[@BustamanteCalabria2021Lockdown] In this paper we treat each switch-off as a small experiment, and we compare it with the same clock time on nights without Christmas lights.

The study tries to answer two research questions about the effect of the lights on the zenith sky. First, we ask whether the switch-off of the Christmas lights produces a measurable darkening of the zenith sky at the Port of Vigo. Second, we ask whether part of this effect reaches the Illas Cíes, 15 km away. In addition, we assess each winter separately and then all winters together, because the installation and the weather change from one year to the next.

In addition to these questions, the study also has a methodological aim related to data management. All measurements, sensors, places and lighting schedules are represented in a knowledge graph.[@Hogan2021KG] We use standard vocabularies for sensors and observations (SOSA/SSN),[@Janowicz2019SOSA] for time intervals (OWL-Time)[@W3C2022OWLTime] and for geometries (GeoSPARQL 1.1).[@Car2022Geosparql] Knowledge graphs have already been used to improve the access to environmental sensor data.[@Wu2024Use] Consequently, every table used in the statistical analysis is the result of a query to the graph, and no schedule or filter is written by hand in the code. This work continues a previous master's thesis on the representation of knowledge about light pollution,[@Tilve2025TFM] and its framework was presented at the LPTMM 2026 conference.

# 2. Study area and data

## 2.1 Sky brightness and weather stations

We used data from four stations of the MeteoGalicia network (Table 1 and Figure 2). Each station has an SQM-LR photometer pointed to the zenith, and it also measures air temperature, dew point, relative humidity and precipitation. The data cover three winter periods, from 31 August to 1 March of 2023–24, 2024–25 and 2025–26. Each period therefore includes the Christmas campaign and several weeks before and after it.

The target station is in the Port of Vigo, near the historic centre of the city. We calculated its distance to Porta do Sol, the square with the main Christmas tree and the centre of the lighting. For this calculation we took the coordinates of Porta do Sol from OpenStreetMap (relation 20016804) and checked them against Wikidata (item Q126946339). Both sources agree within 4 m, and the geodesic distance on the WGS84 ellipsoid is 0.46 km. In the same way, the station on the Illas Cíes is 15.2 km from Porta do Sol.

Two other stations were used as references, because they are far from the lights of Vigo. Forcarei is an inland station at 674 m, 50.7 km from Porta do Sol, and it is the primary reference. Illa de Ons is an island station at 23.6 km, at the mouth of the neighbouring Ría de Pontevedra (bay). For this reason, Ons is the natural reference for the Illas Cíes, because both islands have a similar marine environment and similar weather. In contrast, Forcarei is often above the low clouds and fog that cover the coast. We therefore report all results with both references.

**Table 1.** Stations used in the study. Distances are geodesic (WGS84) distances to Porta do Sol.

| Station | Role in the study | MeteoGalicia id | Latitude, longitude | Altitude (m) | Distance (km) |
|---|---|---|---|---|---|
| Porto de Vigo | Target | 14001 | 42.2417, −8.7276 | 7 | 0.46 |
| Illas Cíes | Secondary target | 10125 | 42.2139, −8.9060 | 25 | 15.2 |
| Illa de Ons | Alternative reference | 10126 | 42.3821, −8.9362 | 121 | 23.6 |
| Forcarei | Primary reference | 10163 | 42.6109, −8.3710 | 674 | 50.7 |

![Figure 2. Municipal area of Vigo (IGN/CNIG boundary lines stored as a GeoSPARQL polygon) with the SQM stations of Porto de Vigo and Illas Cíes and the position of Porta do Sol. The map is drawn from the knowledge graph. Distances are geodesic distances to Porta do Sol.](../../results/figures/map_sensors.png){width=90%}

## 2.2 Selection of dark readings

The Moon and the twilight change the brightness of the sky much more than the Christmas lights. For this reason, we kept only the readings taken during astronomical night, when the Sun is at least 18° below the horizon. We also removed all readings taken with the Moon above the horizon. The altitudes of the Sun and the Moon were calculated for each sensor and each reading with the PyEphem library.

We decided to remove the moonlit readings instead of modelling them. The light of the Moon scattered in the atmosphere depends on the aerosols, the humidity and the geometry of each site,[@Puschnig2022Trends] so it cannot be removed by a simple difference between two stations. After this selection, the data set contains 88 188 sky brightness readings. In total, the graph holds 2.1 million observations of all variables, which correspond to 23.5 million RDF triples.

## 2.3 Overview of the measurements

MeteoGalicia publishes the SQM readings, but it does not publish any summary of them. For this reason, Table 2 and Figure 3 give a first description of the data used in this study. For each station and night we took the median of the dark readings between 21:00 and 04:00 UTC. This gives about 32 readings per night and between 361 and 373 nights per station in the three winters.

The sky at Porto de Vigo is much brighter than at the other stations. Its median nightly value was 17.3 mag/arcsec², about 3.6 to 3.9 mag brighter than the islands and Forcarei, which means a zenith radiance about 30 to 40 times higher. In addition, the values at the port are much more spread out, with a standard deviation of 1.22 mag compared with 0.32–0.52 mag at the other stations. On clear nights the port stays close to 18.3 mag/arcsec², while on cloudy and rainy nights it can reach 14.5 mag/arcsec² (Figure 3a). In contrast, at the islands and at Forcarei the difference between clear and other nights is only a few tenths of a magnitude.

The level at the port also changes during each winter (Figure 3b). Its monthly medians change by more than one magnitude, and the brightest months are usually between November and February, which are also the wettest months. Consequently, a simple comparison of the months with and without Christmas lights would mix the effect of the lights with the effect of the weather. At the other stations the monthly medians change by about half a magnitude or less. Clear nights, as defined in Section 3.7 for each station, were 43–51% of the nights at the coastal stations but only 17% at Forcarei, where the humidity is often high at night.

**Table 2.** Overview of the nightly sky brightness at each station in the three winters (nightly medians of the dark readings between 21:00 and 04:00 UTC, in mag/arcsec²). Clear night: relative humidity ≤ 90% and no rain at the same station.

| Station | Nights | Readings | Median [P25, P75] | P5–P95 | Min–max | SD | Median, clear nights | Clear nights | Nights with rain |
|---|---|---|---|---|---|---|---|---|---|
| Porto de Vigo | 361 | 11 484 | 17.31 [16.08, 18.39] | 15.35–18.78 | 14.47–18.98 | 1.22 | 18.29 | 51% | 37% |
| Illas Cíes | 373 | 11 867 | 20.95 [20.59, 21.20] | 19.97–21.60 | 19.13–22.86 | 0.52 | 21.01 | 43% | 39% |
| Illa de Ons | 369 | 11 769 | 20.86 [20.48, 21.02] | 19.83–21.20 | 19.21–21.66 | 0.44 | 20.93 | 46% | 41% |
| Forcarei | 369 | 11 778 | 21.20 [20.95, 21.44] | 20.64–21.65 | 20.23–21.83 | 0.32 | 21.49 | 17% | 57% |

![Figure 3. Overview of the measurements. (a) Distribution of the nightly median brightness at each station; coloured dots are clear nights and grey dots are the other nights. (b) Monthly median of the nightly medians in the three winters, for months with at least five nights; shaded bands show the Christmas lighting campaigns. Smaller magnitudes (top) mean a brighter sky.](../../results/figures/descriptive.png){width=100%}

## 2.4 Lighting schedules

No measurements of the real switching times of the lights were available from the City Council. Therefore, we used the schedules announced by the City Council in the local press (Table 3). In all campaigns the lights were switched on at 18:00 local time. From Sunday to Wednesday they were switched off around midnight, and from Thursday to Saturday, on public holidays and on the days before them, they were switched off later. On some nights around Christmas Day and New Year the lights stayed on all night.

**Table 3.** Christmas lighting schedules of Vigo (local time; UTC + 1 h). All campaigns switched on at 18:00.

| Winter | Campaign | Switch-off, Sun–Wed | Switch-off, Thu–Sat, holidays and eves | All night |
|---|---|---|---|---|
| 2023–24 | 24 Nov – 14 Jan | 00:30 | 02:00 | 23–25 and 30–31 Dec; 1, 5 and 6 Jan |
| 2024–25 | 16 Nov – 12 Jan | 00:00 | 02:00 | Same nights |
| 2025–26 | 15 Nov – 11 Jan | 01:00 | 04:00 | Same nights |

For 2023–24 two newspapers gave different times (00:30 and 02:00, or 01:00 and 04:00). We adopted the first version, and the change-point scan described in Section 3.4 supports this choice. The schedules of the three winters are therefore announced times and not measured ones, and for this reason they are marked in the graph as not verified.

## 2.5 Knowledge graph

Figure 4 summarises the workflow of the study, from the open data to the results. All inputs of the analysis are nodes of an RDF graph. Each SQM reading is a `sosa:Observation` made by a `sosa:Sensor`, and each sensor has a GeoSPARQL point geometry. Each reading also carries the altitudes of the Sun and the Moon, together with two flags for astronomical night and for the Moon above the horizon. In the same way, each lighting night is an event that belongs to a campaign. Its switch-on and switch-off times are `time:Instant` nodes in UTC, which form a `time:ProperInterval`.

![Figure 4. Workflow of the study. Open data are converted into an RDF knowledge graph (SOSA/SSN observations, OWL-Time lighting nights and GeoSPARQL places), stored in a triplestore and queried with SPARQL. The query results feed the statistical study, which produces the effects, the map and the distances.](../../docs/figures/workflow.png){width=85%}

The places of the study are also part of the graph. Porta do Sol is a point linked to OpenStreetMap and Wikidata, and the municipal area of Vigo is a polygon built from the official boundary lines of the Spanish National Geographic Institute (IGN). Consequently, the map in Figure 2 and the distances in Table 1 are produced from the graph with the same method that was described in the previous thesis.[@Tilve2025TFM]

In addition, the graph contains the places of the main elements of the Christmas lighting (Figure 5). These are the main tree in Porta do Sol, a large gift box, the decorations of Rúa Policarpo Sanz, a Ferris wheel, a large bauble and the public square of the Vialia shopping centre. They are stored as points, a line and a polygon, whose geometries were taken from OpenStreetMap, and each one has its ground altitude from the Copernicus EU-DEM elevation model. As a result, the graph shows that the elements stand between 18 and 64 m above sea level and between 0.5 and 1.5 km from the SQM of Porto de Vigo, which is on the quay at 7 m.

![Figure 5. Places with Christmas lighting in Vigo and the SQM of Porto de Vigo, drawn from the knowledge graph. Left: municipal area of Vigo with the zoom window. Right: city centre with the main elements of the installation and their ground altitudes. Geometries: © OpenStreetMap contributors; altitudes: Copernicus EU-DEM (AWS Terrain Tiles); boundary: IGN/CNIG.](../../results/figures/map_lighting_places.png){width=100%}

The analysis tables are the results of four SPARQL queries over the complete graph. These queries return the lighting schedule, the campaigns, the dark-sky readings and the weather data. As a result, a change in the schedule, for example the alternative 2023–24 times, only needs a change in the graph and not in the code. The graph extends the earlier work of the thesis, where the flag for astronomical night actually corresponded to civil twilight (Sun at −6°). In this study the flag was recalculated with the correct limit of −18°.

# 3. Methods

The complete specification of the models and the code are available in the public repository of the study (see Data availability). This section summarises the main equations and the decisions taken in the analysis.

## 3.1 Photometry

The SQM measures the zenith radiance as a surface brightness *m*, in mag/arcsec². A larger value means a darker sky. The relative radiance is

$$F = 10^{-0.4\,m}. \tag{1}$$

Suppose that the sky becomes darker by $\tau$ magnitudes at the moment of the switch-off. Then the ratio of radiances is $F_\text{off}/F_\text{on} = 10^{-0.4\tau}$, and the fraction of the zenith radiance produced by the lights is

$$f = 1 - 10^{-0.4\,\tau}. \tag{2}$$

For example, a darkening of $\tau = 0.25$ mag corresponds to $f = 21\%$. Since equation (2) is monotonic, the confidence limits of *f* are obtained from the confidence limits of $\tau$.

It must be noted that a difference in magnitudes is a ratio of radiances. Therefore, the same step $\tau$ gives the same fraction *f* at any level of sky brightness, but the absolute amount of light depends on that level. For this reason, we also converted the levels to luminance with the usual relation $L = 10.8 \times 10^{4} \times 10^{-0.4\,m}$ cd/m². The luminance added by the lights is then $L_\text{off}\,(10^{0.4\tau} - 1)$, where $L_\text{off}$ is the luminance of the sky without the lights.

## 3.2 Step at the switch-off

For each station *s* we analysed either its own magnitude or its difference with a reference station *r*:

$$y_n(t) = m_s(t) \qquad \text{or} \qquad y_n(t) = m_s(t) - m_r(t). \tag{3}$$

The difference removes the changes that are common to both stations, such as the natural sky brightness and large-scale changes in transparency. Next, for night *n* with a scheduled switch-off time $T_n$, we calculated the step

$$\Delta_n = \operatorname{median}\{y_n(t): T_n < t \le T_n + w\} - \operatorname{median}\{y_n(t): T_n - w \le t < T_n\}, \tag{4}$$

with a half-window *w* = 90 min. We required at least four readings on each side of the switch-off. The median makes the step robust against isolated values, such as a passing cloud. A positive step means that the sky becomes darker after the switch-off.

## 3.3 Control nights and difference-in-differences

The brightness of the sky also changes during the night without Christmas lights, for example because of changes in traffic or in other lighting. For this reason, we calculated the same step on control nights. These are nights without Christmas lights, of the same type of weekday, in the four weeks before and the four weeks after each campaign. For control nights the step is calculated at the most frequent switch-off time of that winter, in UTC. The effect of the lights is then the difference-in-differences

$$\hat{\tau} = \frac{1}{N_L}\sum_{n \in L}\Delta_n - \frac{1}{N_C}\sum_{n \in C}\Delta_n, \tag{5}$$

where *L* is the set of lighting nights and *C* is the set of control nights. The unit of analysis is the night and not the 10-minute reading. This choice avoids the serial correlation of the readings, which can make simple tests too optimistic.[@Roth2023Trending]

## 3.4 Statistical inference

We used four complementary methods to test the statistical significance of the effect. First, a permutation test exchanged the labels "lighting" and "control" between nights inside each winter, with 10 000 permutations. The one-sided p-value is $p = (1 + \#\{\tau^\ast \ge \hat{\tau}\})/(B + 1)$, where $B$ is the number of permutations. In other words, the p-value is the probability of obtaining an effect as large as the observed one only by chance, if the lights had no effect. The test is one-sided because the hypothesis is a darkening of the sky at the switch-off and not any kind of change. For this reason, a small p-value, for example below 0.05, means that the darkening is unlikely to be a random result. On the other hand, a large p-value does not prove that the lights have no effect, because a small sample may not detect it. Second, we obtained 95% confidence intervals with a percentile bootstrap, which resampled nights inside each combination of winter and group.

Third, we repeated the calculation at false switch-off times, 120 to 180 min before or after the real time. At these placebo times the lights do not change, so their results show the natural variability of the step. In addition, because the schedules were not verified, we carried out a change-point scan. In this scan the estimate was calculated for all offsets between −120 and +120 min in steps of 10 min, and the family-wise p-value was obtained from the permutation distribution of the maximum of all offsets.

Fourth, clouds increase urban skyglow strongly,[@Kyba2011Clouds; @Shah2025Clouds; @Robles2026Multiband] but cloud cover is not measured at the stations. Consequently, we used relative humidity, dew-point depression and precipitation during the window as proxies, in the regression

$$\Delta_n = \alpha + \tau L_n + \gamma_{\text{winter}(n)} + \boldsymbol\beta^\top \mathbf{x}_n + \varepsilon_n, \tag{6}$$

where $L_n = 1$ for lighting nights, $\gamma$ is a fixed effect for each winter and $\mathbf{x}_n$ contains the weather variables. In this regression the standard errors are robust to heteroscedasticity (HC3 estimator). We also estimated the minimum detectable effect for a one-sided test with $\alpha = 0.05$ and a power of 0.8, which is about 2.49 times the standard error.

## 3.5 Exploratory and confirmatory winters

The hypothesis and the parameters were fixed before the analysis of the last winter. The primary hypothesis is a darkening at the Sunday–Wednesday switch-off for the series Porto de Vigo minus Forcarei. We used the winters 2023–24 and 2024–25 to develop the method, and therefore we call them exploratory. Next, the winter 2025–26 was analysed with the same parameters, without any change, and we call it confirmatory. The Thursday–Saturday switch-offs and the station of the Illas Cíes are treated as secondary analyses.

## 3.6 Effect of rain

Because the effect of clouds was expected to be important, we divided the nights into wet and dry nights. A night is wet if there was rain at the port during the analysis window. We then estimated the interaction between the lights and the rain with the regression

$$\Delta_n = \alpha + \tau_\text{dry} L_n + \kappa R_n + \phi\,L_n R_n + \gamma_{\text{winter}(n)} + \varepsilon_n, \tag{7}$$

where $R_n = 1$ for wet nights. In this model $\phi$ measures how much larger the effect is on wet nights. It must be noted that this division was not part of the pre-specified plan. For this reason, the effect of rain is an exploratory result.

## 3.7 Assessment of each winter and joint assessment

First, we applied the step estimator to each winter separately, which gives an estimate $\hat{\tau}_s$ and a bootstrap standard error for each winter *s*. In addition, we used a second estimator based on levels instead of steps. This estimator removes the evolution of the sky of Vigo outside the Christmas period. For winter *s*, let $T^\ast_s$ be the most frequent Sunday–Wednesday switch-off time. The level of night *n* is the median brightness in the 90 minutes before $T^\ast_s$. Using only clear nights (relative humidity ≤ 90% and no rain), we defined

$$B_s = \operatorname{median}\{\ell_n : \text{nights without lights, 1 Sep – 28 Feb}\}, \qquad A_s = \operatorname{median}\{\ell_n : \text{lighting nights}\}, \tag{8}$$

and the effect of the lights in that winter is $\delta_s = B_s - A_s$. A positive value means that the sky with lights is brighter than the background of the same winter. Because $B_s$ is calculated again every winter, any change in the background of the city is removed. Such changes could come from new street lighting, the activity of the port or the ageing of the sensor. We also estimated the trend of the background over the three winters as a linear slope, in mag per year.

Finally, we combined the estimates of the three winters to obtain a joint assessment. The fixed-effect estimate is the weighted mean $\hat{\theta}_\text{FE} = \sum_s w_s \hat{\theta}_s / \sum_s w_s$, with $w_s = 1/\mathrm{SE}_s^{2}$. However, the effect may be different in each winter, because the installation and the weather change. For this reason, we also used a random-effects model with the method-of-moments estimator of the between-winter variance,[@Borenstein2024Avoiding] which adds a between-winter variance $\hat{\sigma}^2_\text{b}$ to each weight. We measured the heterogeneity with Cochran's *Q* and with $I^2 = \max\{0, (Q - k + 1)/Q\}$, where *k* is the number of winters.[@Borenstein2024Avoiding]

# 4. Results

## 4.1 Effect of the switch-off at the Port of Vigo

Table 4 shows the effect of the Sunday–Wednesday switch-off at the port. In the two exploratory winters the sky became darker by 0.60 mag/arcsec² (95% CI 0.21–1.00; p = 0.002) at the switch-off, compared with the same clock time on control nights. Consequently, the Christmas lights produced about 43% of the zenith radiance at the port. The result was very similar with Illa de Ons as reference and without any reference. In addition, it remained after the adjustment for weather, with an estimate of 0.76 ± 0.24 mag.

**Table 4.** Effect of the Sunday–Wednesday switch-off at Porto de Vigo. $\tau$ in mag/arcsec²; *f* = fraction of the zenith radiance produced by the lights; *p* = one-sided permutation p-value; L/C = number of lighting and control nights.

| Series | Winters | L/C | $\tau$ [95% CI] | *f* [95% CI] | *p* | $\tau$ adjusted for weather |
|---|---|---|---|---|---|---|
| Porto de Vigo − Forcarei | 2023–25 (exploratory) | 22/27 | **0.60** [0.21, 1.00] | 43% [17, 60] | 0.002 | 0.76 ± 0.24 |
| Porto de Vigo − Forcarei | 2025–26 (confirmatory) | 15/15 | −0.08 [−0.47, 0.36] | – | 0.64 | −0.01 ± 0.26 |
| Porto de Vigo − Forcarei | All three | 37/42 | 0.34 [0.04, 0.64] | 27% [4, 44] | 0.013 | 0.36 ± 0.18 |
| Porto de Vigo alone | 2023–25 | 23/28 | 0.55 [0.16, 0.93] | 40% [14, 57] | 0.002 | 0.69 ± 0.23 |
| Porto de Vigo alone | 2025–26 | 15/15 | 0.04 [−0.36, 0.45] | 4% | 0.43 | 0.10 ± 0.25 |
| Porto de Vigo − Ons | 2023–25 | 23/28 | 0.54 [0.12, 0.99] | 39% [10, 60] | 0.004 | 0.68 ± 0.26 |
| Porto de Vigo − Ons | 2025–26 | 15/15 | −0.20 [−0.71, 0.29] | – | 0.77 | −0.17 ± 0.31 |

The exploratory estimate is between 3.7 and 5.7 standard deviations above the placebo results. This confirms that the step is not a normal change of the sky during the night. Furthermore, the change-point scan has its maximum exactly at the scheduled time (offset 0; family-wise p = 0.012). The darkening starts about one hour earlier, so the lights were probably switched off gradually or a few minutes early. Figure 6 shows the mean evolution of the sky around the switch-off on lighting nights and on control nights.

![Figure 6. Change in sky brightness (Porto de Vigo − Forcarei) around the scheduled Sunday–Wednesday switch-off, for lighting nights and control nights in the three winters. Positive values mean a darker sky. Shaded areas show the 95% bootstrap interval of the mean.](../../results/figures/event_time_porto_vigo-forcarei_weekday.png){width=85%}

However, the effect did not appear again in the confirmatory winter 2025–26. The estimate was close to zero with every reference, and the scan did not find a step at any offset between −120 and +120 min (family-wise p = 0.97). The confirmatory interval only just excludes the exploratory estimate (upper limit 0.36 compared with 0.60). In addition, with 15 lighting and 15 control nights the minimum detectable effect is about 0.5 mag, so this winter had limited statistical power. The late switch-offs from Thursday to Saturday (02:00 or 04:00) showed no effect in any winter, with an estimate of −0.06 mag (95% CI −0.36 to 0.25) for the three winters.

## 4.2 Background brightness at the port

On clear nights the background brightness at the port was stable over the three winters. The median difference between Porto de Vigo and Forcarei on clear nights was −3.0 to −3.1 mag in every winter, and the moving median at Porto de Vigo stayed between 18.1 and 18.5 mag/arcsec² (Figure 7). In contrast, the variation from night to night at Porto de Vigo was very large, from 14.5 to 19 mag/arcsec². This variation comes from cloudy and rainy nights, when low clouds reflect the light of the city and the port back to the sensor.[@Kyba2011Clouds; @Bara2015Zernike] For example, the ten brightest nights at Porto de Vigo in 2025–26 were all wet or very humid nights.

![Figure 7. Nightly median brightness of dark, moonless readings (21:00–04:00 UTC) at Porto de Vigo, one column for each winter. Top: all nights; clear nights in blue and nights with cloud, high humidity or rain in grey; the black line is the 15-night median of the clear nights. Bottom: difference Porto de Vigo − Forcarei on clear nights, with the median of each winter. Clear night: relative humidity ≤ 90% and no rain at Forcarei. Shaded bands: Christmas lighting campaigns.](../../results/figures/levels_by_winter.png){width=100%}

The reference stations do not show this amplification by clouds, so the difference between stations removes only part of the effect of weather. Moreover, the weather was not balanced between lighting and control nights in 2025–26. In that winter 67% of the control nights had rain at Porto de Vigo, compared with 32% of the lighting nights. In the previous winters the proportions were similar in both groups (45% and 47% in 2023–24; 26% and 23% in 2024–25). For this reason, simple comparisons of levels between lighting and control nights depend mainly on the weather, and we did not use them for inference.

## 4.3 Illas Cíes

No effect was found on the Illas Cíes in any winter or with any reference. For the three winters together the estimate for Cíes minus Forcarei was 0.05 mag (95% CI −0.10 to 0.21; p = 0.33). Considering the upper limits of the intervals, the Christmas lights produce at most 13–18% of the zenith radiance on the islands, depending on the reference. Since the sky of the Cíes is about 4 mag darker than the sky of the port, this limit is at most about 1% of the radiance removed at the port by the switch-off. This result agrees with the fast decrease of skyglow with distance from the source.[@Bara2023Modeling; @Kocifaj2025Generalizing]

## 4.4 Comparison of the two islands: Illas Cíes and Illa de Ons

The Illas Cíes and Illa de Ons are at the mouths of two neighbouring rías (bays), 15.2 and 23.6 km from Porta do Sol. Therefore, the difference between both islands removes most of the effects of the marine weather, and it shows any extra light that reaches the Cíes from Vigo. With this pair the switch-off step was close to zero in every winter (Table 5). The pooled estimate was 0.04 mag (95% CI −0.10 to 0.18), and the three winters were consistent with each other (*I*² = 0%). In addition, the change-point scan did not find any step between −120 and +120 min (family-wise p ≥ 0.76), and there was no interaction with rain (p = 0.54).

**Table 5.** Effect of the Sunday–Wednesday switch-off at the Illas Cíes relative to Illa de Ons (mag/arcsec²; 95% CI; lighting/control nights). The step is the difference-in-differences at the switch-off; the level is the clear-night level compared with the background of the same winter.

| Winter | Step, all nights | Step, dry nights | Step, wet nights | Level − background (clear nights) |
|---|---|---|---|---|
| 2023–24 | −0.07 [−0.55, 0.31] (13/13) | 0.08 [−0.25, 0.42] | −0.14 [−0.90, 0.39] | −0.06 [−0.12, 0.02] |
| 2024–25 | 0.09 [−0.08, 0.25] (10/15) | 0.16 [0.04, 0.30] | −0.07 [−0.50, 0.32] | 0.02 [−0.05, 0.08] |
| 2025–26 | −0.09 [−0.42, 0.20] (15/15) | −0.06 [−0.47, 0.28] | −0.07 [−0.54, 0.41] | 0.06 [−0.03, 0.25] |
| Pooled (random effects) | 0.04 [−0.10, 0.18] | 0.13 [0.01, 0.25] | −0.08 [−0.37, 0.20] | −0.01 [−0.07, 0.05] |

On dry nights the pooled step was small but positive (0.13 mag, p = 0.015). However, this result comes from one of many comparisons, and it is not confirmed by the scan or by the analyses with Forcarei. For this reason, we do not consider it as evidence of an effect. The clear-night levels show that, during the campaigns, the Cíes were on average 0.06 mag brighter relative to Ons than outside them (median difference 0.065 mag inside, n = 44, and 0.127 mag outside, n = 93). Nevertheless, the difference between both islands also changed by +0.14 ± 0.04 mag per year over the three winters, which suggests the ageing of one of the sensors.[@Fiorentin2022Trends] Consequently, simple comparisons of levels between the islands are not reliable, while the step at the switch-off is not affected by a slow drift. In summary, the comparison of the two islands confirms that the Christmas lights of Vigo do not produce a measurable change in the zenith sky of the Illas Cíes.

## 4.5 Sensitivity analyses and the effect of rain

The exploratory result at the port does not depend on the width of the window. With half-windows of 60, 90 and 120 min the estimates were 0.50, 0.60 and 0.55 mag, respectively, and all p-values were 0.003 or lower. On the other hand, the result depends strongly on the weather (Table 6). On wet nights the step was about 1.1 mag, so the lights produced about 65% of the zenith radiance. On dry nights, in contrast, the step was only 0.15–0.20 mag and it was not significant.

In absolute terms, the difference between both types of night is even larger. On dry nights without lights the median level at Porto de Vigo was 18.3 mag/arcsec² (about 5 mcd/m²), so a step of 0.15–0.20 mag corresponds to about 1 mcd/m² or less. On wet nights without lights the median level was 16.3 mag/arcsec² (about 32 mcd/m²), and a step of 1.1 mag corresponds to about 60 mcd/m². Consequently, on a rainy night the lights add more than 50 times more luminance to the zenith sky than on a dry night. These absolute values are only approximate, because the level changes a lot from one night to another.

**Table 6.** Effect of the Sunday–Wednesday switch-off at Porto de Vigo on dry and wet nights (90-min half-window; $\tau$ in mag/arcsec²; L/C = lighting/control nights).

| Series | Winters | Dry nights: $\tau$ [95% CI] (L/C) | Wet nights: $\tau$ [95% CI] (L/C) | Interaction *p* |
|---|---|---|---|---|
| Porto de Vigo | 2023–25 | 0.13 [−0.34, 0.59] (15/16) | **1.14** [0.71, 1.61] (8/12) | 0.004 |
| Porto de Vigo | 2025–26 | −0.01 [−0.57, 0.50] (11/7) | 0.27 [−0.35, 1.16] (4/8) | 0.65 |
| Porto de Vigo | All | 0.05 [−0.31, 0.39] (26/23) | **0.81** [0.45, 1.20] (12/20) | 0.012 |
| Porto de Vigo − Forcarei | 2023–25 | 0.18 [−0.30, 0.67] (15/15) | **1.16** [0.65, 1.66] (7/12) | 0.010 |
| Porto de Vigo − Forcarei | 2025–26 | −0.14 [−0.58, 0.30] (11/7) | 0.18 [−0.63, 1.35] (4/8) | 0.66 |
| Porto de Vigo − Forcarei | All | 0.03 [−0.30, 0.37] (26/22) | **0.78** [0.31, 1.29] (11/20) | 0.032 |

The interaction between lights and rain was significant in the exploratory winters (p = 0.004 for Porto de Vigo alone and p = 0.010 for Porto de Vigo − Forcarei). It was also significant for the three winters together (p = 0.012 and p = 0.032). In 2025–26 the estimate for wet nights was also positive (0.18–0.27 mag), but it was based on only four wet lighting nights. As expected, the Illas Cíes showed no effect and no interaction in any analysis.

## 4.6 Assessment of each winter and joint assessment

Table 7 and Figure 8 show the results for each winter and for the three winters together. With the step estimator the effect was clear in 2023–24 (p = 0.006), borderline in 2024–25 (p = 0.07) and absent in 2025–26. In the winters with enough wet lighting nights, the effect on wet nights was large, for example 1.39 mag in 2023–24. On dry nights, however, the effect was small in every winter (0.1–0.2 mag).

**Table 7.** Effect of the lights at Porto de Vigo for each winter and pooled (mag/arcsec²; 95% CI; lighting/control nights in brackets). Step = difference-in-differences at the Sunday–Wednesday switch-off (Porto de Vigo − Forcarei). Level − background = clear-night level before the switch-off time compared with the clear-night background of the same winter (Porto de Vigo alone).

| | Step, all nights | Step, wet nights | Step, dry nights | Level − background (clear nights) |
|---|---|---|---|---|
| 2023–24 | **0.77** [0.25, 1.31] (13/12) | **1.39** [0.72, 2.08] (6/6) | 0.17 [−0.39, 0.76] | −0.24 [−2.13, 0.75] (11/7) |
| 2024–25 | 0.52 [−0.12, 1.21] (9/15) | – (1 wet lighting night) | 0.22 [−0.51, 0.96] | 0.68 [−0.15, 1.33] (22/7) |
| 2025–26 | −0.08 [−0.48, 0.36] (15/15) | 0.18 [−0.63, 1.33] (4/8) | −0.14 [−0.58, 0.29] | **0.70** [0.10, 1.89] (16/8) |
| Pooled, fixed effect | **0.30** [0.01, 0.59] | **1.02** [0.45, 1.58] | 0.02 [−0.30, 0.34] | **0.54** [0.01, 1.07] |
| Pooled, random effects | 0.38 [−0.18, 0.93] | 0.85 [−0.33, 2.02] | 0.02 [−0.30, 0.34] | **0.54** [0.01, 1.07] |
| Heterogeneity | *Q* p = 0.037; *I*² = 70% | *Q* p = 0.052; *I*² = 73% | *I*² = 0% | *I*² = 0% |

The clear-night background of Vigo outside Christmas showed no trend over the three winters. The slope at Porto de Vigo was +0.10 ± 0.21 mag per year (p = 0.65), and relative to Forcarei it was +0.10 ± 0.19 mag per year. Therefore, the differences between winters cannot be explained by a change in the general lighting of the city. After the subtraction of the background of each winter, the lights made the clear-night sky at the port brighter by 0.54 mag (95% CI 0.01–1.07; *f* ≈ 39%), with no heterogeneity between winters. Relative to Forcarei, the pooled level effect was 0.25 mag (95% CI −0.14 to 0.64). However, each winter has only seven or eight clear lighting nights, so these estimates have wide intervals.

![Figure 8. Effect of the Christmas lights for each winter and pooled: Porto de Vigo − Forcarei (left), Illas Cíes − Forcarei (centre) and Illas Cíes − Illa de Ons (right). Circles: step at the switch-off with 95% bootstrap intervals. Squares: clear-night level minus the background of the same winter. Diamonds: pooled random-effects estimate.](../../results/figures/season_effects.png){width=95%}

The two estimators answer slightly different questions about the effect of the lights. The step measures what disappears at the moment of the switch-off, while the level measures how much brighter the lighting nights are than the background of the same winter. In fact, they do not agree winter by winter, because the step decreases over time and the level effect increases. Nevertheless, both estimators give a positive contribution of the lights at the port when the winters are pooled, of the order of 0.3–0.5 mag (25–40% of the zenith radiance). Since the step is heterogeneous between winters (*I*² = 70%), we consider the random-effects estimate of 0.38 mag (95% CI −0.18 to 0.93) as the most honest summary for this estimator. At the Illas Cíes all estimators and winters were null (pooled step 0.07 mag, 95% CI −0.08 to 0.23).

# 5. Discussion

## 5.1 Size of the effect

In the exploratory winters the Christmas lights produced about 40% of the zenith radiance at the port. This value is of the same order as the 36% increase in clear-sky brightness reported for Funchal with the lights on.[@Czaplicka2026Funchal] In addition, it agrees with the increases of 20–50% in night-time radiance observed from space during the holidays.[@Roman2015Holidays] It must be remembered that the sensor is in the city centre, only 0.46 km from Porta do Sol and even closer to some decorated streets. For this reason, our result describes the near-field contribution of the installation, and it should not be read as the effect on the skyglow of the whole city.

## 5.2 The role of clouds

The effect at the port appears mainly on cloudy and rainy nights. On wet nights the lights produced about 65% of the zenith radiance, while on dry nights their effect could not be distinguished from zero. This pattern agrees with the amplification of skyglow by clouds, which has been measured in SQM networks and modelled for all cloud distributions.[@Kyba2011Clouds; @Shah2025Clouds; @Robles2026Multiband; @Kocifaj2025Allsky] In addition, all-sky measurements in a light-polluted city showed that cloud cover acts in a multiplicative way and changes the angular structure of the sky brightness.[@Bara2015Zernike] Under a low and continuous cloud layer, the light emitted upwards by the decorations is scattered back towards a sensor a few hundred metres away. Under a clear sky, on the other hand, a zenith-pointing SQM receives little of the horizontal and downward light of the installation.

Consequently, festive lighting has its largest effect on sky brightness exactly when clouds already increase all urban light. This point is important in a rainy Atlantic city such as Vigo, where many winter nights are overcast. However, the division by rain was not part of the pre-specified plan. Therefore, it must be confirmed with an independent campaign before it can be considered a firm result.

## 5.3 Why the effect was not repeated in 2025–26

We considered four possible explanations for the null result of 2025–26. First, the announced switch-off time of 01:00 may not have been applied. Nevertheless, the scan over ±120 min did not find any step, so a simple change of the time is not a likely explanation. Second, the decoration near the sensor may have been reduced or changed. The 2025–26 campaign included 1161 arches, 2883 motifs and 2667 decorated trees, but the layout near the port has not been checked yet.

Third, the weather may explain part of the difference between the winters. Since the effect appears mainly on wet nights, a winter with only four wet lighting nights and 67% of wet control nights has little power to detect it. In fact, the estimate for wet nights in 2025–26 was positive, although it was imprecise. Fourth, a change in the instrument could also produce this result. However, the clear-sky background at Porto de Vigo shows no drift and no step, which argues against this explanation. Such drifts are a known problem of ageing SQM devices.[@Fiorentin2022Trends] As a result, the data of the city about the real switching times and the maintenance records of MeteoGalicia are necessary to separate these causes.

## 5.4 Limitations

The most important limitation is the lack of measured switching times, because all the schedules come from press announcements. In addition, cloud cover is not measured at the stations, so we used humidity and precipitation as proxies. The difference between stations and the adjustment for humidity and rain did not change the conclusions, but a cloud product from a ceilometer or from satellite data would make them stronger. Furthermore, the spectral response of the SQM is different from the human eye and from the astronomical V band, and this difference has grown with the transition to LED lighting.[@Labrousse2025Quantifying] Therefore, the size of the effect of white LED decorations in SQM magnitudes may differ from a visual estimate. Finally, the number of nights per winter is small, so the estimates for single winters are imprecise.

## 5.5 Other possible designs

Several other designs could be used to estimate the effect of the lights, but each of them has a weak point with these data. The simplest one is a comparison of the levels with and without lights, for example the months of the campaign against the other months. However, Figure 3b and Section 4.2 show that the level at the port depends mainly on clouds and rain, which are more frequent in the months of the campaign. Consequently, such a comparison would mix the effect of the lights with the effect of the weather.

A second option is to study only the change at the switch-off on lighting nights, which is a regression discontinuity in time. This design removes the slow changes of the weather, because it compares readings taken less than two hours apart. Nevertheless, the sky may also change at the same clock time for other reasons, for example because the traffic decreases or other lights are switched off around midnight. For this reason, we added the control nights, and the result is the difference-in-differences of Section 3.3.

Other designs are more suitable for different situations. Synthetic control methods and Bayesian structural time series build the counterfactual from many series without the intervention, and they are designed for a single intervention. In contrast, this study has only three reference stations, while the intervention is repeated every night. In the same way, a regression model of all the 10-minute readings could include the weather and the time of night, but the readings are strongly correlated in time and the model would need more assumptions. Therefore, we used regression only to adjust the nightly steps for the weather (Section 3.4).

Finally, unsupervised methods such as clustering could group the nights by the shape of their brightness curve. These methods are useful to explore the data, and they would probably separate clear nights from overcast nights. However, clustering does not compare each night with a counterfactual, and it does not give a measure of uncertainty for the effect of the lights. As a result, it can complement the analysis, for example to define types of night before the difference-in-differences, but it cannot replace it. The division into wet and dry nights in Section 3.6 is a simple example of this approach.

In summary, the difference-in-differences is the most suitable design for this problem, because the switch-off time is known, the experiment is repeated on many nights and the control nights remove the usual change of the sky at the same clock time. Its main assumption is that, without the lights, the lighting nights would change like the control nights. For this reason, the placebo times and the change-point scan were used to check this assumption.

## 5.6 Value of the knowledge graph

The main value of the knowledge graph is that it brings together data of very different origin in one structure. In this study the graph joins the SQM and weather observations of MeteoGalicia, the lighting schedules published in the local press, the official municipal boundaries of the IGN and the position of Porta do Sol taken from OpenStreetMap and Wikidata. In addition, each reading carries the altitudes of the Sun and the Moon calculated for its sensor. Each source has its own format, time reference and level of reliability, but in the graph all of them are described with the same standard vocabularies (SOSA/SSN, OWL-Time and GeoSPARQL). As a result, observations, schedules and places can be related to each other directly, and the origin and reliability of each source are also recorded, for example with the flag that marks a schedule as not verified.

This order makes the use of the data fast and flexible. Consequently, a new question needs a new SPARQL query and not a new program. For example, the comparison between the Illas Cíes and Illa de Ons was added without any change in the way the data are stored, and the alternative 2023–24 schedule only requires a change in the graph. In the same way, the map and the distances of this study are produced from the same graph, and they can be exported to a GeoPackage for use in QGIS. Every number in this paper can therefore be reproduced from four SPARQL queries and the public data of MeteoGalicia. In our opinion, this approach is useful for other studies of light pollution, which usually combine sensor networks, schedules and places from different sources.

# 6. Conclusions

This study used the nightly switch-off of the Christmas lights of Vigo as a repeated natural experiment, with three winters of SQM data and a difference-in-differences design. The main conclusions are the following:

1. In 2023–24 and 2024–25 the Sunday–Wednesday switch-off made the zenith sky at the Port of Vigo darker by about 0.6 mag/arcsec². Therefore, the lights produced about 40% of the zenith radiance at the port. This result was consistent across references, window widths and placebo tests.
2. The effect was concentrated on rainy, overcast nights, with about 1.1 mag (65% of the radiance, or about 60 mcd/m²). On dry nights it was not detectable (about 1 mcd/m² or less), which agrees with the amplification of upward light by clouds.
3. The effect was not repeated in 2025–26, a winter analysed with methods fixed in advance. The background at the port was stable, so the sensor is not the obvious cause. An unverified schedule, changes in the installation and an unfavourable balance of weather remain as possible explanations.
4. The joint assessment of the three winters gives a positive but uncertain contribution of the lights at the port, of 0.38 mag with the step estimator (random effects) and 0.54 mag with the level estimator on clear nights.
5. No effect of the Christmas lights was detected on the Illas Cíes, either relative to Forcarei or relative to the neighbouring island of Ons. The lights produce at most 13–18% of the zenith radiance on the Cíes.

# Acknowledgements

The author thanks MeteoGalicia (Xunta de Galicia) for the open sky brightness and weather data, and Ricardo Lago for the photographs of Figure 1.

**Use of artificial intelligence.** Claude Opus 5.5 (Anthropic) was used to analyse the code, to translate the repository of knowledge graphs from Spanish into English, to format the bibliography, to improve the English text of the manuscript, and to build the graph of places with Christmas lighting and its map (Figure 5), including the search of the coordinates and altitudes in open sources. The author designed the study, checked all code, results and references, and is responsible for the content.

**Previous presentation.** The knowledge-graph framework used in this study was presented at the LPTMM 2026 conference in Ensenada (Baja California, Mexico) and online, with the title "A Contribution to Knowledge Representation and Data Exploitation in Light Pollution Research" (14 May 2026). That presentation described the semantic model, the integration of the data and a first case study of Christmas lighting in Vigo, and it was not published in conference proceedings. In that preliminary case study, about 50 000 readings were tagged as "lights on" or "lights off" with a SPARQL query, and the variation appeared larger on the Illas Cíes than in the city centre. However, that comparison used levels of brightness, a twilight limit of −6° and no control for weather. For this reason, its conclusion is not supported by the controlled design of the present article, which finds an effect at the port and no effect on the Illas Cíes. In contrast, the present article is new research based on that framework. In particular, the event-study design, the confirmatory analysis of the winter 2025–26, the analysis of weather, the assessment of each winter with the joint meta-analysis, and the map and distances obtained from the graph were not part of the conference presentation.

# Funding

This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.

# Declaration of conflicting interests

The Author declares that there is no conflict of interest.

# Ethics approval and consent

Not applicable.

# Data availability

The sky brightness and weather data are public and can be obtained from MeteoGalicia (https://www.meteogalicia.gal) for the stations and periods listed in Table 1. The code, the SPARQL queries, the knowledge graph without the raw observations and the results are available at https://github.com/victortilve/vigo-christmas-lights-skyglow and archived on Zenodo (version 1.0.0, https://doi.org/10.5281/zenodo.25291633). Map geometries: IGN/CNIG municipal boundaries (CC BY 4.0) and © OpenStreetMap contributors (ODbL).

# References
