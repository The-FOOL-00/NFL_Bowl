import re

content = open("writeup/submission_writeup.md", encoding="utf-8").read()

# Section 1 first two paragraphs:
old_p1 = """Front offices evaluating edge rushers historically anchor physical testing to linear stopwatches (40-yard dash, 10-yard split). Yet edge rushers rarely win linearly; their mechanical demand is turning the corner against offensive tackles and flattening their angle toward the quarterback—a trait termed **"Bend"**. Traditional 3-cone drills evaluate stop-and-start reversals rather than continuous cornering. Crucially, **63.6% of edge prospects in our cohort had no recorded 3-cone result** (42 of 66 with no official time), depriving teams of standardized agility metrics.

To address this gap, we evaluate **10 Hz optical tracking from the Combine's positional "Run the Hoop" drill** (93.9% completion rate). Using Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic cornering proxy."""

new_p1 = """Front offices evaluating edge rushers historically anchor physical testing to linear stopwatches (40-yard dash, 10-yard split). Yet edge rushers rarely win linearly; their core demand is turning the corner against offensive tackles and flattening toward the quarterback—a trait termed **"Bend"**. Traditional 3-cone drills evaluate stop-and-start reversals rather than continuous cornering. Crucially, **63.6% of edge prospects had no recorded 3-cone result** (42 of 66 with no official time), leaving major evaluation gaps.

To address this gap, we evaluate **10 Hz optical tracking from the Combine's positional "Run the Hoop" drill** (93.9% completion rate). Using Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as an objective cornering proxy."""

# Section 2:
old_s2 = """When an edge defender rushes around the pocket perimeter, motion follows a curvilinear path. Following Savitzky-Golay smoothing ($w=7, p=2$), 10 Hz position vectors $\\mathbf{r}(t) = [x(t), y(t)]^T$ yield velocity $\\mathbf{v}(t)$ and acceleration $\\mathbf{a}(t)$ via numerical differentiation. Path curvature $\\kappa(t)$ measures instantaneous heading change per unit arc length:
$$\\kappa(t) = \\frac{|\\dot{x}(t)\\ddot{y}(t) - \\dot{y}(t)\\ddot{x}(t)|}{\\left(\\dot{x}(t)^2 + \\dot{y}(t)^2\\right)^{3/2}} \\quad (\\text{yd}^{-1})$$

The centripetal acceleration required to traverse this curve is $a_c(t) = v(t)^2 \\kappa(t) = v(t)^2 / R(t)$, where $R(t) = 1/\\kappa(t)$ is turning radius. We define **Peak Bend** as:
$$\\text{Peak Bend} = a_{c,\\max} = \\max_{t \\in \\text{Hoop Rep}} [v(t)^2 \\cdot \\kappa(t)] \\quad (\\text{yd/s}^2)$$

> **Figure 1**: *Quantifying Pass-Rush 'Bend' via 10 Hz Tracking in 'Run the Hoop'. Chop Robinson sustains high centripetal acceleration ($8.28\\text{ yd/s}^2$) through a tight arc; Tyler Baron drifts wide ($6.52\\text{ yd/s}^2$). [figures/fig1_hoop_trajectory_biomechanics.png]*

*Biomechanical Clarification:* Optical tracking captures 2D player positional coordinates on the field ($a_c(t)$ is an acceleration proxy derived from positional displacement, not direct ground-reaction forces or joint torques)."""

new_s2 = """When an edge defender rushes around the pocket perimeter, motion follows a curvilinear path. Following Savitzky-Golay smoothing ($w=7, p=2$), 10 Hz position vectors $\\mathbf{r}(t) = [x(t), y(t)]^T$ yield velocity $\\mathbf{v}(t)$ and acceleration $\\mathbf{a}(t)$ via numerical differentiation. Path curvature $\\kappa(t)$ measures heading change per unit arc length:
$$\\kappa(t) = \\frac{|\\dot{x}(t)\\ddot{y}(t) - \\dot{y}(t)\\ddot{x}(t)|}{\\left(\\dot{x}(t)^2 + \\dot{y}(t)^2\\right)^{3/2}} \\quad (\\text{yd}^{-1})$$

The centripetal acceleration required to traverse this curve is $a_c(t) = v(t)^2 \\kappa(t) = v(t)^2 / R(t)$. We define **Peak Bend** as:
$$\\text{Peak Bend} = a_{c,\\max} = \\max_{t \\in \\text{Hoop Rep}} [v(t)^2 \\cdot \\kappa(t)] \\quad (\\text{yd/s}^2)$$

> **Figure 1**: *Quantifying Pass-Rush 'Bend' via 10 Hz Tracking in 'Run the Hoop'. Chop Robinson sustains high centripetal acceleration ($8.28\\text{ yd/s}^2$) through a tight arc; Tyler Baron drifts wide ($6.52\\text{ yd/s}^2$). [figures/fig1_hoop_trajectory_biomechanics.png]*

*Biomechanical Clarification:* Optical tracking captures 2D player positional coordinates on the field ($a_c(t)$ is an acceleration proxy derived from positional displacement, not direct ground-reaction forces or joint torques)."""

# Section 3 Table 1 text & Cand 2A text:
old_s3 = """Because nearly two-thirds of edge prospects have no recorded 3-cone time, tracking restores objective cornering evaluations for 93.9% of EDGE prospects.

### Operational Pass-Rush Opportunity Denominator (Candidate 2A)
In `player_play.csv` merged with `games.csv`, opportunities are operationalized under four criteria:
1. **Rookie Regular Season:** `season == draft_year` and `season_type == 'REG'`.
2. **Confirmed Pass Plays:** `pass_result.notna()` and `play_nullified_by_penalty != 'Y'`.
3. **Exclusion of Confirmed Coverage Drops (Candidate 2A):** Snaps with explicit coverage assignments (`coverage_assignment.notna() & coverage_assignment != 'NO_ASSIGNMENT'`) are excluded. We do not filter on `blitzing == False`, as 4-man rushes are not blitzes. All 158 quick pressures (<2.5s) occurred on unassigned trench rushes.
4. **Primary Outcome:** **Quick Pressure Rate (<2.5s)**: credited quick pressures divided by pass opportunities ($M_i \\ge 20$), yielding 4,723 opportunities and 158 quick pressures across 29 prospects (from 7,381 rookie EDGE pass plays). For the 4 prospects with two recorded hoop reps, kinematics are averaged across both reps."""

new_s3 = """Because nearly two-thirds of edge prospects lack recorded 3-cone times, tracking restores objective cornering evaluations for 93.9% of prospects.

### Operational Pass-Rush Opportunity Denominator (Candidate 2A)
In `player_play.csv` merged with `games.csv`, opportunities satisfy four criteria:
1. **Rookie Regular Season:** `season == draft_year` and `season_type == 'REG'`.
2. **Confirmed Pass Plays:** `pass_result.notna()` and `play_nullified_by_penalty != 'Y'`.
3. **Exclusion of Confirmed Coverage Drops (Candidate 2A):** Snaps with explicit coverage assignments (`coverage_assignment != 'NO_ASSIGNMENT'`) are excluded. We do not filter on `blitzing == False`, as 4-man rushes are not blitzes. All 158 quick pressures (<2.5s) occurred on unassigned rushes.
4. **Primary Outcome:** **Quick Pressure Rate (<2.5s)**: credited quick pressures divided by pass opportunities ($M_i \\ge 20$), yielding 4,723 opportunities and 158 quick pressures across 29 prospects (from 7,381 rookie EDGE pass plays; 4 prospects with two hoop reps are averaged)."""

# Section 8 Limitations:
old_s8 = """## 8. Scientific Limitations & Boundaries

1. **Kinematic Proxy**: Optical tracking records 2D player coordinates from RFID/optical sensors, rather than direct ground-reaction forces or multi-segment joint torques.
2. **Repeat-Trial Constraints**: Across 109 tracked DL prospects, 99 had 1 recorded rep and 10 had 2 recorded reps (6 EDGE, 4 Interior DL; 4 in the 29-player cohort). Repeatability across all 10 pairs is moderate ($r = 0.49$; $r = 0.54$ for EDGE, 95% CI: $[-0.48, +0.94]$), leaving wide uncertainty on test-retest reliability.
3. **Small Sample & Outlier Sensitivity**: The complete-case cohort comprises $N=29$ rookie edge rushers. Dropping standout Javon Solomon ($N=28$) attenuates statistical significance ($p = 0.1048$).
4. **Mixed Out-of-Sample Generalization**: Cross-validation demonstrates that predictive improvement is not uniform across cohorts (2023 holdout error increased by -9.7%).
5. **Trench Role Noise**: While explicit coverage drops are removed, unrecorded defensive assignments (contain roles, QB spies, delayed stunts) introduce unobserved noise into pass-rush denominators."""

new_s8 = """## 8. Scientific Limitations & Boundaries

1. **Kinematic Proxy**: Optical tracking records 2D player coordinates, not direct ground-reaction forces or joint torques.
2. **Repeat-Trial Constraints**: Across 109 tracked DL prospects, 99 had 1 recorded rep and 10 had 2 recorded reps (6 EDGE, 4 Interior DL; 4 in the 29 cohort). Repeatability is moderate ($r = 0.49$ for all 10 DL; $r = 0.54$ for EDGE, 95% CI: $[-0.48, +0.94]$), leaving wide test-retest uncertainty.
3. **Small Sample & Outlier Sensitivity**: The complete-case cohort comprises $N=29$ rookie edge rushers. Dropping standout Javon Solomon ($N=28$) attenuates statistical significance ($p = 0.1048$).
4. **Mixed Out-of-Sample Generalization**: Cross-validation shows non-uniform generalization across cohorts (2023 holdout error increases by -9.7%).
5. **Trench Role Noise**: While explicit coverage drops are removed, unrecorded assignments (contain roles, QB spies, delayed stunts) introduce noise into opportunity counts."""

# Section 9 Conclusion:
old_s9 = """## 9. Conclusion

Peak Centripetal Acceleration ($a_{c,\\max} = v^2 \\kappa$) from 10 Hz Combine tracking offers an objective metric for pass-rush cornering bend. Controlling for linear splits, body mass, and draft capital, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rates ($p = 0.0153$), helping bridge the 3-cone testing gap while remaining bounded by sample size and out-of-sample uncertainty.

---

### Reproducibility & Notebook Access
All processing, models, and figures execute in ~5 seconds from raw inputs via the attached notebook:  
[final_submission_ready.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/final_submission_ready.ipynb)."""

new_s9 = """## 9. Conclusion

Peak Centripetal Acceleration ($a_{c,\\max} = v^2 \\kappa$) from 10 Hz Combine tracking provides an objective metric for cornering bend. Controlling for linear splits, body mass, and draft capital, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rates ($p = 0.0153$), bridging the 3-cone testing gap while remaining bounded by sample size and out-of-sample uncertainty.

---

### Reproducibility & Notebook Access
All models, figures, and checks execute in ~5 seconds from raw data via the attached notebook:  
[final_submission_ready.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/final_submission_ready.ipynb)."""

t = content.replace(old_p1, new_p1).replace(old_s2, new_s2).replace(old_s3, new_s3).replace(old_s8, new_s8).replace(old_s9, new_s9)
print("Updated word count:", len(t.split()))
open("writeup/submission_writeup.md", "w", encoding="utf-8").write(t)
