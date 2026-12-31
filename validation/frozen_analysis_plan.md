# NFL Big Data Bowl 2027 — Frozen Research Specification & Analysis Plan

**Date:** October 10, 2026  
**Status:** FROZEN  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Specification File:** `validation/frozen_analysis_plan.md`  

---

## 1. Study Population & Eligibility Criteria

1. **Target Athlete Group:**  
   Rookie EDGE Rushers (`nfl_position` $\in$ {DE, OLB}) who participated in the NFL Scouting Combine and appeared in NFL regular-season games during their true rookie season (`games.season == players.draft_year`).
2. **Combine Tracking Participation:**  
   Must have recorded tracking in `combine_tracking.csv` under `drill_name == 'RUN_THE_HOOP_DRILL'` with entity type `PLAYER`.
3. **Electronic Testing Data Requirement:**  
   Must possess verified electronic 10-yard split (`ten_yd_split`), official Combine weight (`combine_weight`), and draft selection overall pick (`draft_overall_pick`). Undrafted free agents are imputed at pick 260.0.
4. **NFL Regular-Season Snaps Hurdle:**  
   Must achieve $\ge 20$ confirmed rookie regular-season pass-rush opportunities under Candidate 2 denominator definition.
5. **Exact Sample Size:**  
   - Complete-Case Estimation Cohort: **$N = 29$ unique prospects** (2023: 10, 2024: 12, 2025: 7).
   - Qualified Pass Rushers (relaxing 10-split): **$N = 40$ unique prospects**.
   - Interior Defensive Linemen Control Cohort: **$N = 26$ unique prospects** (DT, NT).

---

## 2. Primary Combine Tracking Feature & Formula

1. **Drill Segmentation:**  
   `RUN_THE_HOOP_DRILL` trajectory frames extracted at 10 Hz ($\Delta t = 0.10\text{s}$). Low-speed frames ($v < 1.5\text{ yd/s}$) masked to prevent division-by-zero numerical instability.
2. **Smoothing Filter:**  
   Savitzky-Golay filtering applied to Cartesian coordinates $(x(t), y(t))$:
   - Window length: $w = 7$ frames (or $w = 11$ in raw trajectory visualization).
   - Polynomial order: $p = 2$.
   - First-order derivative $\to \dot{x}(t), \dot{y}(t)$ (tangential velocity $v(t) = \sqrt{\dot{x}^2 + \dot{y}^2}$).
   - Second-order derivative $\to \ddot{x}(t), \ddot{y}(t)$ (tangential acceleration $a(t) = \sqrt{\ddot{x}^2 + \ddot{y}^2}$).
3. **Frenet-Serret Curvature Formula:**  
   $$\kappa(t) = \frac{|\dot{x}(t)\ddot{y}(t) - \dot{y}(t)\ddot{x}(t)|}{\left(\dot{x}(t)^2 + \dot{y}(t)^2\right)^{3/2}} \quad (\text{yd}^{-1})$$
4. **Primary Feature Formula (Instantaneous Peak Centripetal Acceleration):**  
   $$a_c(t) = v(t)^2 \cdot \kappa(t) \quad (\text{yd/s}^2)$$
   $$\text{Peak Bend} = a_{c,\max} = \max_{t \in \text{Hoop Rep}} [v(t)^2 \kappa(t)]$$
   *Athlete-Level Aggregation:* Arithmetic mean across recorded valid attempts (for $N=6$ with repeats; attempt 1 for remaining prospects).
5. **Pre-Specified Robust Alternative (Exploratory / Falsification):**  
   $$a_{c,90} = \text{quantile}_{0.90} [v(t)^2 \kappa(t)]$$

---

## 3. Primary NFL Regular-Season Outcome & Denominator

1. **Source Tables & Filters:**  
   - `player_play.csv` merged with `games.csv` and `players.csv`.
   - `season == draft_year` AND `season_type == 'REG'`.
   - Nullified plays (`play_nullified_by_penalty == 'Y'`) strictly excluded.
2. **Opportunity Denominator (Candidate 2 Specification):**  
   - Confirmed pass plays where rusher was engaged: `unblocked_pressure.notna()` (which covers all audited pass rushes).
   - Exclude identified coverage drops (`player_role` $\in$ {Coverage, Dropped}).
   - Excludes plays where the player did not cross the line of scrimmage or execute a rush.
   - Total confirmed plays in cohort: **7,374 pass-rush snaps**.
3. **Numerator (Quick Pressure):**  
   - Binary event defined by `quick_pressure == True` (sub-2.5 second pressure).
   - Confirmed pressures include: sacks, hits, hurries, and unblocked pressures arriving before 2.50 seconds.
4. **Primary Dependent Variable:**  
   $$\text{Quick Pressure Rate}_i = \frac{\sum_{j=1}^{M_i} \mathbf{1}(\text{QuickPressure}_{ij})}{M_i}$$
   where $M_i$ is the number of confirmed pass-rush opportunities for athlete $i$ ($M_i \ge 20$).

---

## 4. Baseline & Augmented Econometric Models

### 4.1 Unit of Analysis
The independent sampling unit is the **individual prospect athlete** ($i = 1, \dots, N$). Frames and individual plays are aggregated to prospect-level rates to prevent false degrees of freedom.

### 4.2 Standardized Predictors
All continuous predictors are standardized within the estimation sample ($\mu = 0, \sigma = 1$):
- $\text{Split}_{z,i} = (t_{10,i} - \bar{t}_{10}) / s_{t10}$
- $\text{Weight}_{z,i} = (w_i - \bar{w}) / s_w$
- $\text{DraftPick}_{z,i} = (\text{Pick}_i - \bar{\text{Pick}}) / s_{\text{Pick}}$
- $\text{PeakBend}_{z,i} = (a_{c,\max,i} - \bar{a}_{c,\max}) / s_{ac}$

### 4.3 Baseline Model (Scouting & Pedigree)
$$\text{Quick Pressure Rate}_i = \beta_0 + \beta_1 \text{Split}_{z,i} + \beta_2 \text{Weight}_{z,i} + \beta_3 \text{DraftPick}_{z,i} + \varepsilon_i$$

### 4.4 Primary Augmented Model
$$\text{Quick Pressure Rate}_i = \beta_0 + \beta_1 \text{Split}_{z,i} + \beta_2 \text{Weight}_{z,i} + \beta_3 \text{DraftPick}_{z,i} + \beta_4 \text{PeakBend}_{z,i} + \varepsilon_i$$

### 4.5 Grouped-Binomial Generalized Linear Model (GLM)
$$\log \left(\frac{p_i}{1 - p_i}\right) = \alpha_0 + \alpha_1 \text{Split}_{z,i} + \alpha_2 \text{Weight}_{z,i} + \alpha_3 \text{DraftPick}_{z,i} + \alpha_4 \text{PeakBend}_{z,i}$$
Estimated via maximum likelihood with trial weights $M_i$.

---

## 5. Validation Methods & Uncertainty Protocols

1. **Nested Model Comparison:**  
   Partial $F$-test for $\Delta R^2$ between Baseline and Augmented OLS models:
   $$F = \frac{(R^2_{\text{aug}} - R^2_{\text{base}}) / 1}{(1 - R^2_{\text{aug}}) / (N - k - 1)}, \quad df = (1, 24)$$
2. **Heteroskedasticity-Robust Inference:**  
   MacKinnon-White HC3 covariance matrix estimator to handle small-sample leverage:
   $$\widehat{\mathbb{V}}_{\text{HC3}}(\hat{\beta}) = (X^T X)^{-1} X^T \text{diag}\left(\frac{e_i^2}{(1 - h_{ii})^2}\right) X (X^T X)^{-1}$$
3. **Overdispersion Adjustment:**  
   Quasi-binomial variance estimation $\hat{\phi} = \frac{1}{N-k} \sum \frac{(y_i - \hat{\mu}_i)^2}{V(\hat{\mu}_i)}$, evaluated under Student's $t(df_{\text{resid}})$ distribution.
4. **Athlete-Level Block Bootstrap:**  
   $B = 2,000$ resamples of athletes drawn with replacement. Full model refitted on each bootstrap cohort to construct empirical 95% percentile confidence intervals for $\hat{\beta}_4$ and $\Delta R^2$.
5. **Leave-One-Draft-Year-Out (LODYO) Generalization:**  
   Iteratively train on two draft cohorts and evaluate out-of-sample Root Mean Squared Error (RMSE) on the held-out draft year:
   $$\text{RMSE Lift} = \frac{\text{RMSE}_{\text{base}} - \text{RMSE}_{\text{aug}}}{\text{RMSE}_{\text{base}}} \times 100\%$$
   Evaluated for 2023 ($N_{\text{test}} = 10$), 2024 ($N_{\text{test}} = 12$), and 2025 ($N_{\text{test}} = 7$).
6. **Positional Discriminant Control:**  
   Fit identical model to Interior Defensive Linemen ($N = 26$) and estimate pooled interaction model:
   $$\text{Rate}_i = \beta_0 + \mathbf{X}_i \boldsymbol{\beta} + \gamma_1 \text{EDGE}_i + \gamma_2 (\text{EDGE}_i \times \text{PeakBend}_{z,i}) + \varepsilon_i$$

---

## 6. Sensitivity Analyses & Pre-Specified Checks

1. **Influential Athlete Diagnostics:**  
   Cook's Distance $D_i$ and DFBETA calculated for all 29 athletes. Explicitly report full-sample model and model excluding the top influential athlete (Javon Solomon).
2. **Opportunity Threshold Sensitivity:**  
   Re-estimate models across pass-rush opportunity thresholds: $M \ge 20$ ($N=29$), $M \ge 35$ ($N=26$), $M \ge 50$ ($N=24$).
3. **Denominator Sensitivity:**  
   Compare Candidate 2 denominator (excluding coverage drops) against unadjusted total defensive plays.
4. **Kinematic Window Sensitivity:**  
   Evaluate filter window lengths $w \in \{5, 7, 11\}$ to confirm stability of Frenet-Serret derivatives.

---

## 7. Football Decision Intended to Support

- **Primary Scouting Application:** Pre-draft edge rusher valuation, eliminating the blind spot caused by 63.3% opt-outs in the 3-cone drill.
- **Decision Rule:** Front offices utilize Peak Bend as an independent physical filter to identify Day 3 draft steals (high bend, average 40) and avoid over-drafting straight-line speed athletes who lack cornering flexibility.
- **Defensive Alignment Scheme:** Inform personnel deployment between wide-angle rush roles (Wide-9/7-technique) requiring $a_{c,\max} \ge 8.0\text{ yd/s}^2$ versus interior/tight-5 techniques.
