text = """# Quantifying the Arc: Evaluating Pass-Rush Cornering Bend from 10 Hz Combine Tracking in Rookie NFL Performance

**Track**: Open Track | **Competition**: NFL Big Data Bowl 2027  
**Attached Public Kaggle Notebook**: [final_submission_ready.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/final_submission_ready.ipynb)  

---

## 1. Executive Summary & Football Motivation

NFL front offices evaluating pass rushers have historically anchored physical testing to linear stopwatches—primarily the 40-yard dash and 10-yard split. Yet, edge rushers rarely win linearly; their primary mechanical challenge is turning the perimeter corner against offensive tackles and flattening their path toward the quarterback—a trait scouts term **"Bend"**.

Traditional agility testing (the 3-cone drill) measures stop-and-start reversals rather than continuous cornering. Crucially, **63.6% of edge prospects in our cohort opted out of the 3-cone drill entirely** (42 of 66 skipped testing), leaving front offices without standardized agility metrics on draft night.

To address this gap, we evaluate **10 Hz optical tracking from the Combine's positional "Run the Hoop" drill** (93.9% completion rate). Modeling center-of-mass trajectories through Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic proxy for cornering ability under speed.

Linking Combine kinematics to rookie regular-season NFL outcomes across 2023–2025 draft classes ($N=29$ complete cases; 4,723 confirmed pass-rush opportunities and 158 quick pressures <2.5s from 7,381 rookie EDGE pass plays), we report three core findings:
1. **Straight-Line Decoupling**: Identical 10-yard splits conceal substantial divergence in cornering bend ($r = -0.48$), leaving over 75% of cornering variance uncaptured by linear stopwatches ($1 - r^2 = 0.77$).
2. **Exploratory Incremental Association**: Controlling for 10-yard split, weight, and draft pick, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rate (<2.5s) (standardized $\\beta = +0.0114, p = \\mathbf{0.0153}$), increasing explained variance from **$R^2 = 0.1498$ to $0.3380$ ($\\mathbf{\\Delta R^2 = +18.82\\%, F = 6.82}$)**—a **126% relative gain**.
3. **Inference & Boundaries**: In a grouped-binomial GLM, each 1-SD increase in Peak Bend increases quick-pressure odds by **+26.8% (OR = 1.268, $p = \\mathbf{0.0106}$)**; HC3 robust inference yields **$p = \\mathbf{0.0464}$**. Adjusting for overdispersion ($\\hat{\\phi} = 1.592$) yields $t_{24} = 2.026, p = \\mathbf{0.0540}$, crossing the nominal alpha boundary. Dropping Day 3 outlier Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ ($p = \\mathbf{0.1048}$). Leave-one-draft-year-out cross-validation yields an aggregate +9.8% RMSE reduction, but performance is mixed across cohorts (2024: +14.4%, 2025: +26.7%, 2023: -9.7%).

---

## 2. Kinematic Framework: Differential Geometry of the Arc

When an edge defender rushes around the pocket perimeter, motion follows a curvilinear trajectory. Let an athlete’s 10 Hz position vector at time $t$ be $\\mathbf{r}(t) = [x(t), y(t)]^T$ in yards. Following Savitzky-Golay smoothing ($w=7, p=2$), velocity and acceleration vectors are computed via numerical differentiation: $\\mathbf{v}(t) = [\\dot{x}(t), \\dot{y}(t)]^T, \\mathbf{a}(t) = [\\ddot{x}(t), \\ddot{y}(t)]^T$.

Path curvature $\\kappa(t)$ represents the instantaneous heading change per unit arc length:
$$\\kappa(t) = \\frac{|\\dot{x}(t)\\ddot{y}(t) - \\dot{y}(t)\\ddot{x}(t)|}{\\left(\\dot{x}(t)^2 + \\dot{y}(t)^2\\right)^{3/2}} \\quad (\\text{yd}^{-1})$$

The centripetal kinematic acceleration required to traverse this curve is:
$$a_c(t) = v(t)^2 \\cdot \\kappa(t) = \\frac{v(t)^2}{R(t)} \\quad (\\text{yd/s}^2)$$
where $R(t) = 1/\\kappa(t)$ is turning radius. We define **Peak Bend** as:
$$\\text{Peak Bend} = a_{c,\\max} = \\max_{t \\in \\text{Hoop Rep}} [v(t)^2 \\cdot \\kappa(t)] \\quad (\\text{yd/s}^2)$$

> **Figure 1**: *Quantifying Pass-Rush 'Bend' via 10 Hz Tracking in 'Run the Hoop'. Chop Robinson sustains high centripetal acceleration ($8.28\\text{ yd/s}^2$) through a tight arc; Tyler Baron drifts wide ($6.52\\text{ yd/s}^2$). [figures/fig1_hoop_trajectory_biomechanics.png]*

*Biomechanical Clarification:* Tracking captures center-of-mass kinematics ($a_c(t)$ is an acceleration proxy derived from position, not direct ground-reaction force).

---

## 3. Data Harmonization & Opportunity Denominator Construction

### Table 1: Combine Testing Participation vs. Positional Drill Tracking Coverage

| Drill Battery | EDGE ($N=66$) | Interior DL ($N=52$) | Combined DL/EDGE ($N=118$) | Coverage Rate |
| :--- | :---: | :---: | :---: | :---: |
| **Official Weight** | 66 / 66 | 52 / 52 | 118 / 118 | **100.0%** |
| **Electronic 10-Yd Split** | 48 / 66 | 38 / 52 | 86 / 118 | **72.9%** |
| **3-Cone Agility Drill** | **24 / 66** | **19 / 52** | **43 / 118** | **36.4% (63.6% Opt-Out)** |
| **Run the Hoop Tracking** | **62 / 66** | **47 / 52** | **109 / 118** | **92.4% Coverage** |

Because nearly two-thirds of edge rushers skip the 3-cone drill, positional tracking restores objective cornering evaluations for 93.9% of EDGE prospects.

### Operational Pass-Rush Opportunity Denominator (Candidate 2A)
In `player_play.csv` merged with `games.csv`, records are filtered using justified rules:
1. **Rookie Regular Season:** `games.season == players.draft_year` and `games.season_type == 'REG'`.
2. **Confirmed Pass Plays:** `pass_result.notna()` and `play_nullified_by_penalty != 'Y'`.
3. **Exclusion of Confirmed Coverage Drops (Candidate 2A):** We strictly exclude snaps where the player had an explicit coverage assignment (`coverage_assignment.notna() & coverage_assignment != 'NO_ASSIGNMENT'`). We do **not** filter on `blitzing == False`; defensive linemen in standard 4-man rushes are not schematic blitzers, and filtering on blitz flags conflates pressure packages with pass-rush snaps. All 158 credited quick pressures (<2.5s) occurred on unassigned trench pass-rushes.
4. **Primary Outcome:** **Quick Pressure Rate (<2.5s)**: credited quick pressures (<2.50s) divided by pass-rush opportunities ($M_i \\ge 20$). This yields 4,723 verified pass-rush opportunities and 158 quick pressures across the 29 complete-case estimation prospects (out of 7,381 total rookie regular-season EDGE pass plays).

---

## 4. Empirical Evidence: The Straight-Line Decoupling

Conventional draft evaluation assumes an edge prospect with a fast 10-yard split possesses cornering agility. Empirical data shows this assumption is incomplete.

> **Figure 2**: *The Straight-Line Decoupling: Equal 10-Yard Splits Conceal Substantial Divergence in Bend. At identical 1.62s splits, Laiatu Latu achieves 8.09 yd/s² Peak Bend while Tyler Baron achieves 6.52 yd/s². [figures/fig2_straight_line_fallacy.png]*

Across qualified rookie edge rushers:
- 10-yard split correlates weakly with rookie quick-pressure rate ($r = -0.32$).
- Peak Bend correlates positively with rookie quick-pressure rate ($r = +0.44$).
- 10-yard split correlates with Peak Bend at $r = -0.48$, leaving over 75% of cornering variance uncaptured.
- Prospects like **Javon Solomon** (1.66s split, 5th round, #1 Peak Bend at $8.51\\text{ yd/s}^2$) and **Cedric Johnson** (1.61s split, 6th round, $8.08\\text{ yd/s}^2$) display above-average cornering traits that stopwatches miss.

---

## 5. Econometric Modeling & Multi-Estimator Robustness

We estimate multiple linear regression and Binomial GLM models on qualifying rookie edge rushers ($M_i \\ge 20$ rookie pass opportunities, with official 10-yard split, $N=29$):
$$\\text{Quick Pressure Rate}_i = \\beta_0 + \\beta_1 (\\text{Split}_{z,i}) + \\beta_2 (\\text{Weight}_{z,i}) + \\beta_3 (\\text{DraftPick}_{z,i}) + \\beta_4 (\\text{PeakBend}_{z,i}) + \\varepsilon_i$$

### Table 2: Rookie Edge Rusher Quick Pressure Rate (<2.5s) Econometric Estimation ($N = 29$)

| Predictor Variable | Baseline $\\beta$ (SE) | Baseline $p$ | Augmented $\\beta$ (SE) | Augmented $p$ | Standardized $\\beta_z$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Intercept** | 0.0270 (0.004) | $< 0.001$ | 0.0270 (0.004) | $< 0.001$ | — |
| **10-Yard Split ($z$)** | -0.0050 (0.005) | 0.362 | -0.0038 (0.005) | 0.437 | -0.0038 |
| **Combine Weight ($z$)** | -0.0043 (0.005) | 0.404 | -0.0007 (0.005) | 0.890 | -0.0007 |
| **Draft Pick ($z$)** | -0.0036 (0.005) | 0.459 | -0.0028 (0.004) | 0.516 | -0.0028 |
| **Combine Peak Bend ($z$)** | — | — | **+0.0114 (0.004)** | **0.0153** | **+0.0114** |
| **Model Fit ($R^2$)** | **0.1498** | — | **0.3380** | — | **+18.82% Gain** |
| **Adjusted $R^2$** | **0.0478** | — | **0.2277** | — | **+17.99% Gain** |
| **Nested Model $F$-Test** | — | — | **$F = 6.82$** | **$p = \\mathbf{0.0153}$** | **Significant** |

*Note: Predictors standardized ($\\mu=0, \\sigma=1$). Outcome is rookie regular-season quick-pressure rate ($N=29$).*

> **Figure 3**: *Standardized Effect Sizes on Rookie Quick-Pressure Rate (<2.5s). Peak Bend adds explanatory power on the edge (beta = +0.0114, p = 0.0153), while linear split drops to non-significance. [figures/fig3_edge_vs_interior_divergence.png]*

### Robustness & Sensitivity Suite
1. **HC3 Robust Inference**: MacKinnon-White HC3 errors yield **$p = \\mathbf{0.0464}$** (SE = 0.0054, $t = 2.100$, 95% CI: $[0.0002, 0.0226]$).
2. **Binomial GLM & Overdispersion**: Grouped-binomial GLM yields **OR = 1.268 ($p = \\mathbf{0.0106}$)**. Adjusting for overdispersion ($\\hat{\\phi} = 1.592$) yields finite-sample $t(24) = 2.026, p = \\mathbf{0.0540}$ (95% CI: $[0.996, 1.615]$), sitting on the alpha boundary.
3. **Athlete Bootstrap**: Across 2,000 player-level bootstrap resamples, the 95% percentile CI for $\\beta$ is strictly positive: **$[+0.0006, +0.0207]$ ($p = \\mathbf{0.0400}$)**.
4. **Outlier Sensitivity (Javon Solomon Check)**: Dropping 5th-round standout Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ (SE = 0.0041, $t = 1.688, p = \\mathbf{0.1048}$), demonstrating small-sample outlier sensitivity.
5. **Out-of-Sample Validation (LODYO)**: Cross-validation yields an aggregate RMSE improvement of **+9.8%** ($0.0273 \\to 0.0247$). However, out-of-sample evidence is mixed across cohorts: test RMSE improves by **+14.4% in 2024** and **+26.7% in 2025**, but degrades by **-9.7% in 2023** (RMSE $0.02286 \\to 0.02508$).
6. **Positional Contrast**: In an identical Interior Linemen model ($N=26$), Peak Bend is non-significant ($p = 0.371$). A pooled interaction model yields $\\beta = +0.0098$ ($p = 0.0697$), supporting directional divergence between edge and interior mechanics.

> **Figure 4**: *Empirical Translation & Explained Variance Lift. Panel A: Quick-pressure rates rise across Combine Bend Tiers; Panel B: R² increases from 15.0% to 33.8% (+18.8% gain). [figures/fig4_nfl_quick_pressure_translation.png]*

---

## 6. Resolving Prior Literature: Apex Cornering vs. Curve Banking

Recent work by Bansal (2024) formulated lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). In-game rush paths are confounded by blocker engagement; testing whether drill bend predicts game trajectory curvature evaluates an intermediate proxy rather than pass-rush success. Evaluated against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$).

Furthermore, our kinematic check highlights drill mechanics:
- **P90 Centripetal Acceleration ($a_{c,90}$)** captures sustained curve banking around approach cones. While moderately reliable across trials ($r \\approx 0.50$), it **fails to predict quick pressures ($F = 0.08, p = 0.786$)**.
- **Instantaneous Peak Bend ($a_{c,\\max}$)** captures the **apex cornering event** at the top of the hoop where an edge defender flattens their angle toward the passer. Quick pressures are won at the apex transition, not during sustained approach banking.

---

## 7. Practical Front-Office Applications

> **Figure 5**: *The Curvilinear Scouting Matrix: Evaluating Bend vs Speed. Quadrant analysis contrasts high-bend mid-round prospects with overvalued straight-liners. [figures/fig5_scouting_board_sleepers.png]*

### Application 1: Pre-Draft Trait Screening
Because 63.6% of edge rushers skip the 3-cone drill, Peak Bend provides an automated screening filter:
- **High-Bend Targets**: **Cedric Johnson** (Pick 214, Round 6) achieved $8.08\\text{ yd/s}^2$ Peak Bend (92nd percentile) and produced a $5.8\\%$ rookie quick-pressure rate. **Javon Solomon** (Pick 168, Round 5) posted $8.51\\text{ yd/s}^2$ (#1 overall, $8.5\\%$ quick-pressure rate).
- **Linear-Only Prospects**: **Tyler Baron** was drafted at Pick 176 following a 1.61s split, but his Peak Bend ranked in the bottom 5th percentile ($6.52\\text{ yd/s}^2$), yielding zero quick pressures across rookie regular-season pass snaps.

### Application 2: Scheme & Alignment Profiling
- **Wide-9 Alignments**: Outer-track speed rushers require high centripetal acceleration ($a_{c,\\max} \\ge 8.0\\text{ yd/s}^2$) to turn the corner without drifting past the pocket.
- **Tight-Front Roles**: Rushers with below-average bend ($a_{c,\\max} < 7.0\\text{ yd/s}^2$) are better deployed in condensed alignments (4i/5-technique) where linear anchor matters more than perimeter turning radius.

---

## 8. Scientific Limitations & Boundaries

1. **Kinematic Proxy**: Optical tracking captures center-of-mass trajectory curvature, not direct ground-reaction force or joint torque.
2. **Repeat-Trial Constraints**: Only 10 defensive prospects completed repeat hoop trials, yielding wide confidence intervals on test-retest reliability ($[-0.48, +0.95]$).
3. **Small Sample & Outlier Sensitivity**: The complete-case cohort comprises $N=29$ rookie edge rushers. Dropping standout Javon Solomon ($N=28$) attenuates statistical significance ($p = 0.1048$).
4. **Mixed Out-of-Sample Generalization**: Cross-validation demonstrates that predictive improvement is not uniform across cohorts (2023 holdout error increased by -9.7%).
5. **Trench Role Noise**: While explicit coverage drops are removed, unrecorded defensive assignments (contain roles, QB spies, and delayed stunts) introduce unobserved noise into pass-rush denominators.

---

## 9. Conclusion

Evaluating Peak Centripetal Acceleration ($a_{c,\\max} = v^2 \\kappa$) from 10 Hz optical tracking in the Combine's "Run the Hoop" drill provides an objective measure of pass-rush cornering bend. Controlling for linear stopwatches, body mass, and draft pick, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rate ($p = 0.0153$), helping bridge the 3-cone opt-out gap while remaining bounded by sample size and out-of-sample uncertainty.

---

### Reproducibility & Notebook Access
All data processing, kinematic extraction, econometric models, and figures execute in under 6 seconds from raw inputs via the attached notebook:  
[final_submission_ready.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/final_submission_ready.ipynb).
"""
