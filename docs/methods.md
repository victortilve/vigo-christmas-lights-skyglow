# Methods and mathematical models

This document specifies every model used in the study. Code references point
to `analysis/models.py` and `pipeline/`. Parameters are pre-specified in
`config/analysis.yaml`.

## 1. From the knowledge graph to the analysis tables

All inputs are read from the RDF graph by SPARQL (`kg/queries/`):

| Query | Output | Role |
|---|---|---|
| `01_lighting_schedule.rq` | switch-on/off instant of every lighting night | defines the events |
| `02_campaigns.rq` | campaign start/end dates | defines the control nights |
| `03_sky_brightness_dark_night.rq` | SQM readings with Sun ≤ −18° and Moon below the horizon | outcome |
| `04_meteorology_night.rq` | humidity, precipitation, temperature, dew point… | covariates |

Each SQM reading is a `sosa:Observation` (SOSA/SSN, Janowicz et al. 2019; Haller et al. 2019)
annotated during serialisation (`pipeline/csv_to_rdf.py`) with the topocentric altitudes of the
Sun $h_\odot$ and Moon $h_☾$, computed with PyEphem for the sensor coordinates:

$$
\text{isAstronomicalNight} \iff h_\odot \le -18^\circ, \qquad
\text{isMoonAboveHorizon} \iff h_☾ > 0^\circ .
$$

Readings with the Moon above the horizon are **excluded, not modelled**: lunar
scattered light depends on aerosol load, humidity, altitude and geometry of each
site (Krisciunas & Schaefer 1991) and cannot be cancelled by differencing sites.

Each lighting night is an `event:Event` with an OWL-Time `time:ProperInterval` whose
ends are `time:Instant`s in UTC. The switch-off instant of night $n$ is denoted $T_n$.

## 2. Photometry

The SQM gives the zenith radiance as a surface brightness $m$ (mag arcsec⁻²; larger is darker).
The relative radiance is

$$ F = 10^{-0.4\,m}. $$

If the sky darkens by $\tau$ magnitudes when the lights go off, then
$F_\text{off}/F_\text{on} = 10^{-0.4\tau}$ and the **fraction of the lights-on zenith radiance
attributable to the lights** is

$$ f = 1 - 10^{-0.4\,\tau}. $$

(e.g. $\tau = 0.25$ mag ⇒ $f = 0.21$). Confidence limits for $f$ are obtained by applying the
same monotone transform to the limits for $\tau$.

## 3. Event-study estimator (primary analysis)

### 3.1 Analysed series
For a site $s$ and an optional reference site $r$,

$$ y_n(t) = m_s(t) \quad\text{or}\quad y_n(t) = m_s(t) - m_r(t), $$

where the difference removes signals common to both sites (natural sky, airglow, large-scale
transparency). Forcarei (50 km inland) is the primary reference; Illa de Ons is the alternative.
Campolongo is **not** a control (Pontevedra has its own Christmas lights).

### 3.2 Step at the switch-off
With half-window $w$ (90 min) and at least $k=4$ readings on each side,

$$
\Delta_n = \operatorname{median}\{ y_n(t) : T_n < t \le T_n + w \}
         - \operatorname{median}\{ y_n(t) : T_n - w \le t < T_n \}.
$$

The median makes $\Delta_n$ robust to isolated outliers (passing clouds, glitches).
A positive $\Delta_n$ means the sky gets darker after the switch-off.

### 3.3 Counterfactual nights and difference-in-differences
Skyglow evolves through the night even without Christmas lights (other curfews, traffic,
airglow). We therefore compute the same step on **control nights**: lights-free nights of the
same weekday class, up to 4 weeks before the campaign starts and 4 weeks after it ends, at the
modal UTC clock time of that season's switch-off. The effect is

$$
\hat\tau = \frac{1}{N_L}\sum_{n\in L}\Delta_n \;-\; \frac{1}{N_C}\sum_{n\in C}\Delta_n ,
$$

a difference-in-differences (before/after × lights/control). The night is the unit of analysis,
which avoids the serial correlation of the 10-min readings that inflates naïve tests
(Bertrand et al. 2004).

The primary hypothesis is pre-specified: **Porto de Vigo − Forcarei, Sun–Wed switch-off,
$H_1: \tau > 0$**. Thu–Sat switch-offs and Cíes are secondary.

### 3.4 Inference
* **Permutation test** (`permutation_test`): labels *lights/control* are permuted within season
  (stratified), $B = 10\,000$; one-sided $p = (1 + \#\{\tau^{*}\ge\hat\tau\})/(B+1)$ (Good 2005).
* **Bootstrap CI** (`bootstrap_ci`): nights are resampled with replacement within each
  (season × group) cell; 95 % percentile interval (Efron & Tibshirani 1993).
* **Placebo calibration** (`placebo_taus`): $\hat\tau$ is recomputed at fake instants
  $T_n + \delta$, $\delta \in \{-180,-150,-120,+120,+150\}$ min, where the lights do not change
  state. Their spread estimates the null variability that includes the natural night-time
  evolution of skyglow; we report $z = (\hat\tau - \bar\tau_\text{plc}) / s_\text{plc}$.
* **Change-point scan** (`scan`): because the schedule is theoretical and was never verified
  against telemetry, $\hat\tau(\delta)$ is computed for $\delta \in [-60, 60]$ min in 10-min
  steps. The family-wise p-value uses the max-T permutation distribution
  $\max_\delta \tau^{*}(\delta)$ (Westfall & Young 1993).
* **Minimum detectable effect** at one-sided $\alpha = 0.05$ and power 0.8:
  $\text{MDE} = (z_{0.95} + z_{0.80})\,\widehat{\text{SE}} \approx 2.49\,\widehat{\text{SE}}$.

### 3.5 Meteorological adjustment
Clouds amplify urban skyglow (Kyba et al. 2011; Jechow et al. 2017; Ściężor 2020) and are the
main confounder. Cloud cover is not measured at the sites, so humidity, dew-point depression and
precipitation in $[T_n - w, T_n + w]$ are used as proxies in

$$
\Delta_n = \alpha + \tau\,L_n + \gamma_{\text{season}(n)} + \boldsymbol\beta^\top \mathbf{x}_n + \varepsilon_n ,
$$

with $L_n = 1$ for lights nights, season fixed effects $\gamma$ and HC3 robust standard errors.
A clear-sky subset (RH ≤ 90 %, no precipitation) is reported as a sensitivity analysis.

### 3.6 Exploratory vs confirmatory seasons
2023–24 and 2024–25 were used to develop the method (exploratory). 2025–26 is analysed with the
frozen configuration (confirmatory). Any change to `config/analysis.yaml` after seeing 2025–26
is reported as a deviation. The current 2026–27 campaign can serve as a fully pre-registered
replication if the real switch-off times are obtained from the City Council.

## 3.7 Season-by-season and joint assessment (`analysis/seasons.py`)

**Per season.** The step estimator of §3.2–3.4 is applied to each season $s$ separately, giving
$\hat\tau_s$, its bootstrap standard error $\widehat{SE}_s$ and CI; also split by rain.

**Level estimator with background subtraction.** A second, independent estimate uses levels
instead of steps and removes the evolution of Vigo's sky outside Christmas. For season $s$, let
$T^{\ast}_s$ be the modal UTC clock time of the weekday switch-off and

$$ \ell_n = \operatorname{median}\{ y(t) : T^{\ast}_s - w \le t < T^{\ast}_s \} $$

the level of night $n$ just before switch-off time (Porto, or Porto − Forcarei). Using only
clear nights (site RH ≤ 90 %, no rain):

$$
B_s = \operatorname{median}\{\ell_n : n \text{ lights-free Sun–Wed night, 1 Sep–28 Feb of } s \},\qquad
A_s = \operatorname{median}\{\ell_n : n \text{ weekday lighting night of } s \},
$$

$$ \delta_s = B_s - A_s , $$

so $\delta_s>0$ means the sky is brighter with the lights on than Vigo's own background that
season. Because $B_s$ is re-estimated each season, any year-to-year change in the city's
background (new street lighting, port activity, sensor ageing) is subtracted. The background
trend across seasons is also reported as the slope of $\ell_n$ on time over all background
nights (mag yr⁻¹). CIs: bootstrap of nights within each group.

**Joint assessment.** The per-season estimates $\hat\theta_s$ ($\hat\tau_s$ or $\delta_s$)
are pooled by inverse-variance meta-analysis:

$$
\hat\theta_{FE} = \frac{\sum_s w_s\hat\theta_s}{\sum_s w_s},\quad w_s = \widehat{SE}_s^{-2};\qquad
Q = \sum_s w_s(\hat\theta_s-\hat\theta_{FE})^2,\quad I^2 = \max\left(0,\frac{Q-(k-1)}{Q}\right).
$$

The DerSimonian–Laird between-season variance
$\hat\tau^2_b = \max\{0, (Q-(k-1))/(\sum w_s - \sum w_s^2/\sum w_s)\}$ gives the
random-effects estimate with weights $(\widehat{SE}_s^2+\hat\tau^2_b)^{-1}$, which is the
headline joint result when seasons differ (installation, schedule and weather change each year).
With $k = 3$ seasons, $Q$ has little power; $I^2$ is reported descriptively.

## 4. Secondary site: Illas Cíes

The same estimator is applied to Cíes ($d = 15.2$ km). Two quantities are reported:
1. $\hat\tau_\text{Cíes}$ and $f_\text{Cíes}$ with CI (an upper bound if not significant);
2. the transferred radiance relative to Porto,
   $\rho = \dfrac{f_\text{Cíes}\,\bar F_\text{Cíes}}{f_\text{Porto}\,\bar F_\text{Porto}}$,
   where $\bar F$ is the median pre-switch-off radiance. This is compared with the order of
   magnitude expected from Walker's law, $\Delta F \propto d^{-2.5}$ (Walker 1977; Garstang 1986),
   bearing in mind that Porto is in the near field ($d \approx 0.5$ km from Porta do Sol) where the law does not
   apply, so the comparison is only indicative (Bará & Lima 2018).

## 5. Limitations accounted for in the design

| Threat | Handling |
|---|---|
| Moonlight | readings with Moon above horizon excluded |
| Twilight | Sun ≤ −18° computed from ephemerides (the TFM flag used −6°) |
| Clouds | site differencing, meteorological covariates, clear-sky subset; cloud cover unmeasured |
| Theoretical schedule | change-point scan with max-T correction; request telemetry |
| Other curfews at the same hour | control nights at the same clock time; placebo hours |
| Serial correlation | inference at night level (permutation/bootstrap of nights) |
| Garden of forking paths | pre-specified config; confirmatory season held out |
| SQM spectral response to LEDs | discussed (Sánchez de Miguel et al. 2017) |
