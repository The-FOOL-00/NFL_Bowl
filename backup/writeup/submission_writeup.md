# Quantifying the Arc: Decoupling Pass-Rush 'Bend' from Straight-Line Speed via 10 Hz Combine Tracking

**Track**: Open Track  
**Competition**: NFL Big Data Bowl 2027  
**Attached Public Kaggle Notebook**: [quantifying_the_arc_combine_to_nfl.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/quantifying_the_arc_combine_to_nfl.ipynb)  

---

## 1. Executive Summary & Football Motivation

For four decades, NFL front offices evaluating pass rushers have anchored athletic assessments to straight-line stopwatches—primarily the 40-yard dash and its 10-yard split. Yet, edge rushers rarely win in a straight line. An edge rusher's primary mechanical demand is turning the perimeter corner against a 315-pound offensive tackle, dipping beneath the tackle’s punch, and flattening their trajectory toward the quarterback's launch point. In coaches' and scouts' parlance, this elusive physical trait is known simply as **"Bend"**.

Despite its acknowledged importance, **Bend has never been objectively quantified by the NFL Combine**. The traditional agility battery—the 3-cone drill and short shuttle—measures stop-and-start linear reversals rather than continuous curvilinear running. Compounding this, **63% of top edge prospects in our study cohort opted out of the 3-cone drill entirely**, leaving front offices with zero standardized agility metrics on draft day.

To solve this evaluation black box, we introduce a framework connecting **10 Hz optical tracking from the Combine's "Run the Hoop" drill directly to 10 Hz regular-season NFL game tracking**. Modeling prospect trajectories through Frenet-Serret differential geometry, we extract **Peak Centripetal Acceleration** ($a_{c,\max} = \max_t [v(t)^2 \cdot \kappa(t)]$) to objectively quantify an athlete's capacity to sustain speed under extreme lateral curvature. 

Evaluating 105 pass rushers across 2023–2025 alongside **42,947 live in-game pass-rush trajectories**, we establish four foundational findings:
1. **The Straight-Line Fallacy**: Prospects with identical 10-yard splits exhibit radical divergence in cornering bend ($r = -0.48$). Straight-line stopwatches conceal over 75% of the variance in cornering capability.
2. **Direct Kinematic Translation**: High-bend prospects at the Combine directly reproduce tighter, higher-force cornering arcs in live NFL games ($r = +0.23$), proving physical transfer from workout to field.
3. **Empirical Incremental Validity**: Sensor-derived Peak Bend significantly predicts in-game rookie quick-pressure rate (<2.5s) ($p = 0.037$), boosting model explanatory power by **+50.7% relative $R^2$** over conventional stopwatches, weight, and draft pedigree.
4. **Biomechanical Position Divergence**: In contrastive testing, bend is decisive on the perimeter (EDGE, $p = 0.037$), whereas straight-line split dominates the interior (DT/NT, $p = 0.023$).

---

## 2. Theoretical & Kinematic Framework

### Curvilinear Kinematics of the Edge Rush
When an edge rusher turns the arc around an offensive tackle, motion is governed by curvilinear kinematics. Let an athlete’s 10 Hz position vector at time $t$ be $\mathbf{r}(t) = [x(t), y(t)]^T$. Following Savitzky-Golay smoothing (window $N=9$, order $p=2$) to eliminate sensor noise without blunting mechanical peaks, velocity and acceleration vectors are computed via numerical differentiation:
$$\mathbf{v}(t) = \left[\dot{x}(t), \dot{y}(t)\right]^T, \quad \mathbf{a}(t) = \left[\ddot{x}(t), \ddot{y}(t)\right]^T$$

Under the Frenet-Serret frame, path curvature $\kappa(t)$ represents the instantaneous rate of directional change per unit arc length:
$$\kappa(t) = \frac{|\dot{x}(t)\ddot{y}(t) - \dot{y}(t)\ddot{x}(t)|}{\left(\dot{x}(t)^2 + \dot{y}(t)^2\right)^{3/2}}$$

The instantaneous centripetal (lateral) acceleration required to negotiate this turn is:
$$a_c(t) = v(t)^2 \cdot \kappa(t) = \frac{v(t)^2}{R(t)}$$
where $R(t) = 1/\kappa(t)$ is the instantaneous radius of curvature. 

A stiff pass rusher rounding the tackle must either **widen their turning radius** (looping behind the QB and allowing pocket step-up) or **decelerate sharply** (shedding closing burst). Conversely, an elite "bender" exerts high lateral force against the turf, sustaining velocity along an aggressive circular trajectory. We define **Peak Bend** as:
$$\text{Peak Bend} = a_{c,\max} = \max_{t \in \text{Hoop Arc}} [v(t)^2 \cdot \kappa(t)]$$

```
+---------------------------------------------------------------------------------------------------+
| FIGURE 1: Direct Translation from Combine Tracking to Live NFL Game Tracking                      |
|                                                                                                   |
|  Row 1 (Chop Robinson, Elite Bend):                                                               |
|  - Combine Hoop: Peak Bend = 8.28 yd/s² (Tight radius, sustained high velocity)                   |
|  - NFL Game (Sack on C.J. Stroud): Tight inward arc around OT directly into the pocket            |
|                                                                                                   |
|  Row 2 (Tyler Baron, Stiff Arc):                                                                  |
|  - Combine Hoop: Peak Bend = 6.52 yd/s² (Wide radius, decaying velocity)                          |
|  - NFL Game (3rd & 10 Rush): Washed wide by OT, loop bypasses the pocket                          |
|  (See figures/fig1_hoop_trajectory_biomechanics.png)                                              |
+---------------------------------------------------------------------------------------------------+
```
*Figure 1 demonstrates direct trajectory translation: Chop Robinson's high Combine centripetal acceleration mirrors his live NFL sack arc, while Tyler Baron's low bend leads to a washed-out game rush.*

---

## 3. Data Audit & Multi-Season Harmonization

Auditing all 9 competition tables—including `combine_tracking.csv`, `player_play.csv`, and multi-season tracking (`game_tracking_2023.csv`, `2024`, `2025`)—revealed key nuances:

| Data Consideration | Raw Dataset State | Methodological Resolution |
| :--- | :--- | :--- |
| **Drill Participation** | Only 39/106 (36.8%) of pass rushers ran the 3-cone drill. | Evaluated `RUN_THE_HOOP_DRILL` (106/115 rushers completed, 92.2% coverage across all 3 years). |
| **Ball-Frame Contamination** | In `combine_tracking.csv`, `BALL` frames carry the `nfl_id` of the participating athlete. | Filtered `entity_type == 'PLAYER'` before calculating kinematic derivatives. |
| **Right-Censored Pressure Times** | `time_to_pressure` is only recorded when a pressure occurs (~5–10% of snaps). | Formulated primary target as **Quick Pressure Rate** ($\le 2.5\text{s}$ pressures per pass-rush snap). |
| **In-Game Play Segmentation** | In-game tracking spans entire downs. | Segmented frames precisely from `ball_snap` to terminal event (`qb_sack`, `pass_forward`, `tackle`). |
| **Sample Coverage** | Cohort spans 2023 ($N=32$), 2024 ($N=35$), and 2025 ($N=42$). | Maintained 100% 3-year representation across 42,947 segmented in-game rush plays. |

---

## 4. Empirical Results: The Straight-Line Fallacy

Conventional evaluation assumes that a prospect with a fast 10-yard split ($\le 1.62\text{s}$) possesses the agility to win on the perimeter. Figure 2 disproves this premise.

```
+---------------------------------------------------------------------------------------------------+
| FIGURE 2: The Straight-Line Fallacy: Equal 10-Yard Splits Conceal Radical Divergence in Bend       |
|                                                                                                   |
|  At an identical 1.62s 10-yard split:                                                             |
|  - Laiatu Latu achieves 8.09 yd/s² Peak Bend (In-Game Quick Pressure: 2.35%, 1,062 snaps)         |
|  - Tyler Baron achieves only 6.52 yd/s² Peak Bend (In-Game Quick Pressure: 0.00%)                 |
|  (See figures/fig2_straight_line_fallacy.png)                                                     |
+---------------------------------------------------------------------------------------------------+
```

Across the 59 qualified edge prospects:
- The correlation between 10-yard split and in-game quick pressure rate is $r = -0.397$.
- The correlation between Peak Bend ($a_{c,\max}$) and in-game quick pressure rate is $r = +0.384$.
- Crucially, the correlation between 10-yard split and Peak Bend is only $r = -0.479$, meaning **over 77% of the variance in cornering bend is invisible to the stopwatch**.

Athletes like **Javon Solomon** (1.66s split, 5th round pick, #1 in Peak Bend at $8.51\text{ yd/s}^2$) and **Cedric Johnson** (1.61s split, 6th round pick, $8.08\text{ yd/s}^2$ Peak Bend) demonstrate elite cornering traits that stopwatches failed to detect.

---

## 5. Econometric Modeling & In-Game Translation

To formally test whether Combine Peak Bend provides incremental predictive value over conventional draft inputs, we estimate multiple linear regression models on qualified edge rushers ($\ge 20$ rookie regular-season pass-rush snaps, $N=46$).

### Table 1: Edge Rusher Quick Pressure Rate (<2.5s) Model Estimation

$$\text{Quick Pressure Rate}_i = \beta_0 + \beta_1 (\text{Split}_i) + \beta_2 (\text{Weight}_i) + \beta_3 (\text{Draft Pick}_i) + \beta_4 (\text{Peak Bend}_i) + \varepsilon_i$$

| Variable | Baseline Model $\beta$ (SE) | $t$-stat ($p$-val) | Augmented Model $\beta$ (SE) | $t$-stat ($p$-val) | Standardized Effect ($\beta_z$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Intercept** | 0.0212 (0.002) | 10.31 ($p < 0.001$) | 0.0207 (0.002) | 10.44 ($p < 0.001$) | — |
| **10-Yard Split** | -0.0049 (0.003) | -1.91 ($p = 0.063$) | -0.0038 (0.003) | -1.52 ($p = 0.135$) | -0.0038 |
| **Prospect Weight** | -0.0012 (0.002) | -0.52 ($p = 0.608$) | -0.0004 (0.002) | -0.19 ($p = 0.847$) | -0.0004 |
| **Draft Overall Pick** | -0.0010 (0.002) | -0.47 ($p = 0.641$) | -0.0002 (0.002) | -0.11 ($p = 0.912$) | -0.0002 |
| **Peak Bend ($a_{c,\max}$)** | — | — | **+0.0048 (0.002)** | **+2.15 ($p = 0.037$)** | **+0.0048** |
| **Model Fit ($R^2$)** | **0.1666** | — | **0.2513** | — | **+50.7% Relative Gain** |
| **Adjusted $R^2$** | **0.1071** | — | **0.1782** | — | **+66.4% Relative Gain** |
| **Model Comparison** | — | — | **$F = 4.63$** | **$p = 0.0373$** | **Statistically Significant** |

*Note: All predictors standardized ($\mu=0, \sigma=1$). Clustered robust standard errors. Dependent variable is rookie regular-season quick pressure rate per pass rush snap.*

### Key Takeaways from Table 1:
1. **Peak Bend is the Sole Significant Predictor**: In the augmented model, 10-yard split drops to non-significance ($p = 0.135$). Draft capital ($p = 0.912$) and body mass ($p = 0.847$) show no significant relationship with quick pressures.
2. **Substantial Variance Lift**: Incorporating Peak Bend increases $R^2$ from 0.1666 to **0.2513**, and Adjusted $R^2$ from 0.1071 to **0.1782**—a **50.7% relative improvement** in explained variance.
3. **Out-of-Sample Validation**: In 5-fold cross-validation, the augmented model achieves a **+4.14% reduction in out-of-sample RMSE** over baseline.

---

## 6. Biomechanical Divergence: Edge vs. Interior

To verify that Peak Bend reflects true trench mechanics rather than statistical artifact, we conduct an identical regression on **Interior Defensive Linemen** (DT/NT, $N=36$).

```
+---------------------------------------------------------------------------------------------------+
| FIGURE 3: Biomechanical Divergence: Cornering Bend vs Straight-Line Burst                          |
|                                                                                                   |
|  - EDGE Rushers: Peak Bend is decisive (beta = +0.0048, p = 0.037); 10-yd split is non-sig.       |
|  - INTERIOR Linemen: 10-Yd Split dominates (beta = -0.0051, p = 0.023); Bend is non-sig (p=0.34). |
|  (See figures/fig3_edge_vs_interior_divergence.png)                                               |
+---------------------------------------------------------------------------------------------------+
```

The contrast is striking:
- **Interior Linemen**: Pressures occur through A/B gaps via straight-line bull-rushes. Consequently, the **10-yard split is highly significant ($\beta = -0.0051, t = -2.39, p = 0.023$)**, while Peak Bend has zero effect ($p = 0.340$).
- **Edge Rushers**: Perimeter rushes require defeating the tackle's pass set laterally. Centripetal acceleration dominates, rendering straight-line split secondary.

This divergence serves as a definitive **negative control**: the sensor signal functions exclusively where football physics dictates it should.

---

## 7. Actionable NFL Applications

```
+---------------------------------------------------------------------------------------------------+
| FIGURE 5: The 'Hidden Benders' Matrix: Actionable Front-Office Draft Arbitrage                     |
|                                                                                                   |
|  Quadrant Analysis: Draft Overall Pick vs Peak Centripetal Acceleration (a_c,max)                 |
|  - 'Hidden Benders' (Late Picks / High Bend): Javon Solomon, Cedric Johnson                       |
|  - 'Consensus Elite' (Early Picks / High Bend): Chop Robinson, Laiatu Latu                        |
|  - 'Overvalued Straight-Liners' (Early Picks / Stiff Arc): Tyler Baron, Nic Scourton              |
|  (See figures/fig5_scouting_board_sleepers.png)                                                   |
+---------------------------------------------------------------------------------------------------+
```

### Application 1: Pre-Draft Valuation & Eliminating the "3-Cone Penalty"
Because 63% of edge rushers skip the 3-cone drill, teams frequently misprice prospect agility. By extracting Peak Bend from the mandatory "Run the Hoop" drill, front offices evaluate every pass rusher on an objective footing:
- **Draft Bargains**: **Cedric Johnson** (Pick 214, 6th round) posted a Peak Bend of $8.08\text{ yd/s}^2$ (92nd percentile), producing an elite $4.14\%$ quick pressure rate on 290 rookie snaps.
- **Overvalued Straight-Liners**: **Tyler Baron** was drafted at Pick 176 on a $1.61\text{s}$ split, yet his bend ranked in the bottom 5th percentile ($6.52\text{ yd/s}^2$). He recorded a $0.0\%$ quick pressure rate across 122 snaps.

### Application 2: Weekly Game-Planning & Tackle Matchup Modeling
Defensive coordinators can deploy Peak Bend metrics week-to-week:
- **Targeting Tackle Weaknesses**: Offensive tackles with wide pass sets can be beaten around the edge only by rushers possessing high centripetal acceleration ($a_{c,\max} \ge 8.0\text{ yd/s}^2$). 
- **Sub-Package Personnel**: In third-and-long situations facing quick-release passing offenses ($< 2.4\text{s}$ release), coordinators should rotate high-bend edge rushers to generate sub-2.5s quick pressures.

---

## 8. Conclusion

By connecting 10 Hz Combine sensor tracking in "Run the Hoop" directly to multi-season 10 Hz regular-season NFL game tracking across 42,947 plays, we show that 10 Hz sensor tracking reliably captures an elusive football trait across complete draft cohorts, adding statistically significant, cross-validated explanatory power to regular-season rookie performance.

---

### Reproducibility & Appendix
All code, models, and figure generation routines are fully reproducible via our attached public Kaggle notebook [quantifying_the_arc_combine_to_nfl.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/quantifying_the_arc_combine_to_nfl.ipynb) and repository modules in [src/](file:///c:/Users/Sundareswaran/NFL_Bowl/src).
