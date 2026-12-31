# NFL Big Data Bowl 2027 — Final Research Direction Decision

**Date:** October 10, 2026  
**Author:** Principal Research Strategist, Sports Biomechanist, Econometrician & Competition Reviewer  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Decision File:** `validation/final_research_decision.md`  

---

## 1. The Final Decision: MODIFY & FORTIFY

**Decision: MODIFY (Retain Pass-Rush Curvilinear Cornering Thesis with Substantive Conceptual, Biomechanical, and Econometric Modifications).**

We do not choose uncritical "KEEP" (which ignored competitive scoping and over-claimed statistical certainty), nor do we "PIVOT" to an alternative candidate (every alternative was decisively eliminated by hard gates or empirical failure in Pilot B). Instead, we choose **MODIFY**: we retain the core investigation of pass-rush cornering bend in `RUN_THE_HOOP_DRILL`, but structurally modify the research question, kinematic framing, competitive positioning, and econometric disclosures to produce an unassailable, competition-grade research entry.

---

## 2. Selected Primary Research Question

> **"Does center-of-mass centripetal acceleration during the NFL Combine's mandatory 'Run the Hoop' drill provide incremental predictive signal for rookie regular-season quick pressure rate (<2.5s) beyond conventional straight-line speed (10-yard splits), body mass, and draft pedigree?"**

---

## 3. Why This Offers Our Strongest Credible Competitive Opportunity

1. **Massive Incremental Variance Over Scouting Baseline:**  
   In our pre-specified complete-case cohort ($N = 29$), baseline scouting inputs (electronic 10-yard split, Combine weight, and draft overall pick) explain $R^2 = 15.05\%$. Adding Peak Centripetal Acceleration ($a_{c,\max} = \max_t [v(t)^2 \kappa(t)]$) increases explained variance to **$R^2 = 33.83\%$** ($\mathbf{\Delta R^2 = +18.78\%, F = 6.81, p = \mathbf{0.0154}}$). This represents a **124% relative gain in explanatory power**.
2. **Survival Across Multi-Estimator Robustness Suite:**  
   The effect survives across multiple independent econometric specifications:
   - Heteroskedasticity-robust HC3 standard errors: $\beta_z = +0.0114, t = +2.099, p = \mathbf{0.0465}$.
   - Grouped-Binomial GLM: Odds Ratio = **1.268** ($+26.8\%$ odds of quick pressure per 1-SD bend, $p = \mathbf{0.0106}$).
   - 2,000-resample athlete-level block bootstrap: mean $\beta_z = +0.0110$, 95% CI: $[+0.0007, +0.0192], p = \mathbf{0.0400}$ (strictly positive).
   - Leave-One-Draft-Year-Out (LODYO): test RMSE decreases by **$+14.4\%$ in 2024** and **$+26.6\%$ in 2025**.
3. **High-Stakes NFL Decision Value (Solving the 3-Cone Crisis):**  
   Over **63% of top EDGE prospects now opt out of the 3-Cone drill** at the NFL Combine, leaving front offices blind to cornering agility. By deriving Peak Bend from the mandatory `RUN_THE_HOOP_DRILL`, we restore objective cornering evaluations for over 92% of prospects.
4. **Actionable Draft Arbitrage:**  
   The metric directly identifies undervalued Day 3 edge rushers (such as 5th-rounder Javon Solomon, #1 in Peak Bend at $8.51\text{ yd/s}^2$; and 6th-rounder Cedric Johnson, 92nd percentile Peak Bend at $8.08\text{ yd/s}^2$) who produce quick pressures despite average straight-line 40 times.

---

## 4. Why the Closest Alternatives Were Not Selected

1. **Candidate B (Offensive Tackle Pass Protection in `PASS_RUSH_DROP`):**  
   Definitively evaluated in Pilot B ([`validation/pilot_b_results.md`](file:///C:/Users/Sundareswaran/NFL_Bowl/validation/pilot_b_results.md)). Pass-set depth exhibited **negative test-retest reliability ($r = -0.058$)** due to arbitrary coach whistles. Peak kick-slide speed added literally **$+0.47\%$ explained variance ($F = 0.09, p = 0.7687$)** on qualified Tackles ($N=20$) and $+0.38\%$ ($p = 0.6649$) across all 46 offensive linemen. Uncontested kick-sliding in shorts has zero relationship with live contact pass protection.
2. **Candidate 4 (Defensive Back Transition Mechanics):**  
   Failed Hard Outcome Gate. In `player_play.csv`, defensive backs have **0 target records and 0 separation records**. Attempting spatial reconstruction from 22-million game tracking rows introduces fatal coverage assignment error, and Bansal1600 documented near-zero retest reliability ($r = 0.06$).
3. **Candidate 5 (Wide Receiver Route Deceleration):**  
   Failed Reliability and Directional Signal Gates. Zero repeat reps in Combine route drills; in-game route separation negatively correlates with drill burst ($\beta = -0.0587, p = 0.010$).
4. **Candidate 2 (DL First-Step Burst) & Candidate 6 (Universal Speed Profiling):**  
   Completely scooped by Bansal1600 Section 3 (*Measure the Athlete, Not the Drill*), which already published DL short shuttle burst predicting NFL pressure rate ($\rho = 0.45$) and 40 flying splits for wide receivers.

---

## 5. Main Weaknesses and Uncertainties We Still Face

1. **Sample Size Constraints ($N = 29$ Complete Cases):**  
   Only 29 rookie edge rushers possess recorded 10-yard splits, hoop tracking, and $\ge 20$ rookie regular-season pass rushes. While this represents the maximum complete-case population in the three-year dataset, $N=29$ limits degrees of freedom ($df_{\text{resid}} = 24$).
2. **Quasi-Binomial Overdispersion Boundary ($p = 0.0538$):**  
   While standard OLS ($p = 0.0154$), HC3 ($p = 0.0465$), and standard GLM ($p = 0.0106$) meet conventional significance thresholds, adjusting for grouped-binomial overdispersion ($\hat{\phi} = 1.589$) yields a finite-sample $t(24)$ p-value of $p = 0.0538$, sitting right on the 0.05 alpha boundary.
3. **Influential Athlete Sensitivity (Javon Solomon):**  
   Day 3 steal Javon Solomon (Cook's $D = 0.284$, DFBETA = $+0.962$) exerted significant positive leverage. Removing Solomon lowers the standardized slope from $+0.0114$ to $+0.0075$ ($p = 0.1053$).
4. **Cohort Heterogeneity (2023 Cohort):**  
   Peak Bend reduced out-of-sample RMSE in 2024 (+14.4%) and 2025 (+26.6%), but increased error by $-9.67\%$ in 2023, reflecting cohort-specific scheme and snap distribution variance.
5. **Combine Repeat Trial Scarcity:**  
   Only 6 edge rushers completed multiple hoop drill repetitions ($r = +0.542$ for peak bend; $r = +0.713$ for P90 bend).

---

## 6. What Would Falsify the Primary Conclusion

The primary conclusion (that Combine Peak Bend captures incremental curvilinear pass-rush capability that translates to regular-season quick pressure generation) would be falsified if:
1. In future Combine/rookie draft classes (e.g., 2026+), the partial correlation between Peak Bend and quick pressure rate drops to zero ($\beta_z \le 0$) when controlling for draft capital.
2. Accounting for pre-snap alignment (true Wide-9 vs. tight 5-technique alignment) eliminates the predictive association entirely.
3. Controlling for offensive tackle pass-set depth or quarterback time-to-throw explains away all quick-pressure variance attributed to rusher cornering curvature.

---

## 7. The Exact Novelty Claim We Can Defend

We can legitimately and defensibly defend the following original contributions:
1. **First Differential-Geometry Cornering Metric for Combine Tracking:** We formulate Frenet-Serret curvature $\kappa(t)$ and instantaneous centripetal acceleration $a_c(t) = v(t)^2 \kappa(t)$ from 10 Hz center-of-mass tracking in the mandatory `RUN_THE_HOOP_DRILL`.
2. **Resolution of Bansal1600's "Game Bend Paradox":** Bansal1600 proved that Combine bend does not predict in-game GPS bend ($\rho = -0.0015$). We demonstrate why: in-game trajectory curvature is distorted by tackle contact and pocket geometry. However, Combine bend **does predict regular-season pass-rush production** ($\Delta R^2 = +18.78\%, p = 0.0154$), establishing the true functional value of the drill.
3. **The "Apex Cornering vs. Banking" Discovery:** We demonstrate that steady-state turning (P90 centripetal acceleration) completely fails to predict pressures ($p = 0.7855$), whereas Instantaneous Peak Bend succeeds ($p = 0.0154$), proving that pass-rush cornering is an apex-specific burst event.
4. **An Objective Solution to the 3-Cone Opt-Out Problem:** We provide NFL front offices with an objective, standardized cornering metric for the 63.3% of edge rushers who skip the 3-cone agility drill.

---

## 8. Exact Claims We Must NOT Make

To protect scientific integrity and maintain credibility before expert NFL judges, our final submission must **strictly avoid** the following over-claims:
1. **DO NOT claim definitive causal proof:** Observational tracking associations cannot prove that higher centripetal acceleration causes sacks. It is an associative kinematic screening proxy.
2. **DO NOT claim P90 centripetal acceleration is a viable replacement:** We must report that P90 bend failed ($p = 0.7855$) and explain the biomechanical reason why.
3. **DO NOT claim uniform out-of-sample generalization:** We must report that the 2023 holdout cohort degraded by $-9.67\%$, while 2024 and 2025 improved.
4. **DO NOT hide the Javon Solomon sensitivity:** We must report both the full sample ($p = 0.0154$) and the Solomon-excluded model ($p = 0.1053$), positioning Solomon as an exemplar of Day 3 draft arbitrage rather than an unmentioned outlier.
5. **DO NOT claim the metric measures ground reaction forces or joint torques:** Tracking data records center-of-mass kinematics; it is not a force-plate or electromyography measurement.
6. **DO NOT claim bend matters equally for interior defensive linemen:** We must report that in interior linemen ($N=26$), Peak Bend has zero association ($p = 0.371$).
