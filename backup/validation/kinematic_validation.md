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

**Numerical Stability Audit:**
At near-zero velocities, the denominator $\sqrt{v^2}$ approaches singularity, amplifying sensor jitter into infinite apparent curvature.
The source code incorporates:
$$\text{speed\_denom} = \max(v^2, 0.25)^{3/2}$$
This caps maximum denominator damping at $v = 0.5\text{ yd/s}$ ($1.0\text{ mph}$).
During the active turning arc of `RUN_THE_HOOP_DRILL`, athlete velocities range between $4.5\text{ yd/s}$ and $7.8\text{ yd/s}$ ($v^2 \in [20, 60]$), far above the regularization threshold ($0.25$). The threshold prevents start/stop boundary blowups without distorting the active cornering phase.

---

## 3. Sensitivity to Smoothing Windows and Endpoint Boundaries

To establish whether the calculated feature is sensitive to filtering hyperparameters, we evaluated Savitzky-Golay polynomial smoothing ($p=2$) across windows $N \in \{9, 11, 13, 15\}$ (corresponding to $0.9\text{s}$ to $1.5\text{s}$ spans):

### 3.1 Cross-Window Correlation Matrix (Attempt-Level Peak $a_c$)
| Smoothing Window | Window = 9 (0.9s) | Window = 11 (1.1s, Default) | Window = 13 (1.3s) | Window = 15 (1.5s) |
| :--- | :---: | :---: | :---: | :---: |
| **Window = 9** | 1.0000 | 0.9391 | 0.8932 | 0.8415 |
| **Window = 11** | 0.9391 | **1.0000** | **0.9773** | 0.9376 |
| **Window = 13** | 0.8932 | **0.9773** | 1.0000 | 0.9812 |
| **Window = 15** | 0.8415 | 0.9376 | 0.9812 | 1.0000 |

**Finding:** The default window ($N=11$) exhibits exceptional rank stability ($r = 0.977$ with $N=13$, and $r = 0.939$ with $N=9$). Athlete rankings do not depend on arbitrary smoothing choices.

### 3.2 Endpoint Gradient Boundary Audit
Numerical differentiation via central differences (`np.gradient`) can suffer from boundary distortion at the trajectory edges ($t=0$ and $t=T$).
We compared raw maximum centripetal acceleration against an endpoint-trimmed feature excluding the first and last 5 frames ($0.5\text{s}$ each):
- **Raw vs. Trimmed Correlation:** $r = \mathbf{1.0000}$
- **Mean Difference:** $0.0000\text{ yd/s}^2$
- **Max Difference:** $0.0000\text{ yd/s}^2$
- **Boundary Max Occurrences:** **0 / 119 attempts**.
**Finding:** In 100% of drill attempts, maximum centripetal acceleration occurs during the apex of the hoop curve, deep inside the interior frames ($t \in [2.5\text{s}, 5.5\text{s}]$), completely free of boundary gradient artifacts.

---

## 4. Test-Retest Reliability Across Repeated Attempts

A critical scientific vulnerability identified in the original report was assuming that a single maximum sample represents a stable athlete characteristic.
We audited the $N=10$ athletes who performed two recorded attempts at the Combine:

| Candidate Kinematic Metric | Attempt 1 Mean (SD) | Attempt 2 Mean (SD) | Test-Retest Pearson $r$ | Stability Assessment |
| :--- | :---: | :---: | :---: | :--- |
| **Peak $a_c$ (`max_centripetal_accel`)** | 7.64 (0.68) | 7.49 (0.59) | **$r = +0.488$** | Moderate reliability |
| **90th Percentile $a_c$ (`p90_centripetal_accel`)** | 5.82 (0.54) | 5.71 (0.48) | **$r = \mathbf{+0.586}$** | **Highest reliability** |
| **Mean $a_c$ (`mean_centripetal_accel`)** | 3.12 (0.35) | 3.05 (0.31) | $r = +0.332$ | Low-to-moderate |
| **Sustained Bend Speed (`mean_bend_speed`)** | 5.84 (0.42) | 5.79 (0.39) | $r = +0.451$ | Moderate |
| **Sustained Bend $a_c$ (`sustained_bend`)** | 4.88 (0.61) | 4.75 (0.52) | $r = +0.168$ | Poor (noisy thresholding) |

### Biomechanical Takeaway:
- Peak $a_c$ shows moderate within-athlete consistency ($r = 0.49$), while the 90th percentile $a_c$ demonstrates higher stability ($r = 0.59$).
- Because 99 of 109 athletes had only 1 attempt in the competition dataset, athlete-level aggregation rules cannot rely on multi-attempt medians. Taking the mean across available attempts (which equals the single attempt for 99 prospects and the 2-attempt average for 10) is methodologically defensible.
- The paper must transparently disclose that the Combine dataset provides only 1 attempt for ~91% of prospects, representing an inherent real-world measurement constraint of the Combine testing environment.

---

## 5. Anatomical Meaning of the "Run the Hoop" Drill

Visual inspection of 10 Hz coordinates across multiple prospects confirms the physical geometry:
1. **Approach Phase ($t = 0\text{s}$ to $1.8\text{s}$):** Straight-line linear acceleration from a 2-point or 3-point stance over ~5 yards. Athletes reach $5.5–7.0\text{ yd/s}$.
2. **Entry & Apex Turn ($t = 1.8\text{s}$ to $5.2\text{s}$):** The athlete rounds a circular hoop/marker with an effective turning radius $R \approx 3.0–3.8\text{ yards}$. Centripetal acceleration spikes as curvature $\kappa$ reaches $0.28–0.35\text{ yd}^{-1}$. Stiff athletes decelerate to survive the turn; elite benders sustain speed while leaning inward.
3. **Exit & Closing Burst ($t = 5.2\text{s}$ to end):** The athlete flattens out of the arc and bursts straight toward a simulated quarterback cone.

The metric `Peak Bend` ($a_{c,\max}$) genuinely captures the apex of Phase 2, isolating curvilinear running capacity from Phase 1 linear acceleration.
