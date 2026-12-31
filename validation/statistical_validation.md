# Statistical Validation Report: Econometric Modeling, Robustness & Uncertainty Audit

**Audit Date:** October 10, 2026  
**Auditor:** Senior Econometrician & Sports Biomechanics Specialist  
**Repository Location:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Output Target:** `validation/statistical_validation.md`  
**Machine-Readable Companion:** `validation/validated_results.json`

---

## 1. Executive Summary & Verification of Published Numbers

Every headline statistic reported in the Candidate 2 pass-rush specification was reproduced from the source data (`data/pass_rusher_full_dataset.csv` and `data/player_play.csv`):

| Metric | Candidate 2 Primary Value | Computationally Reproduced? | Degrees of Freedom / Sample | Audit Verdict & Status |
| :--- | :---: | :---: | :---: | :--- |
| **EDGE Sample Size ($N$)** | **$N = 29$** | **Yes** ($N = 29$) | $N = 29$ athletes | Strict rookie regular season, $\ge 20$ opps, official 10-yd split. |
| **Baseline Model $R^2$** | **0.1505** | **Yes** (0.1505) | $\text{df}_{\text{resid}} = 25$ | Conventional scouting predictors (10-yd split, weight, pick). |
| **Baseline Adjusted $R^2$** | **0.0486** | **Yes** (0.0486) | — | Modest baseline fit. |
| **Augmented Model $R^2$** | **0.3383** | **Yes** (0.3383) | $\text{df}_{\text{resid}} = 24$ | Adding Combine Peak Bend ($a_{c,\max}$). |
| **Augmented Adjusted $R^2$** | **0.2280** | **Yes** (0.2280) | — | Substantial variance explained. |
| **Partial $F$-Statistic** | **$F = 6.81$** | **Yes** ($F = 6.8109$) | $F(1, 24)$ | Significant under homoskedastic OLS ($p = \mathbf{0.0154}$). |
| **Peak Bend OLS Coeff ($\beta_z$)** | **$+0.0114$** | **Yes** ($+0.0114$) | $\text{SE} = 0.0044$ | Standardized effect size ($t = +2.61, p = \mathbf{0.0154}$). |
| **Peak Bend HC3 Robust Coeff** | **$+0.0114$** | **Yes** ($+0.0114$) | $\text{SE} = 0.0054$ | Heteroskedasticity-robust HC3 ($t = +2.10, p = \mathbf{0.0465}$). |
| **Standard Binomial GLM OR** | **$\text{OR} = 1.268$** | **Yes** (1.268) | $\text{SE} = 0.0929$ | Unadjusted grouped-binomial ($z = +2.56, p = \mathbf{0.0106}$). |
| **Quasi-Binomial GLM OR** | **$\text{OR} = 1.268$** | **Yes** (1.268) | $\text{SE} = 0.1171$ | Overdispersion adjusted ($\phi = 1.589, t = +2.03, p_{t(24)} = \mathbf{0.0538}$). |
| **GLM Sandwich HC3 OR** | **$\text{OR} = 1.268$** | **Yes** (1.268) | $\text{SE} = 0.1389$ | Fully robust sandwich ($z = +1.71, p = \mathbf{0.0872}$). |
| **Athlete Bootstrap 95% CI** | **$[+0.0006, +0.0207]$** | **Yes** | 2,000 resamples | Strictly positive ($p = \mathbf{0.0400}$, 0% failure rate). |
| **Interior Linemen Peak Bend $p$** | $p = 0.371$ | **Yes** (0.371) | $N = 26$ | Non-significant on interior DL ($t = +0.91$). |
| **Position Interaction ($\text{EDGE}\times\text{Bend}$)** | $\beta = +0.0100$ | **Yes** ($+0.00995$) | $N = 55$ pooled | $t = +1.84, p = \mathbf{0.0722}$ (suggestive, not conclusive proof). |

---

## 2. Model Formulas, Specification, and Econometric Rationale

### 2.1 Model Specifications
For athlete $i$, all continuous predictors are standardized to zero mean and unit variance ($\mu = 0, \sigma = 1$):

**Baseline Model (Conventional Scouting & Pedigree):**
$$\text{Quick Pressure Rate}_i = \beta_0 + \beta_1 (\text{Split}_{z,i}) + \beta_2 (\text{Weight}_{z,i}) + \beta_3 (\text{DraftPick}_{z,i}) + \varepsilon_i$$

**Augmented Model (Adding 10 Hz Combine Peak Bend):**
$$\text{Quick Pressure Rate}_i = \beta_0 + \beta_1 (\text{Split}_{z,i}) + \beta_2 (\text{Weight}_{z,i}) + \beta_3 (\text{DraftPick}_{z,i}) + \beta_4 (\text{PeakBend}_{z,i}) + \varepsilon_i$$

### 2.2 Table of OLS Model Estimates ($N=29$)

| Predictor Variable | Baseline Model $\beta$ (SE) | $t$-stat ($p$-val) | Augmented Model $\beta$ (SE) | $t$-stat ($p$-val) | Standardized $\beta_z$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Intercept** | 0.0271 (0.004) | 6.18 ($p < 0.001$) | 0.0271 (0.004) | 6.86 ($p < 0.001$) | — |
| **10-Yard Split ($z$)** | -0.0050 (0.005) | -0.93 ($p = 0.360$) | -0.0039 (0.005) | -0.80 ($p = 0.434$) | -0.0039 |
| **Weight ($z$)** | -0.0043 (0.005) | -0.85 ($p = 0.405$) | -0.0007 (0.005) | -0.14 ($p = 0.890$) | -0.0007 |
| **Draft Pick ($z$)** | -0.0036 (0.005) | -0.75 ($p = 0.458$) | -0.0028 (0.004) | -0.66 ($p = 0.515$) | -0.0028 |
| **Combine Peak Bend ($z$)** | — | — | **+0.0114 (0.004)** | **+2.61 ($p = \mathbf{0.0154}$)** | **+0.0114** |
| **Model Fit ($R^2$)** | **0.1505** | — | **0.3383** | — | **+18.8% Absolute Gain** |
| **Adjusted $R^2$** | **0.0486** | — | **0.2280** | — | **+17.9% Absolute Gain** |
| **Nested Model Test** | — | — | **$F = 6.81$** | **$p = \mathbf{0.0154}$** | **Statistically Significant** |

---

## 3. Heteroskedasticity & HC3 Robust Covariance Audit

### 3.1 Econometric Origin of Heteroskedasticity
In unweighted player-level OLS, the dependent variable is an empirical proportion:
$$\text{Quick Pressure Rate}_i = \frac{y_i}{n_i}$$
where $y_i$ is quick pressures ($<2.5\text{s}$) and $n_i$ is total pass-rush opportunities excluding coverage drops.
Under binomial sampling, the residual variance of each athlete's observed rate is inversely proportional to their opportunity count:
$$\text{Var}(\varepsilon_i) \approx \frac{p_i(1 - p_i)}{n_i}$$
In our qualified cohort, opportunity counts range from **$n_{\min} = 25$** (Robert Beal) to **$n_{\max} = 461$** (Byron Young) and $447$ (Jared Verse). A rotational backup with 25 snaps has an inherent sampling variance **over 18 times larger** than an every-down starter with 460 snaps. Treating each athlete as having equal homoskedastic error variance violates classical Gauss-Markov assumptions.

### 3.2 Robust Covariance Comparison for Peak Bend ($\beta = +0.0114$)

| Covariance Estimator | Standard Error (SE) | $t$-statistic | $p$-value | 95% Confidence Interval | Methodological Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Classical OLS (Homoskedastic)** | 0.00438 | +2.610 | **$p = 0.0154$** | $[+0.00236, +0.02046]$ | Assumes equal residual variance $\sigma^2$ across all athletes. |
| **Huber-White (HC0)** | 0.00418 | +2.721 | **$p = 0.0119$** | $[+0.00275, +0.02000]$ | Unadjusted sandwich estimator; downward-biased in small samples ($N=29$). |
| **Hinkley (HC1)** | 0.00459 | +2.475 | **$p = 0.0208$** | $[+0.00189, +0.02085]$ | Multiplied by $\sqrt{N/(N-k)}$ degrees-of-freedom correction. |
| **MacKinnon-White (HC2)** | 0.00475 | +2.392 | **$p = 0.0249$** | $[+0.00156, +0.02118]$ | Scales squared residuals by $1/(1 - h_{ii})$ leverage factor. |
| **MacKinnon-White (HC3)** | **0.00542** | **+2.099** | **$p = \mathbf{0.0465}$** | **$[+0.00019, +0.02255]$** | **Recommended small-sample robust estimator**; scales by $1/(1 - h_{ii})^2$. |
| **Weighted Least Squares (WLS)** | 0.00367 | +2.133 | **$p = 0.0434$** | $[+0.00025, +0.01540]$ | Weighted directly by pass-rush opportunity counts $n_i$ ($\beta = +0.0078$). |

### 3.3 Critical HC3 Finding
Because HC3 heavily discounts high-leverage observations in small samples ($N=29$), the standard error increases by **+23.7%** (from $0.00438$ to $0.00542$). 
Consequently:
- The $t$-statistic drops from $+2.61$ to **$+2.10$**.
- The $p$-value increases from $0.0154$ to **$p = \mathbf{0.0465}$**.
- The lower bound of the 95% confidence interval contracts to **$+0.00019$**, barely clearing zero.
Under the most rigorous small-sample heteroskedasticity correction available, **the effect remains statistically significant at $\alpha = 0.05$, but with a very narrow margin of significance**.

---

## 4. Grouped-Binomial GLM & Overdispersion Audit

### 4.1 Grouped-Binomial Likelihood
Rather than treating rates as linear observations, the grouped-binomial model models successes $y_i$ out of $n_i$ opportunities:
$$\ln L(\boldsymbol{\beta}) = \sum_{i=1}^{N=29} \left[ y_i \ln(p_i) + (n_i - y_i) \ln(1 - p_i) + \ln \binom{n_i}{y_i} \right]$$
where $\text{logit}(p_i) = \alpha + \beta_1 \text{Split}_{z,i} + \beta_2 \text{Weight}_{z,i} + \beta_3 \text{Pick}_{z,i} + \beta_4 \text{Bend}_{z,i}$.

### 4.2 Overdispersion Diagnostics
- Residual Deviance: $D = 44.03$ on 24 degrees of freedom.
- Pearson $\chi^2$: $X^2 = \mathbf{38.129}$ on 24 degrees of freedom.
- **Dispersion Parameter:** 
  $$\hat{\phi} = \frac{X^2}{\text{df}_{\text{resid}}} = \frac{38.129}{24} = \mathbf{1.5887}$$
A dispersion parameter $\hat{\phi} = 1.589 > 1.0$ confirms substantial overdispersion: the variance of quick pressures across athletes exceeds the nominal binomial variance by **+58.9%**, caused by unobserved play-level factors (blocking schemes, QB pocket depth, down-and-distance context).

### 4.3 Model Comparison: Standard Binomial vs. Overdispersion-Robust Alternatives

| Model Specification | Peak Bend $\beta$ | Standard Error (SE) | Test Statistic | $p$-value | Odds Ratio (OR) | 95% Confidence Interval for OR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Standard Binomial GLM** | +0.2376 | 0.0929 | $z = +2.557$ | **$p = 0.0106$** | **1.268** | $[1.057, 1.522]$ |
| **Quasi-Binomial (Normal Approx)** | +0.2376 | 0.1171 | $z = +2.028$ | **$p = 0.0425$** | **1.268** | $[1.008, 1.595]$ |
| **Quasi-Binomial ($t(24)$ Exact)** | +0.2376 | **0.1171** | **$t = +2.028$** | **$p = \mathbf{0.0538}$** | **1.268** | **$[0.996, 1.615]$** |
| **GLM Sandwich Robust (HC3)** | +0.2376 | **0.1389** | **$z = +1.711$** | **$p = \mathbf{0.0872}$** | **1.268** | **$[0.966, 1.665]$** |

### 4.4 Critical Finding on Overdispersion:
1. When overdispersion is properly accounted for via the Quasi-Binomial model (scaling SE by $\sqrt{\hat{\phi}} = 1.2604$):
   - Under large-sample asymptotic normal theory, $p = 0.0425$ (significant at 0.05).
   - Under the exact finite-sample reference distribution ($t$-distribution with 24 degrees of freedom; McCullagh & Nelder 1989), the two-sided p-value rises to **$p = \mathbf{0.0538}$**, and the 95% confidence interval expands to **$[0.996, 1.615]$**, slightly crossing 1.0.
2. Under the fully non-parametric Huber-White sandwich estimator (GLM HC3), the p-value rises to **$p = \mathbf{0.0872}$**, and the 95% CI is **$[0.966, 1.665]$**.
3. **Intellectual Honesty Mandate:** The paper must transparently disclose that while the ordinary binomial model indicates $p = 0.0106$, **accounting for overdispersion moves the significance level to the marginal threshold ($p = 0.054$ to $0.087$)**. It is supportive and directionally robust, but not definitively significant under every robust standard error formulation.

---

## 5. Athlete-Level Uncertainty: 2,000-Iteration Bootstrap

### 5.1 Protocol & Athlete Resampling Unit
To assess finite-sample stability without distributional assumptions, we ran an athlete-level non-parametric bootstrap ($B = 2,000$ resamples).
- **Unit of Resampling:** Complete athlete profile ($N=29$). In each resample, a player's draft pick, weight, 10-yard split, hoop bend, and NFL opportunities/pressures are resampled intact as an indivisible unit.
- **Failures / Singular Matrices:** **0 out of 2,000 resamples (0.00% failure rate)**. In all 2,000 resamples, design matrices were full rank ($\text{rank} = 5$).

### 5.2 Bootstrap Parameter Distributions

| Metric | Point Estimate | Bootstrap Mean | Bootstrap SE | 95% Percentile Confidence Interval | Empirical $p$-value ($P(\theta^* \le 0)$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Peak Bend $\beta$** | $+0.0114$ | $+0.0110$ | 0.00523 | **$[+0.00059, +0.02068]$** | **$p = \mathbf{0.0400}$** |
| **Incremental $\Delta R^2$** | $+0.1878$ | $+0.1854$ | 0.11680 | **$[+0.00278, +0.45939]$** | **$p = \mathbf{0.0400}$** |

### 5.3 Limitations of Resampling $N=29$ Athletes
- Resampling 29 athletes with replacement yields a coarse empirical distribution where influential athletes (e.g., Chop Robinson, Javon Solomon, Tyler Baron) are sampled multiple times or omitted.
- The 95% confidence interval for $\Delta R^2$ is very wide: **$[0.0028, 0.4594]$**. The lower bound is barely above zero ($+0.28$ percentage points), illustrating that while the lift is positive, precision is constrained by sample size.
- **Crucial Methodological Caveat:** The bootstrap evaluates sampling variability *within the chosen model and sample*. **It cannot and must not be presented as independent confirmation of a hypothesis selected after exploring multiple specifications.**

---

## 6. Out-of-Sample Validation: Leave-One-Draft-Year-Out (LODYO)

To test generalization across distinct draft cohorts, we iteratively held out each complete draft class:

| Held-Out Draft Year | Test Cohort Size ($N$) | Baseline Out-of-Sample RMSE | Augmented Out-of-Sample RMSE | Out-of-Sample Error Change | Generalization Verdict |
| :--- :---: | :---: | :---: | :---: | :---: | :--- |
| **2023 Draft Class** | $N = 10$ | 0.02288 | 0.02509 | **$-9.67\%$ (Worsened)** | Performance degraded on test fold. |
| **2024 Draft Class** | $N = 12$ | 0.03280 | 0.02807 | **$+14.42\%$ (Improved)** | Substantial error reduction. |
| **2025 Draft Class** | $N = 7$ | 0.02253 | 0.01654 | **$+26.60\%$ (Improved)** | Substantial error reduction. |
| **Overall Mean RMSE Lift** | — | — | — | **$+10.45\%$** | Positive overall, but heterogeneous. |

### 6.1 Why Did the 2023 Class Worsen?
Forensic inspection of the 10 players in the 2023 draft class reveals two key outliers:
1. **Isaiah McGuire:** Below-average hoop bend ($6.94\text{ yd/s}^2$), but generated an above-average quick pressure rate ($5.36\%$). The augmented model predicted $-0.05\%$, creating a $+5.41\%$ prediction error.
2. **Nick Hampton:** Elite hoop bend ($8.07\text{ yd/s}^2$), but had 0 quick pressures on 28 snaps ($0.00\%$). The augmented model predicted $+4.79\%$, creating a $+4.79\%$ prediction error.

### 6.2 Scientific Interpretation:
Because one fold out of three shows degraded out-of-sample performance, **we cannot claim that the model generalizes reliably across all draft classes**. The overall positive cross-validation lift (+10.5%) is driven by the 2024 and 2025 cohorts, while the 2023 cohort exhibits out-of-sample degradation.

---

## 7. Multiplicity & Exploratory Search Audit

In sports analytics, exploratory workflows test multiple candidate features, outcomes, and cutoffs before settling on final models. In earlier development phases, this project investigated:
- Multiple kinematic features (peak curvature, peak centripetal acceleration, 90th percentile, get-off speed).
- Multiple outcomes (total pressure rate, quick pressure rate $<2.5\text{s}$, sack rate).
- Multiple threshold cutoffs ($\ge 20, \ge 50$ snaps).
- Multiple positional groupings (EDGE, Interior, pooled).

### 7.1 P-Value Caution:
Because the complete hypothesis family and correlation structure of all exploratory tests conducted during earlier development is unknown, **it is methodologically improper to invent an arbitrary corrected p-value (such as a crude Bonferroni or FDR adjustment)**.
Instead, we apply appropriate scientific caution:
- Nominal $p$-values ($p = 0.0154$ in OLS; $p = 0.0106$ in GLM) must be recognized as subject to selection optimism.
- Under robust specifications (HC3 OLS $p = 0.0465$, quasi-binomial $t(24)$ $p = 0.0538$, GLM HC3 $p = 0.0872$), the evidence sits directly on the boundary of traditional statistical significance.
- Findings must be characterized as **strong, hypothesis-generating empirical evidence** rather than pre-registered clinical trials.

---

## 8. Final Statistical Certification Verdict

Based on the complete suite of robust covariance estimators, bootstrap resamples, overdispersion adjustments, and leave-one-year-out cross-validation folds:

### **VERDICT: ROBUSTNESS SUPPORTED WITH LIMITATIONS**

### Justification:
1. **Supported:**
   - The point estimate for Combine Peak Bend is strictly positive and consistent across all specifications ($\beta \approx +0.011$ to $+0.012$, GLM $\text{OR} \approx 1.27$ to $1.28$).
   - OLS with HC3 robust standard errors remains statistically significant ($p = \mathbf{0.0465}$).
   - WLS weighted by opportunity count remains statistically significant ($p = \mathbf{0.0434}$).
   - Athlete-level bootstrap 95% confidence interval is strictly positive ($[+0.0006, +0.0207]$, $p = \mathbf{0.0400}$, 0% failures).
2. **Binding Limitations:**
   - Overdispersion in grouped-binomial GLM ($\phi = 1.589$) inflates finite-sample $t$-test p-value to **$p = 0.0538$** and sandwich HC3 to **$p = 0.0872$**, crossing the nominal 0.05 threshold.
   - Leave-one-year-out cross-validation is heterogeneous: while 2024 (+14.4%) and 2025 (+26.6%) improve, 2023 worsens (-9.67%).
   - Sample size is constrained to $N = 29$ rookie edge rushers, widening confidence intervals and limiting precision.
