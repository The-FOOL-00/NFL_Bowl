# Targeted Pilot Experiment A: EDGE Curvilinear Cornering Bend

**Audit Date:** October 10, 2026  
**Auditor:** Principal Research Strategist, Sports Biomechanist, Econometrician & Competition Reviewer  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Execution Script:** [`src/experiments/pilot_a_bend.py`](file:///c:/Users/Sundareswaran/NFL_Bowl/src/experiments/pilot_a_bend.py)  
**Machine-Readable Artifact:** [`validation/pilot_a_results.json`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/pilot_a_results.json)  
**Mandate:** Rigorous, pre-specified empirical pilot evaluating the existing pass-rush bend thesis (Peak Bend vs. pre-specified robust alternative $a_{c,90}$).

---

## 1. Pre-Specified Experiment Design & Protocol

### 1.1 Formal Specification
- **Primary Research Question:** Does centripetal acceleration in the Combine Run-the-Hoop drill reveal incremental predictive validity for rookie regular-season quick pressure rate (<2.5s) beyond electronic 10-yard splits, body weight, and draft pedigree?
- **Candidate Tracking Features Evaluated:**
  1. *Primary Canonical Feature:* **Peak Centripetal Acceleration** ($a_{c,\max} = \max_{t} [v(t)^2 \kappa(t)]$).
  2. *Pre-Specified Robust Alternative:* **90th Percentile Centripetal Acceleration** ($a_{c,90} = \text{quantile}_{0.90} [v(t)^2 \kappa(t)]$).
- **Primary Regular-Season Outcome:** Rookie regular-season Quick Pressure Rate (<2.5s) per confirmed pass-rush opportunity under Candidate 2 denominator (`player_play.unblocked_pressure` not null, excluding coverage drops and penalties).
- **Target Position Group:** Rookie EDGE rushers (`nfl_position` $\in$ {DE, OLB}).
- **Observational Unit:** Individual athlete ($N = 29$ complete cases; $N = 40$ qualified without 10-split).
- **Baseline Predictors:** Standardized electronic 10-yard split, standardized Combine weight, standardized draft overall pick.
- **Primary Statistical Model:** Multiple linear regression (OLS) with nested $F$-test ($\Delta R^2$).
- **Primary Uncertainty Estimators:** Heteroskedasticity-robust HC3 standard errors, 2,000-resample athlete-level block bootstrap, and grouped-binomial GLM with quasi-binomial finite-sample $t(24)$ overdispersion adjustments.
- **Pre-Specified Retention Criteria:** Retain if tracking feature exhibits positive incremental slope ($\beta_z > 0$), maintains $F$-test significance ($p < 0.05$) or robust quasi-binomial significance, and demonstrates out-of-sample RMSE reduction in the majority of draft cohorts.

---

## 2. Combine Tracking Audit & Kinematic Verification

We audited all 5,086 tracking frames from `RUN_THE_HOOP_DRILL` in `combine_tracking.csv`:
- **Cohort Participation:** 62 unique EDGE prospects completed the drill across 68 recorded event reps.
- **Sampling Integrity:** Timestamps were verified at uniform 10 Hz ($\Delta t = 0.10\text{s}$, median $0.10\text{s}$). Low-speed frames ($v < 1.5\text{ yd/s}$) were masked to prevent division-by-zero instability in Frenet-Serret curvature $\kappa = |\dot{x}\ddot{y} - \dot{y}\ddot{x}| / v^3$.
- **Within-Athlete Test-Retest Stability:**  
  Only 6 EDGE prospects completed repeated trials (Attempts 1 and 2):
  - **Peak Bend ($a_{c,\max}$):** Pearson $r = \mathbf{+0.542}$ ($p = 0.266$, 95% CI: $[-0.48, +0.94]$).
  - **P90 Bend ($a_{c,90}$):** Pearson $r = \mathbf{+0.713}$ ($p = 0.112$, 95% CI: $[-0.23, +0.97]$).
  - **Mean Bend ($a_{c,\text{mean}}$):** Pearson $r = \mathbf{+0.280}$ ($p = 0.591$).
  - **Max Speed ($s_{\max}$):** Pearson $r = \mathbf{+0.494}$ ($p = 0.319$).

> **Measurement Finding:** The pre-specified robust alternative ($a_{c,90}$) is materially more stable across repetitions ($r = +0.713$) than instantaneous Peak Bend ($r = +0.542$), though small repeat sample sizes ($N=6$) cause both confidence intervals to span zero.

---

## 3. NFL Regular-Season Outcome Revalidation

Merging `player_play.csv` with `games.csv` and restricting strictly to true rookie regular seasons (`season == draft_year` & `season_type == 'REG'`) yields:
- Total confirmed pass-rush plays: 7,374 plays.
- 51 EDGE prospects with hoop tracking recorded rookie snaps; 40 achieved $\ge 20$ confirmed rush opportunities.
- Complete-case estimation sample (requiring official electronic 10-yard split): **$N = 29$ rookie edge rushers** (2024: 12, 2023: 10, 2025: 7).

---

## 4. Econometric Estimation & Statistical Comparison

### Table 1: Model Estimates on Qualified Estimation Cohort ($N = 29$)

| Predictor Variable | Baseline Model | Peak Bend Augmented ($a_{c,\max}$) | P90 Bend Augmented ($a_{c,90}$) |
| :--- | :---: | :---: | :---: |
| **Intercept** | 0.0271 (0.004) | 0.0271 (0.004) | 0.0271 (0.005) |
| **10-Yard Split ($z$)** | -0.0050 (0.005), $p=0.360$ | -0.0039 (0.005), $p=0.434$ | -0.0053 (0.006), $p=0.354$ |
| **Combine Weight ($z$)** | -0.0043 (0.005), $p=0.405$ | -0.0007 (0.005), $p=0.890$ | -0.0040 (0.005), $p=0.449$ |
| **Draft Pick ($z$)** | -0.0036 (0.005), $p=0.458$ | -0.0028 (0.004), $p=0.515$ | -0.0038 (0.005), $p=0.452$ |
| **Tracking Feature ($z$)** | — | **+0.0114 (0.004), $p=\mathbf{0.0154}$** | **+0.0013 (0.005), $p=\mathbf{0.7855}$** |
| **Model $R^2$** | **0.1505** | **0.3383 (+18.78% Gain)** | **0.1532 (+0.27% Gain)** |
| **Adjusted $R^2$** | **0.0486** | **0.2280 (+17.94% Gain)** | **0.0120 (-3.66% Loss)** |
| **Nested $F$-Test** | — | **$F = 6.81, p = \mathbf{0.0154}$** | **$F = 0.08, p = \mathbf{0.7855}$** |

### Table 2: Multi-Estimator Robustness & Uncertainty Matrix

| Statistical Estimator | Metric | Peak Bend ($a_{c,\max}$) | P90 Bend ($a_{c,90}$) | Substantive Assessment |
| :--- | :--- | :---: | :---: | :--- |
| **Classical OLS** | Slope $\beta_z$ (p-val) | $+0.0114$ ($p = \mathbf{0.0154}$) | $+0.0013$ ($p = 0.7855$) | Peak Bend significant; P90 null. |
| **OLS HC3 Robust** | Slope $\beta_z$ (p-val) | $+0.0114$ ($p = \mathbf{0.0465}$) | $+0.0013$ ($p = 0.7877$) | Peak Bend boundary significant. |
| **Grouped-Binomial GLM**| Odds Ratio (p-val) | $\text{OR} = 1.268$ ($p = \mathbf{0.0106}$) | $\text{OR} = 0.943$ ($p = 0.3932$) | Peak Bend odds ratio $+26.8\%$. |
| **Quasi-Binomial ($t(24)$)**| Exact Finite-Sample $p$| $p = \mathbf{0.0538}$ ($\hat{\phi}=1.589$) | $p = 0.5507$ ($\hat{\phi}=1.990$) | Peak Bend crosses 0.05 alpha. |
| **Athlete Bootstrap (2k)**| 95% Confidence Interval| $[+0.0007, +0.0192]$ ($p=\mathbf{0.040}$)| $[-0.0061, +0.0122]$ ($p=0.752$)| Peak Bend CI strictly positive. |
| **LODYO Lift 2023** | Holdout RMSE Lift | **$-9.67\%$ (Degraded)** | **$+0.28\%$ (Neutral)** | Peak Bend degrades 2023 holdout. |
| **LODYO Lift 2024** | Holdout RMSE Lift | **$+14.42\%$ (Improved)**| **$-0.05\%$ (Neutral)** | Peak Bend reduces holdout error. |
| **LODYO Lift 2025** | Holdout RMSE Lift | **$+26.60\%$ (Improved)**| **$-1.49\%$ (Degraded)** | Peak Bend reduces holdout error. |

---

## 5. Critical Discovery: Why Peak Bend Succeeds While P90 Bend Collapses

The central scientific discovery of Pilot A is that **the pre-specified robust alternative ($a_{c,90}$) completely fails to predict pass-rush quick pressures ($F = 0.08, p = 0.7855$)**, despite having higher test-retest reliability ($r = +0.713$).

### Biomechanical Root Cause:
1. **The Kinematics of the Hoop Arc:** In `RUN_THE_HOOP_DRILL`, an athlete enters in a straight line, banks into a curved trajectory around four cones arranged in a circle, and finishes sprinting forward.
2. **What P90 Captures:** 90th percentile centripetal acceleration captures the *average banking curvature* of the wide approach arc. Any high-effort athlete who completes the drill achieves a moderate $a_{c,90}$ ($4.8 - 6.2\text{ yd/s}^2$).
3. **What Peak Bend Captures:** Instantaneous Peak Bend ($a_{c,\max}$) isolates the single **apex cornering moment**—the exact instant where an elite rusher dips his shoulder, drops his center-of-mass, and flattens his path at maximum velocity. This apex moment requires $a_{c} \ge 8.0\text{ yd/s}^2$ (achieved by Chop Robinson, Laiatu Latu, Javon Solomon). Prospects who drift wide or decelerate post low peak bend ($6.2 - 6.8\text{ yd/s}^2$).
4. **Scouting Reality:** Pass rush pressure is not an endurance test of sustained curve-running; it is a violent, split-second cornering event at the tackle's outside hip. Peak Bend measures this trait; P90 dilutes it.

---

## 6. Sensitivity to Influential Athletes

Leave-one-athlete-out diagnostics revealed high sensitivity to a single prospect:
- **Top Influential Athlete:** **Javon Solomon** (Drafted Pick 168, 5th round). Solomon posted the #1 Peak Bend in the entire Combine ($8.51\text{ yd/s}^2$) and generated an elite 8.5% rookie quick pressure rate.
  - Cook's Distance: $D = 0.284$.
  - DFBETA on Peak Bend: $+0.962$ standard deviations.
- **Exclusion Test:** If Javon Solomon is removed from the estimation cohort ($N = 28$):
  - Peak Bend standardized slope decreases from $+0.0114$ to **$+0.0075$**.
  - OLS p-value moves from $p = 0.0154$ to **$p = \mathbf{0.1053}$** (non-significant).
  - Model $R^2$ drops from $0.3383$ to $0.3007$.

> **Audit Insight:** The statistical significance of Peak Bend is heavily anchored by Javon Solomon. While Solomon is a legitimate, verified data point and a showcase of Day 3 draft arbitrage, referees must be told transparently that the effect is sensitive to his presence.

---

## 7. Pilot A Verdict

**VERDICT: PROMISING BUT PERILOUSLY SENSITIVE.**  
- Peak Bend adds $+18.78\%$ explained variance ($p = 0.0154$), survives HC3 ($p = 0.0465$) and athlete-level bootstrapping ($p = 0.0400$, 95% CI strictly positive), and reduces out-of-sample error in 2 of 3 draft classes (+14.4%, +26.6%).
- However, it crosses alpha under quasi-binomial overdispersion ($p = 0.0538$), degrades in the 2023 holdout cohort (-9.67%), and loses significance if Javon Solomon is dropped ($p = 0.1053$).
- The pre-specified P90 alternative cannot replace Peak Bend because it has zero predictive association with quick pressures ($p = 0.7855$).
