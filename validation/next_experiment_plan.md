# Next Experiment Plan: Focused Experimental Roadmap

**Audit Date:** October 10, 2026  
**Deliverable File:** [`validation/next_experiment_plan.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/next_experiment_plan.md)  
**Authors:** Coordinated Adversarial Research Team  
**Objective:** Define the smallest set of high-value empirical experiments that directly strengthen the revised submission, address skeptical referee objections, and verify numerical robustness.

---

## 1. Experimental Overview

Following the decisive matched Peak vs. P90 comparison and the empirical testing of three candidate alternatives, our roadmap focuses on the **four critical experiments** that solidify our primary revised specification:

```
+---------------------------------------------------------------------------------------------------------------------------+
| FOCUSED EXPERIMENTAL PROTOCOL SUITE                                                                                       |
+---+---------------------------------+--------------------------+------------------------------+---------------------------+
| # | Experiment Name                 | Primary Research Target  | Analytical Technique         | Decision Gate Threshold   |
+---+---------------------------------+--------------------------+------------------------------+---------------------------+
| 1 | Smoothing Window Sensitivity    | Peak Bend (a_c,max)      | Compare w=7 (0.7s), w=11     | beta > 0, p < 0.05 across |
|   | Audit (w = 7, 11, 15 frames)    | Numerical differentiation| (1.1s), w=15 (1.5s) models   | all three filter windows  |
+---+---------------------------------+--------------------------+------------------------------+---------------------------+
| 2 | Opportunity-Weighted WLS        | Heteroskedasticity &     | Weighted Least Squares       | beta > 0, p < 0.05 when   |
|   | Exposure Modeling               | Sample Precision         | with weights w_i = M_i       | weighted by opportunity   |
+---+---------------------------------+--------------------------+------------------------------+---------------------------+
| 3 | Expanded Qualified Cohort Check | Complete Case vs. Full   | Refit baseline + Peak Bend   | beta > 0, p < 0.05 without|
|   | (N = 40 EDGE Rushers)           | Cohort (10-split missing)| on all N=40 qualifiers       | 10-split attrition        |
+---+---------------------------------+--------------------------+------------------------------+---------------------------+
| 4 | Leave-One-Draft-Year-Out        | 2023 Holdout Mitigation  | Ridge shrinkage & exposure   | Reduces 2023 holdout      |
|   | Regularized Cross-Validation    | Heterogeneity            | weighting in LODYO folds     | error below -5.0%         |
+---+---------------------------------+--------------------------+------------------------------+---------------------------+
```

---

## 2. Experiment 1: Savitzky-Golay Smoothing Window Sensitivity (w = 7, 11, 15)

### 2.1 Hypothesis
Peak Centripetal Acceleration ($a_{c,\max}$) is a numerical derivative of coordinate tracking. The empirical association with rookie quick pressure rate must not be an artifact of our canonical 1.1-second filter window ($w=11$). It must remain directionally stable under narrower (0.7s, $w=7$, identical to Bansal's specification) and wider (1.5s, $w=15$) filter windows.

### 2.2 Execution Protocol
1. Extract attempt-level $a_{c,\max}$ across all 119 hoop reps under $w=7, 11, 15$ (`src/experiments/final_peak_vs_p90.py`).
2. Aggregate to player level for the $N=29$ estimation cohort.
3. Fit identical multiple regression models: $\text{QP\_Rate}_i = \beta_0 + \beta_1 t_{10,z,i} + \beta_2 \text{Weight}_{z,i} + \beta_3 \text{Pick}_{z,i} + \beta_4 a_{c,\max,z,i} + \epsilon_i$.
4. Evaluate standardized $\beta_4$, OLS $p$-value, and HC3 robust $p$-value.

### 2.3 Success Criterion
The standardized coefficient $\beta_4$ must remain positive ($\beta_4 \ge +0.009$) and statistically significant ($p < 0.05$) across all three windows.

---

## 3. Experiment 2: Opportunity-Weighted WLS & Exposure Precision

### 3.1 Hypothesis
Pass-rush opportunity counts vary widely across the $N=29$ cohort (ranging from Byron Young with 462 opportunities to Robert Beal with 25). To prove that small-sample variance in low-snap rushers does not drive the finding, Weighted Least Squares (WLS) with analytical weights $w_i = M_i$ will confirm parameter stability.

### 3.2 Execution Protocol
1. Estimate WLS model: $\text{QP\_Rate}_i = \mathbf{X}_i \boldsymbol{\beta} + \epsilon_i$ with weights $w_i = M_i$ (verified pass-rush opportunities).
2. Compute sandwich robust covariance matrix.
3. Compare WLS point estimate against unweighted OLS.

### 3.3 Success Criterion
Preliminary results confirm WLS yields $\beta = +0.0078$ ($t = +2.129, \mathbf{p = 0.0437}$). This finding should be elevated to the primary methodology table to reassure skeptical econometricians.

---

## 4. Experiment 3: Expanded Qualified Cohort Sensitivity (N = 40 EDGE)

### 4.1 Hypothesis
11 drafted edge rushers with $\ge 20$ pass rushes opted out of the electronic 10-yard split at the Combine. To prove that complete-case restriction ($N=29$) did not induce selection bias, we estimate the model across all $N=40$ qualified edge rushers controlling for body weight and draft overall pick.

### 4.2 Execution Protocol
1. Filter `pass_rusher_full_dataset.csv` for `position_group == 'EDGE'`, `pass_rush_opps >= 20`, and valid hoop tracking ($N=40$).
2. Fit baseline model: $\text{QP\_Rate}_i = \beta_0 + \beta_1 \text{Weight}_{z,i} + \beta_2 \text{Pick}_{z,i} + \epsilon_i$.
3. Fit augmented model: adding Peak Centripetal Acceleration ($a_{c,\max,z,i}$).
4. Evaluate $\Delta R^2$, partial $F$-test, and HC3 robust standard errors.

### 4.3 Success Criterion
Preliminary results confirm the full cohort yields $\beta = +0.0098, \mathbf{p = 0.0168}$ ($F = 6.28, \Delta R^2 = +0.134$), proving that the cornering signal holds across the entire qualified prospect pool regardless of 10-split availability.

---

## 5. Experiment 4: LODYO Regularization & Holdout Heterogeneity Mitigation

### 5.1 Hypothesis
In 3-fold Leave-One-Draft-Year-Out testing, the 2023 holdout cohort degrades by -9.69% due to small-sample noise in an unregularized 4-parameter OLS model on 19 training observations. Applying mild L2 Ridge shrinkage ($\alpha \in [0.1, 1.0]$) will stabilize training weights and reduce 2023 holdout error without sacrificing 2024–2025 performance.

### 5.2 Execution Protocol
1. In each LODYO fold, fit Ridge regression with cross-validated penalty parameter $\alpha$.
2. Evaluate out-of-sample RMSE on held-out draft classes (2023, 2024, 2025).
3. Compute aggregate out-of-sample RMSE improvement.

### 5.3 Success Criterion
Achieving positive out-of-sample RMSE improvement across all three draft classes ($> 0.0\%$ in 2023, $> 10.0\%$ in 2024, $> 20.0\%$ in 2025).
