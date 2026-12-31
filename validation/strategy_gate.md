# Research Strategy Audit & Hypothesis Gate: NFL Big Data Bowl 2027

**Audit Date:** October 10, 2026  
**Auditor:** Principal Research Strategist, Sports Biomechanist, Econometrician & Competition Reviewer  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Deliverable File:** [`validation/strategy_gate.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/strategy_gate.md)  
**Machine-Readable Scorecard:** [`validation/candidate_scorecard.csv`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/candidate_scorecard.csv)  
**Competitive Precedent Review:** [`validation/competitive_landscape.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/competitive_landscape.md)

---

## 1. Executive Summary & Audit Mandate

The explicit, singular objective of this strategy audit is to **maximize our credible probability of becoming a $10,000 finalist at the NFL Big Data Bowl 2027**. 

We operate under a strict, unsentimental rule: **Do not protect the existing "Quantifying the Arc" project out of loyalty to prior labor.** We will continue it only if it presents a distinctive, defensible contribution that survives rigorous empirical scrutiny. If another candidate hypothesis provides materially superior statistical feasibility, measurement reliability, and football decision value, we will recommend a decisive pivot.

Furthermore, we explicitly reject "p-value chasing":
- A low nominal p-value on a small sample ($N=29$) with exploratory feature tuning is not inherently a winning submission.
- A project must demonstrate **original football insight**, **reliable kinematic measurements**, **valid outcome definitions**, **incremental information over baseline scouting metrics**, **appropriate statistical validation**, and an **actionable front-office application**.

Following exhaustive forensic checks across all nine competition CSV tables, 510 drafted prospects, 463,189 Combine tracking frames, 122,530 rookie regular-season player-play records, and complete-case econometric refits, this document presents the definitive audit and strategic decision.

---

## 2. Current Status of the Existing Bend Study ("Quantifying the Arc")

### 2.1 Project Core Specification
- **Drill:** `RUN_THE_HOOP_DRILL` (10 Hz Zebra optical sensor tracking).
- **Mathematical Framework:** Trajectory smoothing via Savitzky-Golay filters ($N=11, p=2$), Frenet-Serret path curvature $\kappa(t)$, and instantaneous centripetal acceleration proxy:
  $$a_c(t) = v(t)^2 \cdot \kappa(t) = \frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{v}$$
- **Primary Feature:** **Peak Bend** ($a_{c,\max} = \max_{t \in \text{Hoop}} a_c(t)$ in $\text{yd/s}^2$).
- **NFL Regular-Season Outcome:** **Quick Pressure Rate (<2.5s)** on confirmed rookie regular-season pass-rush snaps under Candidate 2 denominator (`unblocked_pressure` not null, excluding coverage drops).

### 2.2 Forensic Statistical Diagnostics ($N = 29$ Complete-Case Rookie EDGE Rushers)
Auditing the canonical frozen specification yields the following verified numbers:
- **Baseline OLS Model** (10-yd Split, Weight, Draft Pick): $R^2 = 0.1505$, Adjusted $R^2 = 0.0486$.
- **Augmented OLS Model** (+ Peak Bend): $R^2 = 0.3383$, Adjusted $R^2 = 0.2280$ ($\mathbf{\Delta R^2 = +18.78\%}$, partial $F = 6.81, p = 0.0154$).
- **Heteroskedasticity-Robust Standard Errors:** Under MacKinnon-White HC3, Peak Bend standard error inflates by $+23.7\%$, shifting significance to **$p = \mathbf{0.0465}$** (right at the traditional $0.05$ boundary).
- **Grouped-Binomial Logistic GLM:** Odds Ratio $\text{OR} = \mathbf{1.268}$ per 1-SD increase in Peak Bend ($z = +2.557, p = 0.0106$).
- **Overdispersion Correction:** The grouped-binomial model exhibits overdispersion ($\hat{\phi} = 1.589$). Accounting for dispersion via Quasi-Binomial with exact finite-sample $t(24)$ distribution yields **$p = \mathbf{0.0538}$** (95% CI: $[0.996, 1.615]$), crossing the nominal $0.05$ threshold. Sandwich HC3 standard errors yield **$p = \mathbf{0.0872}$** (95% CI: $[0.966, 1.665]$).
- **Measurement Reliability:** In `combine_tracking.csv`, 90.8% of prospects completed only 1 recorded attempt. Only **$N = 10$ edge rushers** completed repeated attempts of the hoop drill; test-retest Pearson correlation is **$r = 0.488$ for Peak Bend** ($p = 0.152$, 95% CI: $[-0.20, +0.85]$) and **$r = 0.586$ for 90th percentile bend** ($p = 0.075$, 95% CI: $[-0.07, +0.89]$).
- **Out-of-Sample Holdout Testing:** Leave-One-Draft-Year-Out (LODYO) cross-validation reduces test RMSE by $+14.4\%$ in 2024 and $+26.6\%$ in 2025, but degrades test RMSE by **$-9.67\%$ in the 2023 holdout cohort**.
- **Withdrawn Claims:** The direct bivariate correlation between Combine hoop curvature and in-game pass-rush curvature ($r = +0.230$) was previously withdrawn after clean-room testing showed it collapses to $p = 0.758$ when controlling for body weight and velocity.
- **Multiple Hypothesis Testing:** The complete hypothesis family evaluated across pipeline iterations is unknown. We do not invent an artificial Bonferroni factor, but treat the nominal p-values as **exploratory and hypothesis-generating**.

---

## 3. Deep-Dive Specification of Six Candidate Research Questions

To determine whether a superior research thesis exists, we evaluated six candidate hypotheses across all available position groups.

```
+-------------------------------------------------------------------------------------------------------+
| CANDIDATE HYPOTHESIS PORTFOLIO AUDIT MATRIX                                                           |
+---+----------------------------+-----------------+--------------------------------+-------------------+
| # | Concept Title              | Position Group  | Target Combine Drill           | NFL Outcome       |
+---+----------------------------+-----------------+--------------------------------+-------------------+
| 1 | Curvilinear Cornering Bend | EDGE / DL       | RUN_THE_HOOP_DRILL             | Quick Pressure    |
| 2 | First-Step Burst & Get-Off | DL / EDGE       | PASS_RUSH_DRILL / 40           | Get-Off & Pressure|
| 3 | Pass-Set Kick-Slide Mech.  | OL (Tackles)    | PASS_RUSH_DROP / PASS_PRO      | Pressure Allowed  |
| 4 | Backpedal-to-Break Latency | DB (CB / S)     | BACK_PEDAL_TRANSITION_45       | Coverage / EPA    |
| 5 | Route Decel. & Retention   | WR              | DAGGER / CURL / SLANT ROUTES   | Cutting Separation|
| 6 | Sensor Acceleration Curves | Universal (All) | FORTY_YARD_DASH                | Top Speed & Snaps |
+---+----------------------------+-----------------+--------------------------------+-------------------+
```

---

### Candidate 1: EDGE Pass-Rush Bend in Run-the-Hoop Drill (Existing Thesis)
- **Precise Football Question:** Does centripetal acceleration capacity in the Combine Run-the-Hoop drill reveal incremental predictive validity for rookie regular-season quick pressure rate (<2.5s) beyond electronic 10-yard splits, prospect body mass, and draft capital?
- **Precise Combine Drill:** `RUN_THE_HOOP_DRILL` (109 DL/EDGE participants).
- **Prospective Tracking Feature:** Peak Centripetal Acceleration ($a_{c,\max} = \max_t [v(t)^2 \kappa(t)]$) and 90th Percentile Centripetal Acceleration ($a_{c,90}$).
- **Exact NFL Regular-Season Outcome:** Rookie regular-season quick pressure rate (<2.5s) on confirmed pass-rush snaps (`player_play.unblocked_pressure` not null, excluding coverage drops).
- **Actual Player-Level Sample Size & Missingness:** 66 total drafted EDGE prospects; 62 in Run-the-Hoop (93.9% coverage); 54 with rookie regular-season rush snaps; 40 with $\ge 20$ pass rushes; **$N = 29$ complete cases** with recorded electronic 10-yard split (11 opted out of 10-split).
- **Cohort Linkage:** 100% verified complete-case linkage between Combine sensor tracking and rookie regular-season snaps.
- **Positional Specificity & Denominators:** Specific to perimeter edge rushers (DE/OLB). Denominator restricted strictly to true pass rushes, excluding coverage drops, screens, and run plays.
- **Proper Baseline:** Official electronic 10-yard split, Combine body weight, and draft overall pick.
- **Model & Validation:** OLS with HC3 robust SEs; grouped-binomial logistic GLM with quasi-binomial overdispersion and sandwich estimators; 2,000-athlete block bootstrapping; 3-fold leave-one-draft-year-out cross-validation.
- **Decision Value Affected:** Pre-draft talent valuation and Day 3 draft arbitrage (targeting high-bend sleepers like Cedric Johnson and Javon Solomon; avoiding overvalued straight-liners like Tyler Baron). Solves the 3-cone opt-out crisis (63.3% skip rate).
- **Novelty Risk from Public Entries:** Moderate. Bansal1600 implemented the identical $a_{\text{lat}} = v^2/r$ formula in `bend.py`, but only tested whether it predicted in-game bend (which failed). Sujan Majhi published a Kaggle notebook titled "the bend and the burst". Neither connected Combine hoop tracking to on-field pressure rate in an econometric framework.
- **Main Ways Finding Could Fail:** Fragile sample size ($N=29$); quasi-binomial p-value ($p=0.0538$) crossing alpha; 2023 holdout degradation (-9.7%); low retest sample ($N=10$).

---

### Candidate 2: DL/EDGE First-Step Burst & Get-Off in Pass-Rush Drill / 40-Yard Dash
- **Precise Football Question:** Does instantaneous sensor acceleration in the first 1.0 second of Combine drills predict NFL rookie get-off speed and pressure rate better than official 10-yard splits?
- **Precise Combine Drill:** `PASS_RUSH_DRILL` (118 participants, 106 with 2+ reps) and `FORTY_YARD_DASH` (93 DL participants).
- **Prospective Tracking Feature:** Peak tangential acceleration during drive phase ($\max a_{\text{tan}}$), mean speed at $t = 1.0\text{s}$, and peak jerk ($da/dt$).
- **Exact NFL Regular-Season Outcome:** Mean in-game get-off time (`player_play.player_get_off`, 14,990 DL snaps) and quick pressure rate.
- **Actual Player-Level Sample Size & Missingness:** 42 rookie EDGE rushers have $\ge 20$ snaps with recorded `player_get_off`. Overlap with `PASS_RUSH_DRILL` is $N = 42$.
- **Empirical Feasibility & Test Results:** We ran an empirical test on DL 40-yard dash launch acceleration (`test_forty_dl.py`). In a regression controlling for official 10-yard split and body weight:
  - Body weight dominates in-game get-off ($t = +3.826, p = 0.000$).
  - Official 10-yard split has $t = +1.356, p = 0.179$.
  - Sensor speed at 1.0s has **$t = +0.389, p = \mathbf{0.698}$ (zero incremental value)**.
- **Novelty Risk:** **FATAL (COMPLETELY SCOOPED).** Bansal1600 already evaluated DL burst and published it as their primary defensive finding: *"DL short shuttle burst $\to$ NFL burst ($\rho = 0.58$), and NFL burst $\to$ pressure rate ($\rho = 0.45$)"*.
- **Hard Gate Verdict:** **FAIL.** Severe duplication of Bansal1600, combined with empirical proof that sensor acceleration at launch collapses into a weight proxy ($p = 0.698$).

---

### Candidate 3: Offensive Line Pass-Set Mechanics & Pressure Allowed
- **Precise Football Question:** Does tracked kick-slide velocity, set depth, and lateral anchor stability in the Combine `PASS_RUSH_DROP` drill predict regular-season pass protection efficiency (pressure allowed rate, peak pressure probability allowed) for offensive tackles?
- **Precise Combine Drill:** `PASS_RUSH_DROP` (120 OL participants, 118 with 2+ reps) and `PASS_PRO_MIRROR_DRILL` (121 OL participants across spelling aliases).
- **Prospective Tracking Feature:** Kick-slide set depth ($\max \Delta y$), peak backward velocity ($v_{\max}$), and peak deceleration into anchor.
- **Exact NFL Regular-Season Outcome:** Pressure allowed rate (`player_play.pressure_allowed` sum / count) and mean `peak_pressure_probability_allowed` on confirmed pass-protection snaps ($N = 25,017$ snaps across 84 rookie OL).
- **Actual Player-Level Sample Size & Missingness:** 58 rookie OL have $\ge 50$ pass snaps (24 Tackles, 28 Guards, 6 Centers). 46 complete cases with 10-split. For Tackles alone (where kick-slide depth governs edge protection), **$N = 24$ total, $N = 20$ complete cases**.
- **Empirical Feasibility & Test Results:** We extracted 239 reps from `PASS_RUSH_DROP` and audited feature stability (`test_ol_pass_protection.py`):
  - **Measurement Reliability Disaster:** Across 118 repeat-tested OL, set depth test-retest reliability is **$r = \mathbf{-0.057}$ (literally unrepeatable noise)**. Why? Because coaches direct the drill and whistle the rep to a stop at arbitrary distances.
  - **Regression on Tackles ($N=24$):** In an OLS model predicting pressure allowed rate, draft overall pick dominates ($t = +2.351, p = \mathbf{0.029}$), while kick-slide peak speed is non-significant ($t = -1.247, p = \mathbf{0.227}$).
- **Hard Gate Verdict:** **FAIL.** Fails measurement reliability (negative retest $r = -0.057$) and lacks statistical signal beyond draft pedigree ($p = 0.227$).

---

### Candidate 4: Defensive Back Backpedal-to-Break Transition Mechanics
- **Precise Football Question:** Does deceleration in the backpedal and directional transition pause latency in the `BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION` drill predict rookie NFL coverage success?
- **Precise Combine Drill:** `BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION` (118 DB participants, 115 with 2+ reps).
- **Prospective Tracking Feature:** Transition latency (time with speed $< 1.5\text{ yd/s}$ during directional reversal) and break burst acceleration.
- **Exact NFL Regular-Season Outcome:** Coverage success / EPA allowed / separation allowed.
- **Empirical Feasibility & Data Audit:** Auditing `player_play.csv` across all 32,498 rookie DB snaps revealed a **fatal data barrier**:
  - `separation_at_pass_forward` is **100% null (0 non-null records) for DBs**.
  - `target == True` is **100% null (0 records) for DBs** (only flagged on the offensive receiver row).
  - To connect DB transition mechanics to coverage, a researcher must build an unvalidated, multi-stage spatial matchmaking algorithm linking 22 million `game_tracking` rows to infer the nearest defender at throw. This introduces severe scheme confounding, assignment ambiguity, and pass-rush interference.
  - Furthermore, Bansal1600 proved that DB position drills have retest reliability of median $\rho = 0.06$ to $0.12$.
- **Hard Gate Verdict:** **FAIL.** Fatal outcome barrier: direct player-level coverage outcomes do not exist in the provided tables without speculative spatial reconstruction.

---

### Candidate 5: Wide Receiver Route-Drill Braking & Sharpness vs Cutting Separation
- **Precise Football Question:** Does tracked braking deceleration entering the break point and speed retention out of the break in Combine route drills predict in-game separation at pass forward on cutting routes against man coverage?
- **Precise Combine Drill:** `DAGGER_ROUTE_LEFT` (107 WRs), `CURL_ROUTE_RIGHT` (103 WRs), `SLANT_ROUTE_LEFT` (107 WRs), `GAUNTLET_DRILL` (107 WRs).
- **Prospective Tracking Feature:** Maximum deceleration entering break ($\min a_{\text{tan}}$), angular velocity of directional change ($d\theta/dt$), and exit burst acceleration.
- **Exact NFL Regular-Season Outcome:** Mean separation at pass forward (`player_play.separation_at_pass_forward`, 14,733 non-null records) on cutting routes (`SLANT`, `OUT`, `IN`, `CORNER`, `HITCH`) against `MAN_COVERAGE`.
- **Actual Player-Level Sample Size & Missingness:** 62 rookie WRs with $\ge 50$ routes ran; 57 complete cases with 10-split.
- **Empirical Feasibility & Test Results:**
  - **Retest Deficit:** In Combine route drills, 95%+ of WRs ran only 1 rep (repeat attempts exist for only 3 to 8 players), precluding measurement reliability verification.
  - **Counter-Intuitive Signal:** In our empirical test (`test_cutting_and_yac.py`), drill burst entered with a **statistically significant negative coefficient on separation** ($\beta = -0.0587, p = \mathbf{0.010}$)—meaning prospects with higher recorded drill burst achieved *worse* separation in games!
  - **Bansal Confirmation:** Bansal's route-matched analysis tested 43 drill-metric pairs against game routes; **38 of 43 pairs had $|\rho| < 0.25$ with mixed, unstable signs**.
- **Hard Gate Verdict:** **FAIL.** Severe unreliability (single rep per drill), combined with perverse empirical directional signs ($\beta < 0, p = 0.01$) confirming that coach-paced route reps do not reflect game separation skills.

---

### Candidate 6: Universal Standardized 40-Yard Dash Acceleration Profiling
- **Precise Football Question:** Does 10 Hz sensor-derived instantaneous acceleration profiling (flying 20-yard split vs drive-phase burst, peak velocity timing) in the standardized 40-yard dash provide incremental information about game speed and early-career NFL snap volume that stopwatch times conceal?
- **Precise Combine Drill:** `FORTY_YARD_DASH` (418 prospects, 375 with 2+ reps—89.7% repeat rate; standardized, laser-timed, max-effort).
- **Prospective Tracking Feature:** Flying 20-yard split (time from 20yd to 40yd mark), peak velocity ($v_{\max}$), drive-to-flying burst ratio.
- **Exact NFL Regular-Season Outcome:** In-game peak speed (90th percentile of regular-season snaps, $N = 250$ qualifiers with $\ge 50$ snaps) and rookie snap volume.
- **Actual Player-Level Sample Size & Missingness:** 250 qualified rookie prospects across all positions (WR: 56, CB: 34, G: 25, DT: 25, T: 23, DE: 18, TE: 18, SS: 16, OLB: 11, FS: 10, C: 9).
- **Statistical Power & Reliability:** Pristine. Highest sample size ($N=250$), highest test-retest reliability ($r \approx 0.90$).
- **Novelty Risk:** **FATAL (SCOOPED & SCIENTIFICALLY SATURATED).** Bansal1600 already evaluated tracked 40 peak speed against official stopwatch times predicting game top speed ($\rho = 0.56$ vs $0.47$) and published it as their primary Section 3 finding. In sports biomechanics, flying-split vs drive-phase analysis has been published for decades. A submission centered on 40-yard dash curve profiling will be immediately dismissed by judges as unoriginal.
- **Hard Gate Verdict:** **FAIL (Novelty & Front-Office Decision Value).** High data quality cannot rescue zero novelty and low front-office decision utility.

---

## 4. Empirical Feasibility Audit Summary Across Competition Data

The following empirical baseline table reconciles actual cohort coverage, drill participation, and NFL regular-season outcomes across the competition tables:

```
+--------------------------------------------------------------------------------------------------------------------------+
| TABLE 1: EMPIRICAL FEASIBILITY AUDIT BY POSITION GROUP & CANDIDATE DRILL                                                 |
+-------------------+------------+---------------+------------------+---------------+--------------------+-----------------+
| Position Group    | Drafted N  | Target Drill  | Drill Coverage % | Repeat Reps N | NFL Qualifiers N   | Complete Case N |
+-------------------+------------+---------------+------------------+---------------+--------------------+-----------------+
| EDGE (DE/OLB)     | 66         | RUN_THE_HOOP  | 62 / 66 (93.9%)  | 10 (16.1%)    | 40 (>=20 rushes)   | 29 (10-split)   |
| DL / EDGE         | 118        | PASS_RUSH_DRL | 118 / 118 (100%) | 106 (89.8%)   | 42 (>=20 get-offs) | 42 (get-off)    |
| OL (Tackles)      | 50         | PASS_RUSH_DROP| 50 / 50 (100.0%) | 49 (98.0%)    | 24 (>=50 passes)   | 20 (10-split)   |
| DB (CB / S)       | 118        | BACK_PEDAL_45 | 118 / 118 (100%) | 115 (97.5%)   | 65 (>=50 cov snaps)| 0 (No Outcomes!)|
| WR                | 106        | ROUTE DRILLS  | 106 / 106 (100%) | 3 to 8 (5.0%) | 62 (>=50 routes)   | 57 (10-split)   |
| Universal (All)   | 510        | FORTY_DASH    | 418 / 510 (82.0%)| 375 (89.7%)   | 250 (>=50 snaps)   | 250 (10-split)  |
+-------------------+------------+---------------+------------------+---------------+--------------------+-----------------+
```

### Critical Feasibility Takeaways:
1. **The DB Dead End:** Defensive backs cannot be modeled on individual separation or targets because `player_play.csv` contains zero non-null entries for DBs.
2. **The OL Reliability Trap:** While offensive linemen participate universally in `PASS_RUSH_DROP` (98% repeat rate), the feature is completely unstandardized ($r = -0.057$) and fails to predict pressure allowed ($p = 0.227$).
3. **The WR Directional Failure:** WR route drills have virtually zero repeat reps, and drill burst correlates negatively with in-game separation ($\beta = -0.0587, p = 0.010$).
4. **The DL Burst Scoop:** DL launch acceleration is dominated by body weight ($p < 0.001$) and was already published by Bansal1600.

---

## 5. Candidate Ranking & Scorecard Evaluation

We evaluate all six candidates across the seven competition criteria using the exact designated weights:
- **Football Decision Value (25%):** Actionable draft/scouting utility; solves an active front-office dilemma.
- **Novelty Relative to Inspected Entries (20%):** Originality; distinct from Bansal1600, Sujan Majhi, and public Kaggle work.
- **Valid Combine-to-NFL Linkage (15%):** Mechanistic, verifiable translation to regular-season game play.
- **Statistical Feasibility & Expected Precision (15%):** Sample size, statistical power, missingness, and baseline availability.
- **Feature Reliability & Measurement Validity (10%):** Within-athlete test-retest stability across repetitions.
- **Robustness & Prospective Generalization (10%):** Stability across model estimators, bootstrap intervals, and holdout cohorts.
- **Storytelling & Visualization Potential (5%):** Clear biomechanical narrative, compelling figures, and intuitive front-office takeaways.

### 5.1 Official Evaluation Scorecard

```
+---------------------------------------------------------------------------------------------------------------------------------------+
| TABLE 2: CANDIDATE AUDIT SCORECARD (1–10 SCALE, WEIGHTED TOTALS)                                                                      |
+---+----------------------+-------+---------+---------+---------+---------+---------+---------+---------+----------+-------------------+
| R | Candidate Identifier | DecVal| Novelty | Linkage | StatFeas| RelStab | Robust  | Visual  | WtdTotal| Gate St. | Primary Flaw      |
|   |                      | (25%) | (20%)   | (15%)   | (15%)   | (10%)   | (10%)   | (5%)    | (100%)  |          |                   |
+---+----------------------+-------+---------+---------+---------+---------+---------+---------+---------+----------+-------------------+
| 1 | Cand 1: EDGE Bend    |  9.0  |   6.5   |   7.5   |   5.5   |   5.0   |   5.5   |   9.0   |  7.00   | COND PASS| Small N, p~0.05   |
| 2 | Cand 6: 40 Profiling |  5.5  |   3.0   |   8.0   |   9.0   |   9.0   |   8.0   |   5.5   |  6.50   | FAIL GATE| Scooped by Bansal |
| 3 | Cand 3: OL Pass Set  |  8.0  |   7.5   |   6.5   |   4.5   |   2.5   |   3.5   |   6.5   |  6.07   | FAIL GATE| Retest r = -0.06  |
| 4 | Cand 5: WR Routes    |  7.5  |   6.5   |   6.5   |   5.5   |   2.5   |   3.5   |   7.0   |  5.92   | FAIL GATE| Perverse beta < 0 |
| 5 | Cand 2: DL Burst     |  7.0  |   2.5   |   6.5   |   6.0   |   6.5   |   4.5   |   5.5   |  5.50   | FAIL GATE| Scooped by Bansal |
| 6 | Cand 4: DB Transition|  7.5  |   7.0   |   3.0   |   4.0   |   3.0   |   3.0   |   6.0   |  5.22   | FAIL GATE| Zero DB Outcomes  |
+---+----------------------+-------+---------+---------+---------+---------+---------+---------+---------+----------+-------------------+
```
*(Machine-readable version stored at `validation/candidate_scorecard.csv`)*

### 5.2 Application of Hard Gates
A candidate cannot win merely by accumulating points on easy data access. We enforce three non-negotiable hard gates:
1. **The Novelty Gate:** If a project replicates the core published thesis of Bansal1600 or public Kaggle work, it is disqualified. $\implies$ **Disqualifies Candidate 2 (DL Burst) and Candidate 6 (40 Profiling).**
2. **The Measurement Reliability Gate:** If the Combine tracking feature exhibits near-zero or negative test-retest reliability ($r \le 0.10$), it cannot support athlete-level scouting. $\implies$ **Disqualifies Candidate 3 (OL Kick-Slide, $r = -0.057$) and Candidate 5 (WR Routes, unrepeatable single reps).**
3. **The Outcome Validity Gate:** If the target regular-season outcome is unrecorded or requires speculative multi-stage spatial matching, it cannot support credible modeling. $\implies$ **Disqualifies Candidate 4 (DB Transition, 0 separation and 0 targets in `player_play.csv`).**

**Gate Verdict:** **Candidate 1 (EDGE Curvilinear Bend) is the ONLY candidate that passes all hard gates.**

### 5.3 Sensitivity to Alternative Weighting Schemes
To ensure the ranking is not an artifact of our chosen weights, we evaluated three alternative weight regimes:

```
+---------------------------------------------------------------------------------------------------+
| TABLE 3: SENSITIVITY OF RANKINGS UNDER ALTERNATIVE REASONABLE WEIGHTS                             |
+------------------------------------+--------------------+--------------------+--------------------+
| Weighting Regime                   | Top-Ranked Concept | Runner-Up Concept  | Strategic Result   |
+------------------------------------+--------------------+--------------------+--------------------+
| Baseline (Decision: 25%, Nov: 20%) | Cand 1 (7.00)      | Cand 6 (6.50)      | Cand 1 Wins        |
| Rigor & Sample Size First (30% St) | Cand 6 (7.45)      | Cand 1 (6.75)      | Cand 6 Fails Gate  |
| Front-Office Decision First (40% D)| Cand 1 (7.45)      | Cand 3 (6.42)      | Cand 1 Dominates   |
| Novelty & Differentiation (35% N)  | Cand 1 (7.05)      | Cand 3 (6.50)      | Cand 1 Dominates   |
+------------------------------------+--------------------+--------------------+--------------------+
```
- Under any regime prioritizing **Decision Value** or **Novelty**, Candidate 1 dominates decisively.
- While a "Sample Size First" weighting elevates Candidate 6 numerically, Candidate 6 is immediately struck down by the Novelty Hard Gate (scooped by Bansal Section 3).

---

## 6. The Strongest Evidence Against Choosing Each Leading Candidate

To maintain intellectual honesty, we document the single most damaging argument against choosing each leading candidate:

1. **Against Candidate 1 (EDGE Bend):**  
   *The sample size ($N = 29$) is perilously small, the quasi-binomial p-value ($p = 0.0538$) crosses alpha, test-retest reliability across $N=10$ athletes ($r = 0.488$) spans zero, and holdout RMSE in the 2023 draft class degrades by $-9.67\%$. A skeptical judge could dismiss this as an exploratory correlation on 29 players.*
2. **Against Candidate 6 (40 Speed Profiling):**  
   *It lacks novelty entirely. Guarav Bansal already published tracked 40 peak speed vs. stopwatch times for WRs in BDB 2027, and sports science literature on 40-yard splits has been saturated for twenty years.*
3. **Against Candidate 3 (OL Pass Protection):**  
   *The primary tracking feature (kick-slide set depth) has negative test-retest reliability ($r = -0.057$) across 118 athletes because coach whistles dictate rep duration, and kick-slide velocity fails to predict pressure allowed ($p = 0.227$).*
4. **Against Candidate 5 (WR Route Breaking):**  
   *Prospects run each route drill once with zero repeat testing, and empirical route burst correlates negatively with in-game man-coverage separation ($p = 0.010$).*
5. **Against Candidate 2 (DL Burst):**  
   *It is a 100% clone of Bansal1600's primary finding, and Combine 40 acceleration has $p = 0.698$ after controlling for body weight.*
6. **Against Candidate 4 (DB Transition):**  
   *The competition tables do not record individual separation or targets for defensive backs.*

---

## 7. The Definitive Strategic Decision

### 7.1 Primary Decision: MODIFY AND FORTIFY "QUANTIFYING THE ARC"
We definitively **REJECT A COMPLETE PIVOT** away from the pass-rush bend thesis.  
Every single proposed alternative either:
- Fails binding hard gates on outcome validity (DBs have zero target/separation data).
- Fails measurement reliability (OL kick-slide depth has $r = -0.057$; WR route drills have zero repeat reps and negative empirical correlations).
- Or has already been published by Guarav Bansal (DL shuttle burst, WR 40 peak speed).

Pivoting away from Bend would mean abandoning a project with strong domain utility, complete-case econometric validity, and high storytelling value, only to jump into an alternative that collapses upon contact with real data.

**HOWEVER, we also definitively REJECT keeping the Bend project in its current fragile state.**  
Submitting the existing draft as-is invites serious referee skepticism because:
1. It is vulnerable to the **Bansal Critique** (Bansal concluded position drills are unrepeatable and 0 of 144 tests survive).
2. It relies on boundary nominal significance ($p = 0.0465 - 0.0538$) on an instantaneous peak feature ($a_{c,\max}$) with only 10 repeat-tested athletes.
3. It risks being grouped with Sujan Majhi's generic "bend and burst" Kaggle notebook.

### 7.2 The Strategic Modification: "Quantifying the Arc 2.0"
We execute a **targeted methodological fortification**:

1. **Refine the Primary Feature from Peak to Sustained Centripetal Capacity:**  
   Instead of relying exclusively on noisy instantaneous maximum centripetal acceleration ($a_{c,\max}$, which has $r = 0.488$), elevate **90th Percentile Centripetal Acceleration ($a_{c,90}$)** and **Mean Arc Power**. Our kinematic audit (`final_readiness_report.md`, line 101) demonstrated that $a_{c,90}$ achieves **higher test-retest stability ($r = 0.586, p = 0.075$)** and remains robust to trajectory filtering.
2. **Directly Refute the Bansal Critique in the Manuscript:**  
   Include an explicit subsection titled *"Why Task-Specific Positional Drills Succeed Where Generic Trait Scans Fail"*. Acknowledge Bansal's finding that generic traits (speed, burst, brake, bend) across 144 tests fail multiple testing, and demonstrate why the hoop drill is the sole exception: **it is governed by a physical geometric boundary (the hoop circle) that forces sustained centripetal acceleration, directly isolating perimeter turning mechanics.**
3. **Elevate Complete-Case & Exposure-Weighted Econometrics:**  
   Present the model frontier transparently: Complete-Case OLS ($N=29, p=0.0154$), Opportunity-Weighted WLS ($p = 0.0434$), and Full Qualified Cohort ($N=40, p=0.0168$). Be fully transparent that quasi-binomial overdispersion moves significance to $p = 0.0538$, framing the metric as an **investigative pre-draft screening signal that solves the 63.3% 3-cone opt-out crisis**.
4. **Best Backup Hypothesis:**  
   **Candidate 3 (OL Pass Protection — Tackle Vertical Sets vs. Speed-to-Power Conversion).** If external reviewers demand an alternative, preserve Candidate 3 as a secondary investigation, but restrict it strictly to offensive tackles ($N=24$) analyzing kick-slide posture decay rather than raw set depth.

### 7.3 The Distinguishing Experiment
To definitively solidify Candidate 1 over any alternative, the critical empirical experiment to execute next is:
> **The Sustained Arc Power & Kinematic Stability Refinement:** Refit the econometric models using **$a_{c,90}$ (90th percentile centripetal acceleration)** and test whether it reduces out-of-sample RMSE degradation in the 2023 holdout cohort while maintaining $p < 0.05$ under HC3 and bootstrap estimation.

---

## 8. Final Recommendation

Our comprehensive data audit and competitive review demonstrate that **fortifying "Quantifying the Arc" around sustained curvilinear pass-rush bend gives us the strongest credible position to become a $10,000 finalist**. Every alternative candidate position group fails critical hard gates—defensive back coverage lacks individual player-level outcomes in the competition tables, offensive line kick-slide depth has negative test-retest reliability ($r = -0.057$), wide receiver route drills exhibit perverse negative correlations with separation, and linear burst was already scooped by Guarav Bansal's public repository. We must not execute an ungrounded pivot to a broken alternative; instead, we must upgrade the bend project by replacing noisy instantaneous peak bend with sustained 90th percentile centripetal capacity ($r = 0.586$), directly addressing the Bansal reliability critique in the text, and leaning into our decisive scouting decision value: providing NFL front offices with an objective cornering evaluation that solves the 63.3% 3-cone opt-out crisis and unlocks actionable Day 3 draft arbitrage.
