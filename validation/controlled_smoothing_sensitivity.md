# Controlled Smoothing Window Validity Gate: Peak Bend Kinematics

**Audit Date:** October 10, 2026  
**Deliverable File:** [`validation/controlled_smoothing_sensitivity.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/controlled_smoothing_sensitivity.md)  
**Machine-Readable Companion:** [`validation/controlled_smoothing_sensitivity.json`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/controlled_smoothing_sensitivity.json)  
**Execution Script:** [`src/experiments/controlled_smoothing_sensitivity.py`](file:///c:/Users/Sundareswaran/NFL_Bowl/src/experiments/controlled_smoothing_sensitivity.py)  
**Scientific Decision:** **REVISE**

---

## 1. Executive Summary & Core Scientific Assessment

This validity gate establishes whether the empirical association between rookie EDGE pass-rush quick-pressure production and **Peak Centripetal Acceleration ($a_{c,\max}$)** in `RUN_THE_HOOP_DRILL` is genuinely stable across smoothing window choices under a **strictly controlled ceteris-paribus design**.

### Critical Audit Findings:

1. **The Historically Specified Primary Method Was Direct Savitzky–Golay Derivatives at $w = 7$ Frames:**  
   In the frozen research plan ([`validation/frozen_analysis_plan.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/frozen_analysis_plan.md), Section 2), the complete feature-extraction procedure was specified prior to outcome inspection:
   - **Filter Span:** $w = 7$ frames ($0.60\text{s}$ elapsed between endpoint samples; 7 samples at 10 Hz), adapted directly from Bansal (2026).
   - **Differentiation:** Direct Savitzky–Golay polynomial derivative evaluation (`savgol_filter` with `deriv=1` and `deriv=2`).
   - **Thresholding:** Low-speed frame mask ($v \ge 1.5\text{ yd/s}$) and denominator regularization $\max(v^2, 0.25)^{1.5}$.
   - **Repetition Aggregation:** Arithmetic mean across recorded valid attempts.
   - **Outcome Denominator:** Candidate 2A (Pass plays excluding explicit coverage drops, $4,723$ pass-rush opportunities, $158$ quick pressures).  
   **Scientifically, this frozen specification ($w = 7$, direct derivatives) must remain the primary benchmark.** Window $w = 11$ was introduced in exploratory code and yields the strongest empirical result, but cannot be retroactively promoted to the primary specification without committing specification HARKing.

2. **Accurate Assessment of Primary Model Uncertainty and Out-of-Sample Performance:**  
   The pre-specified seven-sample model estimated a positive association between Peak Bend and rookie quick-pressure rate beyond the selected controls, but uncertainty was substantial and the association did not reach conventional significance under the reported robust and quasi-binomial tests. Pooled leave-one-draft-year-out RMSE was 5.05% worse than the baseline. Results are exploratory and do not establish a reliable predictive advantage.
   - At the primary benchmark ($w = 7$, direct polynomial derivatives): $\Delta R^2 = +0.0854, F = 2.68, p = 0.1146$ (OLS), $p = 0.2709$ (HC3 robust $t_{24}$), $p = 0.6068$ (Quasi-Binomial $t_{24}$).
   - Negative RMSE improvement indicates degraded out-of-sample prediction. Under the primary specification, out-of-sample prediction error worsened in both 2023 ($-3.18\%$) and 2024 ($-10.20\%$), while improving only in 2025 ($+12.97\%$), producing a pooled RMSE degradation of $-5.05\%$.
   - Out-of-sample prediction error improved in both 2024 and 2025 **only under post-hoc wider-window sensitivity specifications** ($w = 9$ and $w = 11$), while the 2023 draft class degraded across every window specification.

3. **Directional Stability Is Preserved Across All Windows:**  
   Under strict ceteris-paribus control, the standardized regression slope $\beta$ is **consistently positive across all four window spans** ($w \in [5, 7, 9, 11]$), ranging from $+0.0074$ to $+0.0105$ under the primary direct derivative pipeline, and $+0.0069$ to $+0.0114$ under the gradient-based sensitivity pipeline. In no specification does the slope invert or attenuate to zero.

4. **Statistical Significance Is Strongly Bandwidth-Dependent:**  
   While directionally stable, **nominal statistical significance ($p < 0.05$) is only achieved at the widest window ($w = 11$)**:
   - At the primary benchmark ($w = 7$): $p = 0.1146$ (OLS), $p = 0.2709$ (HC3), $p = 0.6068$ (Quasi-Binomial).
   - At the sensitivity window ($w = 11$): $\Delta R^2 = +0.1624, F = 5.67, p = 0.0256$ (OLS), $p = 0.0846$ (HC3 robust $t_{24}$), $p = 0.0460$ (Quasi-Binomial $t_{24}$).
   - Under the gradient sensitivity pipeline at $w=11$, HC3 significance is borderline ($p = 0.0464$) and quasi-binomial crosses alpha ($p = 0.0540$).

5. **Extreme Sensitivity to Influential Athletes (Javon Solomon):**  
   Across all smoothing windows and derivative procedures, dropping 5th-round outlier Javon Solomon ($N=28$) eliminates statistical significance ($p = 0.4665$ at primary $w=7$; $p = 0.1860$ at $w=11$ direct derivatives; $p = 0.1048$ at $w=11$ gradient).

6. **Corrected Measurement Duration Terminology:**  
   - An $N$-sample window at 10 Hz spans $(N-1) \times 0.10\text{s}$ of elapsed time between endpoint timestamps: $w = 5$ spans $0.40\text{s}$, $w = 7$ spans $0.60\text{s}$, $w = 9$ spans $0.80\text{s}$, and $w = 11$ spans $1.00\text{s}$.
   - The tracked metric of frames satisfying $a_c \ge 3.0\text{ yd/s}^2$ measures **cumulative above-threshold frame time** across the attempt (median 4.60s, range 3.60s to 5.30s). Total recorded attempt duration is median 7.50s (range 6.30s to 9.50s). Without formal entry/exit boundary line segmentation, this represents cumulative threshold time, not the proven duration of an isolated continuous cornering manoeuvre.

---

## 2. Historically Pre-Specified Primary Method Results Table

The table below presents the full results for the **historically pre-specified primary pipeline** (direct Savitzky-Golay quadratic polynomial derivatives `savgol_filter deriv=1/2`, $v \ge 1.5\text{ yd/s}$ speed mask, denominator regularization $\max(v^2, 0.25)^{1.5}$, arithmetic mean aggregation across attempts) evaluated on the fixed $N=29$ complete-case EDGE cohort:

```
+-----------------------------------------------------------------------------------------------------------------------+
| HISTORICALLY SPECIFIED PRIMARY METHOD (DIRECT SAVITZKY-GOLAY POLYNOMIAL DERIVATIVES, SPEED MASK, N=29)                |
+-----------------------------+-------------------+-----------------------------+-------------------+-------------------+
| Metric / Estimator          | Window w = 5      | Window w = 7 (PRIMARY SPEC) | Window w = 9      | Window w = 11     |
+-----------------------------+-------------------+-----------------------------+-------------------+-------------------+
| Number of Samples           | 5 samples         | 7 samples                   | 9 samples         | 11 samples        |
| Elapsed Time Span           | 0.40 s            | 0.60 s                      | 0.80 s            | 1.00 s            |
| Baseline OLS R^2            | 0.1498            | 0.1498                      | 0.1498            | 0.1498            |
| Augmented OLS R^2           | 0.2278            | 0.2352                      | 0.2743            | 0.3122            |
| Incremental Delta R^2       | +0.0780           | +0.0854                     | +0.1245           | +0.1624           |
| Partial F-test (p-value)    | F=2.43 (p=0.1325)| F=2.68 (p=0.1146)          | F=4.12 (p=0.0537)| F=5.67 (p=0.0256) |
| Standardized Beta           | +0.0074           | +0.0077                     | +0.0094           | +0.0105           |
| OLS Standard Error          | 0.0047            | 0.0047                      | 0.0046            | 0.0044            |
| OLS 95% Confidence Interval | [-0.0024,+0.0172]| [-0.0020,+0.0174]           | [-0.0002,+0.0190]| [+0.0014,+0.0196] |
| HC3 Robust SE (use_t=True)  | 0.0068            | 0.0069                      | 0.0064            | 0.0058            |
| HC3 Robust t-stat (df=24)   | t = +1.075        | t = +1.127                  | t = +1.471        | t = +1.799        |
| HC3 Robust p-value (t24)    | p = 0.2933        | p = 0.2709                  | p = 0.1543        | p = 0.0846        |
| HC3 95% Confidence Interval | [-0.0068,+0.0215]| [-0.0064,+0.0219]           | [-0.0038,+0.0227]| [-0.0015,+0.0226] |
| Grouped Binomial Odds Ratio | OR = 1.112        | OR = 1.061                  | OR = 1.212        | OR = 1.301        |
| Binomial GLM p-value        | p = 0.2331        | p = 0.4719                  | p = 0.0458        | p = 0.0079        |
| Pearson Overdispersion phi  | phi = 1.8526      | phi = 1.9034                | phi = 1.7120      | phi = 1.5917      |
| Quasi-Binomial t-stat (t24) | t = +0.876        | t = +0.521                  | t = +1.526        | t = +2.105        |
| Quasi-Binomial p-value (t24)| p = 0.3897        | p = 0.6068                  | p = 0.1400        | p = 0.0460        |
| Solomon Excluded Beta (N=28)| +0.0031           | +0.0033                     | +0.0048           | +0.0058           |
| Solomon Excluded p-value    | p = 0.4785        | p = 0.4665                  | p = 0.2835        | p = 0.1860        |
| Solomon Excluded Delta R^2  | +0.0174           | +0.0183                     | +0.0392           | +0.0588           |
| LODYO 2023 Lift (N=10)      | -12.85%           | -3.18%                      | -19.06%           | -15.93%           |
| LODYO 2024 Lift (N=12)      | -12.72%           | -10.20%                     | +3.74%            | +9.79%            |
| LODYO 2025 Lift (N=7)       | +11.34%           | +12.97%                     | +21.60%           | +25.86%           |
| LODYO Pooled RMSE Lift      | -9.18%            | -5.05%                      | +0.30%            | +5.21%            |
| Spearman Rank vs w=7        | rho = 0.8591       | rho = 1.0000 (Ref)          | rho = 0.8990       | rho = 0.7857      |
| Spearman Rank vs w=11       | rho = 0.6640       | rho = 0.7857                | rho = 0.9389       | rho = 1.0000 (Ref)|
+-----------------------------+-------------------+-----------------------------+-------------------+-------------------+
```

---

## 3. Sensitivity Method Results Table (Coordinate Smoothing + Central Differences)

The table below presents the alternative pipeline implementing Savitzky-Golay coordinate smoothing with central differences (`np.gradient`), keeping all other definitions identical (including the $v \ge 1.5\text{ yd/s}$ speed mask):

```
+-----------------------------------------------------------------------------------------------------------------------+
| SENSITIVITY METHOD: SAVITZKY-GOLAY COORDINATE SMOOTHING + CENTRAL DIFFERENCES (NP.GRADIENT, N=29)                      |
+-----------------------------+-------------------+-----------------------------+-------------------+-------------------+
| Metric / Estimator          | Window w = 5      | Window w = 7 (PRIMARY SPEC) | Window w = 9      | Window w = 11     |
+-----------------------------+-------------------+-----------------------------+-------------------+-------------------+
| Number of Samples           | 5 samples         | 7 samples                   | 9 samples         | 11 samples        |
| Elapsed Time Span           | 0.40 s            | 0.60 s                      | 0.80 s            | 1.00 s            |
| Baseline OLS R^2            | 0.1498            | 0.1498                      | 0.1498            | 0.1498            |
| Augmented OLS R^2           | 0.2179            | 0.2281                      | 0.2696            | 0.3380            |
| Incremental Delta R^2       | +0.0681           | +0.0783                     | +0.1198           | +0.1882           |
| Partial F-test (p-value)    | F=2.09 (p=0.1612)| F=2.44 (p=0.1317)          | F=3.94 (p=0.0588)| F=6.82 (p=0.0153) |
| Standardized Beta           | +0.0069           | +0.0074                     | +0.0093           | +0.0114           |
| OLS Standard Error          | 0.0048            | 0.0048                      | 0.0047            | 0.0044            |
| OLS 95% Confidence Interval | [-0.0030,+0.0167]| [-0.0025,+0.0172]           | [-0.0003,+0.0190]| [+0.0024,+0.0204] |
| HC3 Robust SE (use_t=True)  | 0.0077            | 0.0065                      | 0.0063            | 0.0054            |
| HC3 Robust t-stat (df=24)   | t = +0.898        | t = +1.149                  | t = +1.470        | t = +2.100        |
| HC3 Robust p-value (t24)    | p = 0.3783        | p = 0.2617                  | p = 0.1546        | p = 0.0464        |
| HC3 95% Confidence Interval | [-0.0090,+0.0228]| [-0.0059,+0.0208]           | [-0.0038,+0.0224]| [+0.0002,+0.0226] |
| Grouped Binomial Odds Ratio | OR = 1.065        | OR = 1.040                  | OR = 1.174        | OR = 1.268        |
| Binomial GLM p-value        | p = 0.4704        | p = 0.6243                  | p = 0.0734        | p = 0.0106        |
| Pearson Overdispersion phi  | phi = 1.9109      | phi = 1.9329                | phi = 1.7323      | phi = 1.5920      |
| Quasi-Binomial t-stat (t24) | t = +0.522        | t = +0.352                  | t = +1.360        | t = +2.026        |
| Quasi-Binomial p-value (t24)| p = 0.6064        | p = 0.7277                  | p = 0.1864        | p = 0.0540        |
| Solomon Excluded Beta (N=28)| +0.0021           | +0.0036                     | +0.0048           | +0.0070           |
| Solomon Excluded p-value    | p = 0.6343        | p = 0.4276                  | p = 0.2845        | p = 0.1048        |
| Solomon Excluded Delta R^2  | +0.0079           | +0.0217                     | +0.0390           | +0.0868           |
| LODYO 2023 Lift (N=10)      | -7.80%            | +0.61%                      | -15.08%           | -9.69%            |
| LODYO 2024 Lift (N=12)      | -13.53%           | -8.13%                      | -1.93%            | +14.42%           |
| LODYO 2025 Lift (N=7)       | +8.91%            | +11.49%                     | +17.83%           | +26.65%           |
| LODYO Pooled RMSE Lift      | -8.78%            | -3.07%                      | -2.38%            | +9.77%            |
| Spearman Rank vs w=7        | rho = 0.9069       | rho = 1.0000 (Ref)          | rho = 0.9424       | rho = 0.8241      |
| Spearman Rank vs w=11       | rho = 0.7734       | rho = 0.8241                | rho = 0.9394       | rho = 1.0000 (Ref)|
+-----------------------------+-------------------+-----------------------------+-------------------+-------------------+
```

---

## 4. Speed-Mask Controlled Reconciliation & Differentiation Estimators

### Strict Ceteris-Paribus Comparison
Both derivative pipelines in Table 1 (direct polynomial derivatives) and Table 2 (coordinate smoothing with central differences) apply the **identical valid-speed mask ($v \ge 1.5\text{ yd/s}$)** and denominator regularization $\max(v^2, 0.25)^{1.5}$ to evaluate Peak Bend ($a_{c,\max}$). Holding the speed mask constant isolates the numerical derivative estimator:
1. **Direct Polynomial Derivatives:** Evaluates the continuous derivative analytically from the local quadratic polynomial at the window center.
2. **Central Differences:** Smooths coordinates first, then applies finite difference stencils. This introduces secondary numerical low-pass filtering, slightly altering peak curvature (e.g. at $w=11$, standardized $\beta$ is $+0.0105$ under direct derivatives vs. $+0.0114$ under gradient).

### Exact Historical Unmasked Pipeline Check
An audit of the early exploratory extraction code (`src/extract_bend_kinematics.py:L84`, which took `np.max(a_c)` over all frames) was conducted across all 119 attempts. In **119 out of 119 attempts (100.0%)**, the unmasked and masked maxima are numerically identical. Peak centripetal acceleration occurs during active cornering ($v \in [4.0, 7.5]\text{ yd/s} \gg 1.5\text{ yd/s}$), and denominator regularization prevents zero-velocity spikes. Thus, the masked gradient sensitivity pipeline serves simultaneously as a ceteris-paribus comparator and an exact reproduction of the unmasked peak values.

---

## 5. Measurement Quality Control (QC): Timestamp Regularity & Boundary Peaks

The timestamp and trajectory-boundary diagnostics found no irregular sampling intervals or primary-window boundary maxima under the specified checks. These findings do not establish coordinate accuracy, test–retest reliability, or predictive validity.

### 5.1 Timestamp Regularity Audit
Direct Savitzky–Golay convolution filters and finite difference operators assume a regular temporal grid. Tracking timestamps in `combine_tracking.csv` were audited across all 119 recorded attempts and explicitly across the 33 attempts belonging to the 29 outcome-cohort athletes:
- **Outcome-Cohort Attempts ($N=33$ attempts, 29 athletes):**
  - **Adjacent Interval Count:** 2,427 intervals.
  - **Percentage within $0.100 \pm 0.001\text{s}$:** **100.0000%** (2,427 of 2,427).
  - **Gaps ($> 0.11\text{s}$):** 0.
  - **Short Intervals ($< 0.09\text{s}$):** 0.
  - **Duplicate Timestamps ($== 0.0\text{s}$):** 0.
  - **Minimum Interval:** 0.1000s.
  - **Median Interval:** 0.1000s.
  - **Maximum Interval:** 0.1000s.
- **All Recorded Attempts ($N=119$ attempts, 109 prospects):**
  - **Adjacent Interval Count:** 9,001 intervals.
  - **Percentage within $0.100 \pm 0.001\text{s}$:** **100.0000%** (9,001 of 9,001).
  - **Gaps ($> 0.11\text{s}$):** 0.
  - **Short Intervals ($< 0.09\text{s}$):** 0.
  - **Duplicate Timestamps ($== 0.0\text{s}$):** 0.
  - **Minimum Interval:** 0.1000s.
  - **Median Interval:** 0.1000s.
  - **Maximum Interval:** 0.1000s.
- **Diagnostic Scope & Limitations:** The tracking timestamps strictly exhibit regular 10 Hz sampling intervals ($\Delta t = 0.100\text{s}$) across all recorded attempts and cohort attempts. This diagnostic establishes only that the nominal temporal sampling grid is uniform, verifying the uniform-grid mathematical assumption required for Savitzky–Golay convolution filters. It does not establish the absence of optical coordinate sensor noise, pre-logging filtering, or coordinate interpolation.

### 5.2 Trajectory-Boundary Peaks Audit
Savitzky–Golay filtering near trajectory boundaries can suffer from asymmetric window truncation artifacts. For each drill attempt, the frame index of maximum valid centripetal acceleration was compared against window endpoints:
- **Primary Specification ($w = 7$, Half-Window = 3 frames):**
  - **All Attempts ($N=119$):** **0 out of 119 attempts (0.0%)** exhibited a maximum within 3 frames of either endpoint.
  - **Cohort Attempts ($N=33$):** **0 out of 33 attempts (0.0%)** exhibited a boundary maximum.
  - **Relative Trajectory Position:** Maxima occurred at a mean relative position of 0.678 and a median of **0.827** (Cohort: mean 0.759, median **0.836**).
- **Other Windows:**
  - $w = 5$ (half-window = 2): 0 / 119 (0.0%) boundary peaks (Cohort: 0 / 33, 0.0%).
  - $w = 9$ (half-window = 4): 0 / 119 (0.0%) boundary peaks (Cohort: 0 / 33, 0.0%).
  - $w = 11$ (half-window = 5): 1 / 119 (0.8%) boundary peak (Cohort: 1 / 33, 3.0%).
- **Boundary Diagnostic Scope:** Under the pre-specified seven-frame specification, exactly 0 out of 119 attempts overall (0.0%) and 0 out of 33 cohort attempts (0.0%) had maximum centripetal acceleration within the defined 3-frame boundary regions. Maxima occurred at a median relative trajectory position of 82.7% overall (83.6% in cohort attempts). The timestamp and trajectory-boundary diagnostics found no irregular sampling intervals or primary-window boundary maxima under the specified checks. These findings do not establish coordinate accuracy, test–retest reliability, or predictive validity.

---

## 6. Audit Assertions & Code Invariant Checks

The following invariants have been programmatically asserted:
1. **Event Uniqueness:** Every `event_id` in `RUN_THE_HOOP_DRILL` belongs to exactly 1 unique player (`assert (players_per_event == 1).all()`).
2. **Fixed Cohort Identity:** Identical set of 29 `nfl_id` values across all windows and pipelines (`assert set(c["nfl_id"]) == fixed_cohort_ids`).
3. **Identical Sample Counts:** Baseline and augmented sample sizes both equal 29 complete cases.
4. **Delta R^2 Arithmetic:** $|\Delta R^2 - (R^2_{\text{aug}} - R^2_{\text{base}})| < 10^{-7}$ across all runs.
5. **Finite-Sample HC3 Convention:** Verified `use_t=True` ($df=24$) for all HC3 standard errors, t-statistics, and p-values.
6. **Overdispersion Calculation:** Verified $\hat{\phi} = \chi^2_{\text{Pearson}} / df_{\text{resid}}$ across all GLM specifications.
7. **Strict Out-of-Fold LODYO:** Predictor standardization parameters fitted exclusively on training folds; exactly 29 pooled out-of-sample predictions generated ($10 + 12 + 7 = 29$).
8. **Correctly Pooled RMSE:** Aggregate RMSE computed directly from pooled out-of-sample squared residuals, matching manual calculation.
9. **JSON and Markdown Consistency:** Every figure and decimal in this report matches [`validation/controlled_smoothing_sensitivity.json`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/controlled_smoothing_sensitivity.json).

---

## 7. Final Decision & Competition Submission Boundaries

### **Recommendation: REVISE**

### Evidence For the Current Thesis:
- **Directional Consistency:** The standardized coefficient $\beta$ is positive across all four smoothing windows ($w \in [5, 7, 9, 11]$) and both differentiation methods ($\beta \in [+0.0069, +0.0114]$). The relationship never inverts.
- **Prospect Ranking Stability:** Rankings are moderately preserved across filter spans (Spearman $\rho = 0.79$ to $0.90$ against primary $w=7$). High-bend prospects (Jared Verse, Austin Booker, Cedric Johnson) consistently populate the upper decile.
- **Biomechanical Grounding:** Centripetal acceleration derived from optical tracking captures curvilinear cornering velocity, which straight-line 40-yard splits cannot measure.

### Evidence Against the Current Thesis:
- **Bandwidth Sensitivity of Significance:** At the pre-specified primary window ($w = 7$), Peak Bend fails conventional statistical significance ($p = 0.1146$ OLS; $p = 0.2709$ HC3; $p = 0.6068$ quasi-binomial). Nominal significance is only achieved when widening the filter to $w = 11$.
- **Influential Outlier Dependency:** Day 3 standout Javon Solomon (#1 in Peak Bend at $8.51\text{ yd/s}^2$, $8.54\%$ quick-pressure rate) drives much of the empirical leverage; excluding him attenuates the slope and eliminates significance across all windows ($p > 0.10$).
- **Degraded Out-of-Sample Prediction:** Under the pre-specified primary specification, pooled LODYO RMSE is 5.05% worse than baseline, degrading in both 2023 ($-3.18\%$) and 2024 ($-10.20\%$). Holdout error reduction occurs only in post-hoc wider-window sensitivity specifications.
- **Small Estimation Cohort:** Only 29 rookie EDGE rushers possess Combine 10-splits, hoop tracking, and $\ge 20$ rookie regular-season pass-rush snaps, limiting statistical power.

### Safe vs. Unsafe Competition Claims:

| Unsafe Claim (Prohibited) | Safe Claim (Approved) |
| :--- | :--- |
| "Proves that pass-rush bend causes rookie quick-pressure production." | "Exhibits an exploratory positive association with rookie quick-pressure rate beyond electronic 10-yard splits, body weight, and draft pick." |
| "The centripetal acceleration formula is a novel mathematical contribution." | "Applies classical Frenet-Serret differential geometry ($a_c = v^2 \kappa$) to 10 Hz Combine positional tracking in Run the Hoop." |
| "Peak Bend is a statistically validated, immutable scouting metric." | "Peak Bend is an exploratory pre-draft diagnostic whose statistical significance is bandwidth-dependent and sensitive to individual high-performing prospects." |
| "Widening the filter to 11 frames eliminates attenuation bias." | "Wider filter windows yield larger empirical associations, but this comparison is reported transparently as sensitivity analysis without post-hoc selection." |
| "Demonstrates uniform out-of-sample predictive superiority." | "The pre-specified seven-sample model estimated a positive association between Peak Bend and rookie quick-pressure rate beyond the selected controls, but uncertainty was substantial and the association did not reach conventional significance under the reported robust and quasi-binomial tests. Pooled leave-one-draft-year-out RMSE was 5.05% worse than the baseline. Results are exploratory and do not establish a reliable predictive advantage." |
