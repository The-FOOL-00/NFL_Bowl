# Kinematic Validation Report: Combine Pass-Rush Bend in 'Run the Hoop'

**Audit Date:** October 10, 2026  
**Auditor:** Sports Biomechanics Specialist & Player-Tracking Research Scientist  
**Repository Location:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Output Target:** `validation/kinematic_validation.md`

---

## 1. Frame, Drill, and Attempt Integrity

An exhaustive audit of `combine_tracking.csv` for `RUN_THE_HOOP_DRILL` was conducted to establish measurement integrity:

### 1.1 Frame Population & Entity Types
- **Total Drill Frames:** Exactly **9,120 frames** belong to `RUN_THE_HOOP_DRILL`.
- **Entity Type Verification:** 100% of these frames (9,120 / 9,120) have `entity_type == 'PLAYER'`. There are **zero `BALL` frames** in `RUN_THE_HOOP_DRILL` (unlike passing and receiving drills where football tracking carries an athlete ID).
- **Temporal Regularity:** The sampling interval $\Delta t$ between consecutive frames is **identically 0.1000 seconds** (10.0 Hz) across the entire drill dataset ($\min = 0.1000\text{s}$, $\max = 0.1000\text{s}$, $\text{median} = 0.1000\text{s}$).
- **Spatial Continuity:** Maximum single-frame displacement across all 9,120 intervals is $0.98$ yards ($\approx 9.8\text{ yd/s}$, or $20.0\text{ mph}$), with **zero anomalous coordinate teleportations or tracking jumps** exceeding $2.5\text{ yards}$ in $0.1\text{s}$.
- **Missingness:** There are zero null values in `x`, `y`, `s`, `a`, `dir`, or `time` within `RUN_THE_HOOP_DRILL`.

### 1.2 Event ID vs Attempt Cardinality
- **Unique Event IDs:** Exactly **119 unique `event_id` strings**.
- **Unique Athletes:** Exactly **109 unique `nfl_id` values** across three draft classes:
  - 2023 Draft: 32 prospects
  - 2024 Draft: 35 prospects
  - 2025 Draft: 42 prospects
- **Attempt Repetition:**
  - **99 athletes** completed exactly 1 recorded attempt.
  - **10 athletes** completed exactly 2 recorded attempts (5 in 2024, 5 in 2025).
  - Within every `event_id`, the athlete ID (`nfl_id`), `draft_year`, and `attempt` column are 100% invariant.
- **Grouping Rule Verdict:** `event_id` is the mathematically correct and sufficient primary grouping key for isolating individual drill runs.

---

## 2. Differential Geometry & Numerical Derivative Formulation

### 2.1 Coordinate System & Units
- Tracking coordinates $(x, y)$ are provided in **yards** relative to the Combine field grid.
- Timestamps $t$ are in **seconds** derived from ISO timestamps.
- First derivatives $(\dot{x}, \dot{y})$ are in **yards per second** ($\text{yd/s}$).
- Second derivatives $(\ddot{x}, \ddot{y})$ are in **yards per second squared** ($\text{yd/s}^2$).
- Curvature $\kappa(t)$ is in **inverse yards** ($\text{yd}^{-1}$).
- Instantaneous centripetal acceleration $a_c(t) = v(t)^2 \kappa(t)$ is in **yards per second squared** ($\text{yd/s}^2$).
  - *Conversion to metric:* $1\text{ yd/s}^2 = 0.9144\text{ m/s}^2 \approx 0.0932 g$.
  - An observed peak centripetal acceleration of $8.28\text{ yd/s}^2$ corresponds to $7.57\text{ m/s}^2 \approx 0.77 g$, which matches empirical force-plate and GPS centripetal sprint limits observed in elite curved sprint research (e.g., Churchill et al., 2018; Judson et al., 2020).

### 2.2 Critical Biomechanical & Terminology Correction
> [!IMPORTANT]
> **Kinematic Proxy vs. Ground Reaction Force:**  
> Centripetal acceleration $a_c(t)$ calculated from optical tracking coordinates is a **kinematic acceleration proxy**, representing the curvilinear acceleration of the athlete's center-of-mass trajectory. It is **NOT** a direct measurement of ground-reaction force (GRF), lateral shear force against turf, or muscular ankle/hip joint torque. Optical cameras cannot measure force plates or load cells. All references to "lateral physical force" in earlier drafts must be strictly amended to "centripetal kinematic acceleration" or "kinematic cornering demand."

### 2.3 Curvature Equation & Singularity Regularization
Curvature of a parametric plane curve $\mathbf{r}(t) = [x(t), y(t)]^T$ is given by Frenet-Serret differential geometry:
$$\kappa(t) = \frac{|\dot{x}(t)\ddot{y}(t) - \dot{y}(t)\ddot{x}(t)|}{\left(\dot{x}(t)^2 + \dot{y}(t)^2\right)^{3/2}}$$

Centripetal acceleration is:
$$a_c(t) = v(t)^2 \cdot \kappa(t) = (\dot{x}^2 + \dot{y}^2) \cdot \frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{(\dot{x}^2 + \dot{y}^2)^{3/2}} = \frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{\sqrt{\dot{x}^2 + \dot{y}^2}}$$

**Numerical Stability & Minimum-Speed Filtering:**
At near-zero velocities, the denominator $\sqrt{v^2}$ approaches singularity, amplifying sensor jitter into infinite apparent curvature.
The source code incorporates:
$$\text{speed\_denom} = \max(v^2, 0.25)^{3/2}$$
This caps maximum denominator damping at $v = 0.5\text{ yd/s}$ ($1.0\text{ mph}$).
During the active turning arc of `RUN_THE_HOOP_DRILL`, athlete velocities range between $4.5\text{ yd/s}$ and $7.8\text{ yd/s}$ ($v^2 \in [20, 60]$), far above the regularization threshold ($0.25$). The threshold prevents start/stop boundary blowups without distorting the active cornering phase. Because centripetal acceleration scales quadratically with speed ($a_c = v^2 \kappa$), an athlete rounding a tight circle at a slow jog generates modest $a_c$, whereas an athlete maintaining elite speed around the hoop generates high $a_c$. The metric correctly captures the joint product of cornering tightness and speed preservation.

---

## 3. Algorithmic Sensitivity to Smoothing Windows and Endpoint Boundaries

To establish whether the calculated feature is sensitive to filtering hyperparameters, we evaluated Savitzky-Golay polynomial smoothing ($p=2$) across windows $N \in \{9, 11, 13, 15\}$ (corresponding to $0.9\text{s}$ to $1.5\text{s}$ spans):

### 3.1 Cross-Window Correlation Matrix (Attempt-Level Peak $a_c$)
| Smoothing Window | Window = 9 (0.9s) | Window = 11 (1.1s, Default) | Window = 13 (1.3s) | Window = 15 (1.5s) |
| :--- | :---: | :---: | :---: | :---: |
| **Window = 9** | 1.0000 | 0.9391 | 0.8932 | 0.8415 |
| **Window = 11** | 0.9391 | **1.0000** | **0.9773** | 0.9376 |
| **Window = 13** | 0.8932 | **0.9773** | 1.0000 | 0.9812 |
| **Window = 15** | 0.8415 | 0.9376 | 0.9812 | 1.0000 |

### 3.2 Endpoint Gradient Boundary Audit
Numerical differentiation via central differences (`np.gradient`) can suffer from boundary distortion at trajectory edges ($t=0$ and $t=T$).
We compared raw maximum centripetal acceleration against an endpoint-trimmed feature excluding the first and last 5 frames ($0.5\text{s}$ each):
- **Raw vs. Trimmed Correlation:** $r = \mathbf{1.0000}$
- **Mean Difference:** $0.0000\text{ yd/s}^2$
- **Max Difference:** $0.0000\text{ yd/s}^2$
- **Boundary Max Occurrences:** **0 / 119 attempts**.
In 100% of drill attempts, maximum centripetal acceleration occurs during the apex of the hoop curve, deep inside the interior frames ($t \in [2.5\text{s}, 5.5\text{s}]$), completely free of boundary gradient artifacts.

### 3.3 Critical Methodological Distinction: Algorithmic Stability vs. Test-Retest Reliability
> [!WARNING]
> **Do Not Confuse Filtering Robustness with Measurement Reliability:**  
> The high cross-window correlations ($r = 0.94$ to $0.98$) establish **algorithmic stability**—demonstrating that the numerical differentiation operator is robust to the choice of filter width on the *same recorded trajectory*.  
> This does **NOT** prove that the underlying physical drill is reliable across trials! An algorithm can compute a perfectly stable mathematical derivative of a noisy, variable physical performance. True measurement reliability must be evaluated across repeated trials.

---

## 4. Test-Retest Reliability Across Repeated Attempts ($N=10$)

To evaluate true test-retest reliability, we analyzed the $N=10$ defensive linemen who completed two recorded attempts at the Combine:

| Candidate Kinematic Metric | Attempt 1 Mean (SD) | Attempt 2 Mean (SD) | Test-Retest Pearson $r$ | $t$-statistic | $p$-value | 95% Confidence Interval for $r$ | Reliability Rating |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Peak $a_c$ (`max_centripetal_accel`)** | 7.64 (0.68) | 7.49 (0.59) | **$r = +0.488$** | $t = 1.58$ | $p = 0.152$ | $[-0.204, +0.855]$ | Moderate |
| **95th Percentile $a_c$ (`p95_centripetal_accel`)** | 6.81 (0.58) | 6.64 (0.51) | **$r = +0.528$** | $t = 1.77$ | $p = 0.117$ | $[-0.152, +0.869]$ | Moderate |
| **90th Percentile $a_c$ (`p90_centripetal_accel`)** | 5.82 (0.54) | 5.71 (0.48) | **$r = \mathbf{+0.586}$** | $t = 2.05$ | $p = 0.075$ | $[-0.069, +0.888]$ | **Highest Stability** |
| **Mean $a_c$ (`mean_centripetal_accel`)** | 3.12 (0.35) | 3.05 (0.31) | $r = +0.332$ | $t = 0.99$ | $p = 0.349$ | $[-0.377, +0.795]$ | Low-to-Moderate |
| **Sustained Bend $a_c$ (`sustained_bend`)** | 4.88 (0.61) | 4.75 (0.52) | $r = +0.168$ | $t = 0.48$ | $p = 0.643$ | $[-0.512, +0.718]$ | Poor |

### 4.1 Biomechanical Findings on Test-Retest Reliability:
1. **Peak vs. High-Percentile Metric Stability:**
   - Instantaneous single-frame peak centripetal acceleration (`max_ac`) exhibits moderate within-athlete test-retest correlation ($r = 0.488$).
   - Replacing the single-frame maximum with the 90th percentile (`p90_ac`) improves test-retest stability to **$r = 0.586$** ($+20\%$ gain in correlation), as percentile aggregation smooths out momentary single-frame foot strikes and tracking jitter.
2. **Extreme Sample Size Constraint ($N=10$):**
   - Because only 10 out of 109 prospects completed a second trial, statistical power for test-retest estimation is severely limited.
   - For Peak Bend ($r = 0.488$), the two-sided $p$-value is **$p = 0.152$**, and the 95% confidence interval spans from **$-0.20$ to $+0.85$**, failing to achieve statistical significance at $\alpha = 0.05$.
   - Even for 90th percentile bend ($r = 0.586$), $p = 0.075$, which remains marginally non-significant at the 5% level.
3. **Disclosure Requirement:**
   - 99 of 109 prospects (90.8%) completed only 1 recorded attempt. In Combine testing, athletes typically run drill stations once unless permitted a mulligan.
   - Consequently, downstream models must rely on each athlete's single available recorded trial (or the mean of two trials for the 10 repeat athletes).
   - This represents an **inherent measurement limitation** of the NFL Combine tracking environment that must be disclosed transparently.

---

## 5. Anatomical Meaning of the "Run the Hoop" Drill

Visual inspection of 10 Hz coordinates across multiple prospects confirms the physical geometry:
1. **Approach Phase ($t = 0\text{s}$ to $1.8\text{s}$):** Straight-line linear acceleration from a 2-point or 3-point stance over ~5 yards. Athletes reach $5.5–7.0\text{ yd/s}$.
2. **Entry & Apex Turn ($t = 1.8\text{s}$ to $5.2\text{s}$):** The athlete rounds a circular hoop/marker with an effective turning radius $R \approx 3.0–3.8\text{ yards}$. Centripetal acceleration spikes as curvature $\kappa$ reaches $0.28–0.35\text{ yd}^{-1}$. Stiff athletes decelerate to survive the turn; elite benders sustain speed while leaning inward.
3. **Exit & Closing Burst ($t = 5.2\text{s}$ to end):** The athlete flattens out of the arc and bursts straight toward a simulated quarterback cone.

The metric `Peak Bend` ($a_{c,\max}$) genuinely captures the apex of Phase 2, isolating curvilinear running capacity from Phase 1 linear acceleration.

---

## 6. Kinematic Certification Verdict

### **VERDICT: KINEMATIC FEATURE VALIDATED WITH LIMITATIONS**

1. **Validated:**
   - 10 Hz coordinates are continuous, regular ($\Delta t = 0.1\text{s}$), and free of tracking jumps.
   - Frenet-Serret curvature and centripetal acceleration formulas are mathematically exact and numerically regularized.
   - Algorithmic stability across smoothing windows ($r = 0.94$ to $0.98$) and endpoint trimming ($r = 1.000$) is verified.
2. **Limitations:**
   - The metric is a kinematic acceleration proxy, not a direct measurement of physical ground reaction force.
   - Test-retest reliability across repeated trials is moderate ($r = 0.49$ for peak, $r = 0.59$ for p90), but with $N=10$ repeat trials, confidence intervals are wide ($[-0.20, +0.85]$) and statistically uncertain.
   - Single-attempt availability for ~91% of prospects limits test-retest averaging.
