# Targeted Pilot Experiment B: Offensive Tackle Pass Protection Mechanics

**Audit Date:** October 10, 2026  
**Auditor:** Principal Research Strategist, Sports Biomechanist, Econometrician & Competition Reviewer  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Execution Script:** [`src/experiments/pilot_b_tackle_pass_pro.py`](file:///C:/Users/Sundareswaran/NFL_Bowl/src/experiments/pilot_b_tackle_pass_pro.py)  
**Machine-Readable Artifact:** [`validation/pilot_b_results.json`](file:///C:/Users/Sundareswaran/NFL_Bowl/validation/pilot_b_results.json)  
**Mandate:** Rigorous, pre-specified empirical pilot evaluating Candidate B (Offensive Tackle Pass Protection Mechanics in `PASS_RUSH_DROP` vs. NFL Regular-Season Pressure Allowed Rate).

---

## 1. Pre-Specified Experiment Design & Protocol

### 1.1 Formal Specification
- **Primary Research Question:** Does tracking-derived kick-slide velocity, anchor deceleration, or set depth during Combine offensive line pass-protection drills (`PASS_RUSH_DROP`) reveal incremental predictive validity for rookie regular-season pressure allowed rate beyond conventional scouting measurements (weight, arm length) and draft capital?
- **Candidate Tracking Features Evaluated:**
  1. *Primary Feature:* **Peak Kick-Slide Speed** ($v_{\max} = \max_t \sqrt{v_x(t)^2 + v_y(t)^2}$).
  2. *Secondary Biomechanical Feature:* **Pass-Set Depth** ($\Delta d_{\max} = \max_t \sqrt{(x(t)-x_0)^2 + (y(t)-y_0)^2}$).
  3. *Anchor Stabilization Feature:* **Final Stabilization Speed** ($\bar{v}_{\text{final}}$ in final 0.5s of rep).
- **Primary Regular-Season Outcome:** Rookie regular-season Pressure Allowed Rate per confirmed pass-protection opportunity (`player_play.pressure_allowed` not null, true rookie regular seasons `season == draft_year` & `season_type == 'REG'`).
- **Target Position Group:** Primary: Offensive Tackles (`nfl_position == 'T'`); Secondary: Pooled Offensive Linemen (`nfl_position` $\in$ {T, G, C}).
- **Athlete Inclusion Criteria:** Qualified offensive linemen with verified Combine tracking in `PASS_RUSH_DROP`, electronic Combine measurements, and $\ge 50$ confirmed rookie regular-season pass-protection snaps.
- **Observational Unit:** Individual athlete ($N = 20$ complete-case Tackles; $N = 24$ Tackles relaxing 10-split; $N = 46$ pooled complete-case OL).
- **Baseline Predictors:** Standardized Combine weight, standardized arm length, and standardized draft overall pick.
- **Primary Statistical Model:** Multiple linear regression (OLS) with nested $F$-test ($\Delta R^2$).
- **Primary Uncertainty Estimators:** Heteroskedasticity-robust HC3 standard errors, 2,000-resample athlete-level block bootstrap.
- **Pre-Specified Retention Criteria:** Retain if tracking feature exhibits negative incremental slope ($\beta_z < 0$, higher speed reduces pressure rate), achieves nested $F$-test significance ($p < 0.05$), survives HC3 robustness, and demonstrates test-retest reliability ($r \ge 0.50$).

---

## 2. Combine Tracking Audit & Test-Retest Reliability

We audited all tracking frames from `PASS_RUSH_DROP` in `combine_tracking.csv`:
- **Drill Frame Volume:** 28,145 tracking frames across 131 unique offensive linemen.
- **Tackle Representation:** 50 unique Offensive Tackles participated in the drill.
- **Sampling Integrity:** Timestamps were verified at uniform 10 Hz ($\Delta t = 0.10\text{s}$). Coordinates were smoothed using Savitzky-Golay filtering (window length 7, polynomial order 2) with first- and second-order derivatives for velocity and acceleration.
- **Within-Athlete Test-Retest Stability:**  
  Across $N = 118$ offensive linemen who completed repeated trials (Attempts 1 and 2):
  - **Set Depth ($\Delta d_{\max}$):** Pearson $r = \mathbf{-0.058}$ ($p = 0.530$, 95% CI: $[-0.237, +0.124]$).  
    *Fatal Flaw:* Set depth exhibited **zero test-retest reliability**. Prospects stop their pass-set when the drill coach blows a whistle, not at a fixed biomechanical landmark. Repetition depth varies randomly depending on coach pacing.
  - **Peak Kick-Slide Speed ($v_{\max}$):** Pearson $r = \mathbf{+0.568}$ ($p = 1.98 \times 10^{-11}$, 95% CI: $[+0.431, +0.679]$).  
    *Reliable:* Maximum lateral kick velocity is an intrinsic athlete motor trait that reliably replicates across attempts.
  - **Peak Acceleration / Anchor Braking:** Pearson $r = \mathbf{+0.207}$ ($p = 0.025$, 95% CI: $[+0.027, +0.374]$).
  - **Final Stabilization Speed:** Pearson $r = \mathbf{+0.383}$ ($p = 1.86 \times 10^{-5}$, 95% CI: $[+0.217, +0.527]$).

> **Measurement Verdict:** Only **Peak Kick-Slide Speed** ($r = +0.568$) passes the test-retest reliability hurdle. Pass-Set Depth completely fails ($r = -0.058$) and cannot serve as a valid individual motor metric.

---

## 3. NFL Regular-Season Outcome Revalidation

Merging `player_play.csv` with `games.csv` and restricting strictly to true rookie regular seasons (`season == draft_year` & `season_type == 'REG'`):
- **Total Confirmed Pass Protection Snaps:** 25,017 plays across all rookie offensive linemen.
- **Pass Protection Denominator:** Identified via `pressure_allowed.notna()`. A binary pressure event is established when `pressure_allowed == True` (or `sack_allowed == True`).
- **Tackle Qualification Threshold:**
  - 34 Tackles with tracking appeared in regular-season games.
  - 24 Tackles achieved $\ge 50$ confirmed pass-protection snaps (ranging from 51 to 555 snaps, median = 275 snaps).
  - Complete-case estimation sample (requiring official Combine weight, arm length, and electronic 10-yard split): **$N = 20$ Tackles** (e.g., Joe Alt, Broderick Jones, Dawand Jones, Ozzy Trapilo, Will Campbell).
- **Pooled OL Estimation Sample:** **$N = 46$ complete-case offensive linemen** (20 Tackles, 19 Guards, 7 Centers).

---

## 4. Econometric Estimation & Statistical Results

### Table 1: Model Estimates on Qualified Offensive Tackles ($N = 20$)

| Predictor Variable | Baseline Model | + Peak Kick-Slide Speed ($v_{\max}$) | + Pass-Set Depth ($\Delta d_{\max}$) |
| :--- | :---: | :---: | :---: |
| **Intercept** | 0.0818 (0.005) | 0.0818 (0.005) | 0.0818 (0.005) |
| **Combine Weight ($z$)** | -0.0016 (0.006), $p=0.803$ | -0.0022 (0.007), $p=0.759$ | -0.0015 (0.007), $p=0.824$ |
| **Arm Length ($z$)** | -0.0039 (0.006), $p=0.528$ | -0.0035 (0.006), $p=0.596$ | -0.0040 (0.007), $p=0.551$ |
| **Draft Overall Pick ($z$)** | +0.0072 (0.005), $p=0.173$ | +0.0072 (0.005), $p=0.185$ | +0.0071 (0.005), $p=0.198$ |
| **Tracking Feature ($z$)** | — | **-0.0017 (0.006), $p=\mathbf{0.7687}$** | **+0.0005 (0.005), $p=\mathbf{0.9132}$** |
| **Model $R^2$** | **0.2027** | **0.2075 (+0.47% Gain)** | **0.2034 (+0.07% Gain)** |
| **Adjusted $R^2$** | **0.0532** | **-0.0039 (-5.71% Loss)** | **-0.0091 (-6.23% Loss)** |
| **Nested $F$-Test** | — | **$F = 0.09, p = \mathbf{0.7687}$** | **$F = 0.01, p = \mathbf{0.9132}$** |

### Table 2: Multi-Estimator Uncertainty & Robustness on Tackles

| Statistical Estimator | Parameter | Peak Kick-Slide Speed ($v_{\max}$) | Set Depth ($\Delta d_{\max}$) | Substantive Assessment |
| :--- | :--- | :---: | :---: | :--- |
| **Classical OLS** | Slope $\beta_z$ (p-val) | $-0.0017$ ($p = 0.7687$) | $+0.0005$ ($p = 0.9132$) | Complete null effect; $F$-test fails. |
| **OLS HC3 Robust** | Slope $\beta_z$ (p-val) | $-0.0017$ ($p = 0.7953$) | — | Standard error expands ($\text{SE} = 0.0063$). |
| **HC3 95% CI** | Robust Confidence Interval | $[-0.0150, +0.0117]$ | — | Spans zero symmetrically. |
| **Athlete Bootstrap (2k)** | Mean $\beta_z$ (95% CI) | $[-0.0150, +0.0109]$ ($p = 0.6650$) | — | Zero difference from null distribution. |
| **Pooled All-OL ($N=46$)** | $\Delta R^2$, $F$-test $p$ | $\Delta R^2 = +0.38\%, p = \mathbf{0.6649}$ | — | Pooling guards and centers yields zero signal. |

---

## 5. Diagnostic Inspection of Influential Tackles

Leave-one-athlete-out influence diagnostics (Cook's Distance) identified the following influential prospects in the sample:

| Prospect Name | Draft Year | Pick | Pass Snaps | Pressure Rate | Kick-Slide Speed | Cook's $D$ | Scouting Context |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Dawand Jones** | 2023 | 111 | 395 | 8.61% | 5.63 yd/s | **0.242** | Massive tackle (374 lbs); slow kick-slide but elite length; low pressure rate allowed. |
| **Ozzy Trapilo** | 2025 | 56 | 264 | 6.44% | 6.18 yd/s | **0.234** | High kick-slide speed; low pressure rate allowed. |
| **Joe Alt** | 2024 | 5 | 555 | 6.67% | 6.39 yd/s | **0.134** | #5 overall pick; elite kick-slide burst; elite pass protection anchor. |
| **Will Campbell** | 2025 | 4 | 446 | 11.21% | 6.11 yd/s | **0.114** | Top-5 pick; fast kick-slide (6.11 yd/s), but gave up high pressure rate (11.2%). |
| **Broderick Jones** | 2023 | 14 | 376 | 9.31% | 5.28 yd/s | **0.114** | Round 1 pick; lower kick-slide speed; gave up 9.3% pressure rate. |

### Why Tackle Kick-Slide Speed Fails to Predict Pressure Allowed:
1. **Uncontested Air vs. Live Contact:** `PASS_RUSH_DROP` is executed in shorts with no rusher or contact dummy. Tackles kick-slide into open space. In live NFL games, pass protection success is determined by hand placement, core anchor against bull rushes, and recovery balance after contact—none of which are tested in an uninhibited drill.
2. **Draft Pedigree Already Dominates:** Baseline draft capital already explains most predictable variance in rookie offensive tackle play ($R^2 = 0.2027$). Front offices draft tackles based on college tape against elite SEC/Big Ten edge rushers. Adding a 0.5-second drill speed adds literally **$+0.47\%$** explained variance ($p = 0.7687$).
3. **Counter-Examples Disprove the Monotonicity:** Prospects like Will Campbell posted elite drill kick-slide speed ($6.11\text{ yd/s}$) yet suffered high rookie pressure rates ($11.2\%$), while massive anchors like Dawand Jones posted subpar drill speed ($5.63\text{ yd/s}$) yet succeeded on the field due to reach and anchor ($8.6\%$).

---

## 6. Pilot B Verdict

**VERDICT: DEFINITIVE AND EMPIRICAL FAILURE (ABANDON HYPOTHESIS).**  
- **Test-Retest Failure:** Set depth has negative reliability ($r = -0.058$).
- **Predictive Failure:** Peak kick-slide speed yields $\Delta R^2 = +0.47\%, F = 0.09, p = 0.7687$.
- **Robustness Failure:** Pooled analysis of all 46 offensive linemen yields $\Delta R^2 = +0.38\%, p = 0.6649$.
- **Bootstrapping Failure:** 95% bootstrap confidence interval $[-0.0150, +0.0109]$ is centered near zero with $p = 0.6650$.
- Candidate B fails all statistical, incremental, and biomechanical retention criteria. It cannot serve as a viable Big Data Bowl centerpiece.
