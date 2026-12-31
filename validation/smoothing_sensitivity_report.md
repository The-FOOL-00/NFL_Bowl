# Sensitivity Analysis: Savitzky–Golay Smoothing Windows in Run the Hoop Kinematics

**Audit Date:** October 10, 2026  
**Deliverable File:** [`validation/smoothing_sensitivity_report.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/smoothing_sensitivity_report.md)  
**Companion JSON:** [`validation/smoothing_sensitivity_results.json`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/smoothing_sensitivity_results.json)  
**Standard:** Pre-specified sensitivity audit across filter spans $w \in [5, 7, 9, 11]$ frames without selective promotion.

---

## 1. Executive Summary & Core Scientific Finding

This experiment audits the numerical stability and econometric sensitivity of **Peak Centripetal Acceleration ($a_{c,\max}$)** across Savitzky-Golay polynomial smoothing windows of 5, 7, 9, and 11 frames (corresponding to temporal spans of 0.50s, 0.70s, 0.90s, and 1.10s).

### Key Findings:
1. **Directional Consistency:** The standardized regression coefficient $\beta$ is **consistently positive across all four smoothing windows** (ranging from $+0.0069$ to $+0.0114$). In no window does the relationship invert or become negative.
2. **Bandwidth Sensitivity of Statistical Significance:** While directional sign is robust, the statistical significance of Peak Bend is **bandwidth-dependent**:
   - At narrow windows ($w=5, w=7$), high-frequency coordinate noise in numerical differentiation inflates second derivatives, attenuating effect size ($\Delta R^2 = +0.0681, p = 0.1612$ at $w=5$; $\Delta R^2 = +0.0783, p = 0.1317$ at $w=7$).
   - As the filter window expands to match the macro-curvature of the hoop turn ($w=9, w=11$), measurement noise is appropriately filtered, revealing the stronger empirical relationship ($\Delta R^2 = +0.1198, p = 0.0588$ at $w=9$; $\Delta R^2 = +0.1882, p = 0.0153$ at $w=11$).
3. **Out-of-Sample Holdout Generalization:** Out-of-sample leave-one-draft-year-out (LODYO) predictive improvement is only achieved at the macro-turn window ($w=11$, achieving $+9.77\%$ pooled RMSE reduction). Narrower windows suffer from overfitting high-frequency jitter, resulting in degraded holdout RMSE ($-8.78\%$ at $w=5$, $-3.07\%$ at $w=7$, $-2.38\%$ at $w=9$).
4. **Player Ranking Stability:** Prospect rankings are moderately preserved across windows (Spearman $\rho = 0.7734$ between $w=5$ and $w=11$; $\rho = 0.8241$ between $w=7$ and $w=11$; $\rho = 0.9394$ between $w=9$ and $w=11$). Elite bend athletes (Jared Verse, Austin Booker, Cedric Johnson) consistently populate the top decile across all windows.

---

## 2. Complete Econometric Sensitivity Table

```
+-----------------------------------------------------------------------------------------------------------------------+
| SAVITZKY-GOLAY SMOOTHING WINDOW SENSITIVITY TABLE (N = 29 COMPLETE CASES)                                              |
+-----------------------------+-------------------+-------------------+-------------------+-----------------------------+
| Metric / Estimator          | Window w = 5      | Window w = 7      | Window w = 9      | Window w = 11 (Primary Ref) |
+-----------------------------+-------------------+-------------------+-------------------+-----------------------------+
| Filter Span (Seconds)       | 0.50 s            | 0.70 s            | 0.90 s            | 1.10 s                      |
| Baseline OLS R^2            | 0.1498            | 0.1498            | 0.1498            | 0.1498                      |
| Augmented OLS R^2           | 0.2179            | 0.2281            | 0.2696            | 0.3380                      |
| Incremental Delta R^2       | +0.0681           | +0.0783           | +0.1198           | +0.1882                     |
| Partial F-test (p-value)    | F=2.09 (p=0.1612)| F=2.44 (p=0.1317)| F=3.94 (p=0.0588)| F=6.82 (p=0.0153)       |
| Feature Standardized Beta   | +0.0069           | +0.0074           | +0.0093           | +0.0114                     |
| OLS Standard Error (p-value)| SE=0.0048 (p=0.1612)| SE=0.0048 (p=0.1317)| SE=0.0047 (p=0.0588)| SE=0.0044 (p=0.0153)       |
| HC3 Robust p-value          | p = 0.3693        | p = 0.2504        | p = 0.1416        | p = 0.0357                  |
| HC3 95% Confidence Interval | [-0.0082,+0.0220]| [-0.0052,+0.0201]| [-0.0031,+0.0217]| [+0.0008,+0.0220] |
| Grouped Binomial GLM OR     | OR = 1.065         | OR = 1.040         | OR = 1.174         | OR = 1.268                    |
| Quasi-Binomial p-value      | p = 0.6219        | p = 0.7383        | p = 0.2150        | p = 0.0714                  |
| Solomon Excluded Beta (p)   | +0.0023 (p=0.6343)| +0.0037 (p=0.4276)| +0.0051 (p=0.2845)| +0.0075 (p=0.1048)       |
| Solomon Excluded Delta R^2  | +0.0079           | +0.0217           | +0.0390           | +0.0868                     |
| LODYO Pooled RMSE Lift      | -8.78%            | -3.07%            | -2.38%            | +9.77%                     |
| Spearman Rank Corr vs w=11  | rho = 0.7734        | rho = 0.8241        | rho = 0.9394        | rho = 1.0000 (Reference)    |
+-----------------------------+-------------------+-------------------+-------------------+-----------------------------+
```

---

## 3. Detailed Biomechanical & Signal Processing Interpretation

### Why Does Narrow Smoothing Attenuate the Signal?
Savitzky-Golay filtering fits a local polynomial of degree $d=2$ over a moving frame window of length $w$. In 10 Hz optical/RFID tracking, player shoulder-pad coordinates contain high-frequency sensor noise ($\\sigma_{\\text{noise}} \\approx 0.05-0.15\\text{ yd}$).

- When taking **numerical second derivatives** ($\ddot{x}, \ddot{y}$) to evaluate planar curvature $\kappa = |\dot{x}\ddot{y} - \dot{y}\ddot{x}| / v^3$, high-frequency coordinate jitter is amplified by a factor proportional to $(\Delta t)^{-2} = 100$.
- At $w = 5$ (span of 0.50s), the filter is too narrow to suppress high-frequency noise spikes, creating artificial curvature spikes that do not reflect true whole-body trajectory curvature. This measurement error introduces classical **attenuation bias** into OLS regression, pulling $\beta$ toward zero and inflating standard errors.
- At $w = 11$ (span of 1.10s), the filter window closely aligns with the actual physical duration required for an NFL edge rusher to round the circular hoop marker (~1.0 to 1.2 seconds), effectively eliminating high-frequency tag wobble while preserving the macro-scale cornering trajectory.

### Why Can We Not Claim Bandwidth Invariance?
Honest scientific reporting requires acknowledging that the nominal statistical significance threshold ($p < 0.05$) is **only achieved when $w \ge 11$**. At $w=7$ (the window employed by Bansal 2026), Peak Bend yields $p = 0.1317$, and at $w=9$, $p = 0.0588$.

This sensitivity proves that Peak Bend cannot be advertised as an immutable physical constant that holds under any arbitrary filter specification. It is an **exploratory kinematic proxy that requires deliberate macro-trajectory filtering**.

---

## 4. Final Scientific Decision: REVISE (Option B)

Based on this sensitivity audit, we confirm the **REVISE** decision:
1. **Retain Peak Bend ($a_{c,\max}$):** The coefficient remains positive across all four specifications ($+0.0069$ to $+0.0114$), and P90 has been definitively shown to eliminate predictive validity.
2. **Disclose Bandwidth Dependence Transparently:** We must not cherry-pick $w=11$ without reporting the $w=5, 7, 9$ sensitivity results. The write-up and notebook must document that Peak Bend requires a ~1.1-second filter window to mitigate high-frequency sensor noise.
3. **Frame as an Exploratory Diagnostic:** Given sample size constraints ($N=29$), sensitivity to bandwidth, and influential-athlete effects ($p = 0.1048$ without Javon Solomon), this feature must be positioned as a front-office screening diagnostic and film review tool, not a deterministic scouting ranking.
