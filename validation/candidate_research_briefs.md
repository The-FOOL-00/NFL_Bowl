# Comprehensive Research Briefs: Eight Candidate Hypotheses

**Audit Date:** October 10, 2026  
**Deliverable File:** [`validation/candidate_research_briefs.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/candidate_research_briefs.md)  
**Authors:** Coordinated Research Team (NFL Operations Analyst, Former Scouting Director, Sports Biomechanist, Senior Statistician, Machine Learning Specialist, Strategist, BDB Judge)  
**Scope:** Exhaustive evaluation of eight distinct candidate research hypotheses spanning all competition position groups and tracking drill regimes.

---

## Portfolio Overview

```
+-------------------------------------------------------------------------------------------------------------------------+
| EIGHT CANDIDATE HYPOTHESIS PORTFOLIO SUMMARY                                                                            |
+----+-----------------------+---------------+-----------------------------+----------------------------------------------+
| #  | Candidate Title       | Position      | Combine Drill Signal        | Target NFL Regular-Season Outcome            |
+----+-----------------------+---------------+-----------------------------+----------------------------------------------+
| 1  | Pass-Rush Bend        | EDGE (DE/OLB) | RUN_THE_HOOP_DRILL (a_c)    | Quick Pressure Rate (<2.5s) on pass rushes   |
| 2  | Shuttle Movement Xfer | DL / All      | SHORT_SHUTTLE (Burst/Brake) | In-game regular-season burst & top speed     |
| 3  | DL First-Step Launch  | DL / EDGE     | PASS_RUSH_DRILL (1.0s Speed)| In-game player_get_off & pressure rate       |
| 4  | WR Route Break Apex   | WR            | DAGGER/CURL/SLANT (Decel)   | Separation at pass forward on cutting routes |
| 5  | DB Transition Latency | DB (CB/S)     | BACK_PEDAL_TRANSITION_45    | Coverage EPA allowed & cushion maintenance   |
| 6  | OL Kick-Slide Depth   | OL (Tackles)  | PASS_RUSH_DROP (Slide Depth)| Regular-season pressure allowed rate (<2.5s) |
| 7  | RB Cut Deceleration   | RB            | WAVE DRILL / 40 (Burst/Cut) | Yards after contact & rushing EPA per carry  |
| 8  | TE Seam Route Accel   | TE            | WHEEL/IN/FLAT (Exit Accel)  | Contested target catch rate & targeted EPA   |
+----+-----------------------+---------------+-----------------------------+----------------------------------------------+
```

---

## Candidate Brief 1: EDGE Pass-Rush Curvilinear Bend in the Run-the-Hoop Drill

### 1. Research Question
Does centripetal acceleration capacity derived from 10 Hz optical tracking in the Combine `RUN_THE_HOOP_DRILL` provide incremental explanatory and predictive validity for rookie regular-season quick pressure generation (<2.5s) beyond electronic 10-yard splits, prospect body mass, and draft capital?

### 2. Football Mechanism
Edge rushers attacking from outside alignments (5-technique / wide-9) must navigate a curved arc around the offensive tackle's pass set at a depth of 7.0–8.0 yards. If an edge rusher cannot generate sufficient normal (centripetal) acceleration to bend his path toward the pocket apex, linear inertia carries him wide past the quarterback ("running past the pocket"). Generating quick pressure in under 2.50 seconds requires sustaining high speed while turning tightly ($a_c = v^2 \kappa > 7.5\text{ yd/s}^2$).

### 3. Historical or Scouting Motivation
NFL scouts have evaluated pass-rush "bend" and "ankle flexion" subjectively on tape for decades. The 3-cone drill was designed to test this, but suffers from an acute **opt-out crisis**: 63.6% of drafted EDGE prospects (42 of 66) skip the 3-cone drill at the Combine. Conversely, 93.9% of EDGE prospects run the positional hoop drill, offering an objective, standardized sensor-tracked alternative.

### 4. Exact Combine Drill and Movement Signal
- **Drill:** `RUN_THE_HOOP_DRILL` (10 Hz Zebra optical tracking).
- **Signal:** Instantaneous Frenet-Serret curvature $\kappa(t) = |\dot{x}\ddot{y} - \dot{y}\ddot{x}| / (\dot{x}^2 + \dot{y}^2)^{3/2}$ and centripetal acceleration proxy $a_c(t) = v(t)^2 \kappa(t)$ smoothed via Savitzky-Golay filters ($w=11\text{ frames}, p=2$). Primary metric is Peak Centripetal Acceleration ($a_{c,\max} = \max_t a_c(t)$), with 90th percentile ($a_{c,90}$) evaluated for stability.

### 5. Exact Regular-Season Game Outcome
Rookie regular-season **Quick Pressure Rate (<2.5s)**: credited on non-nullified pass plays where the defender generated a pressure (sack, hit, or hurry) with `time_to_pressure < 2.50` seconds under Candidate 2A denominator (confirmed pass rushes excluding explicit coverage drops, $N=4,723$ plays).

### 6. Required Source Tables and Join Keys
- `combine_tracking.csv` joined to `combine_results.csv` on `nfl_id` and `draft_year`.
- `players.csv` joined on `nfl_id` for position mapping (`DE`, `OLB`).
- `games.csv` joined to `player_play.csv` on `game_id` to filter rookie regular seasons (`season == draft_year`, `season_type == 'REG'`).

### 7. Sample-Size and Cohort Feasibility
- 66 total drafted EDGE prospects across 2023–2025.
- 62 prospects in `RUN_THE_HOOP_DRILL` (93.9% coverage).
- 40 prospects with $\ge 20$ rookie regular-season pass-rush opportunities.
- **$N = 29$ complete cases** with recorded electronic 10-yard split, body mass, and draft pick (11 prospects opted out of the 40/10-split).

### 8. Likely Confounders
Offensive tackle pass-protection grade, chip blocks from tight ends/running backs, blitz scheme context, quarterback time-to-throw, and draft capital / draft round.

### 9. Repeatability Requirements
Test-retest stability across repeated trials. Across all 10 repeat-tested DL prospects in the competition data: Pearson $r = 0.488$ ($p = 0.152$, 95% CI: $[-0.20, +0.85]$); across 6 repeated EDGE prospects: $r = 0.542$. For 90th percentile bend: $r = 0.586$.

### 10. Relevant Prior Work
- Guarav Bansal (2026), *"Measure the Athlete, Not the Drill"*, implemented $a_{\text{lat}} = v^2/r$ but only tested trait transfer to game tracking (finding $\rho = -0.0015$).
- Sujan Majhi (2026), *"the bend and the burst"*, public Kaggle EDA notebook.

### 11. Potential Novelty
First study to connect differential-geometry Frenet-Serret centripetal acceleration in Combine tracking directly to NFL regular-season quick pressure production (<2.5s) in an econometric framework controlling for 10-split, mass, and draft pick.

### 12. Practical Decision the Result Could Improve
Pre-draft talent valuation and Day 3 draft board arbitrage: identifies undervalued high-bend prospects (e.g., Javon Solomon, Cedric Johnson) and flags overvalued straight-line athletes lacking cornering flexibility (e.g., Tyler Baron). Solves the 63.6% 3-cone opt-out crisis.

### 13. Potential Visualization
- 2D Frenet-Serret trajectory arc plot comparing high-bend vs. low-bend rusher trajectories around the hoop.
- Partial regression leverage plot showing quick pressure rate against Peak Bend controlling for 10-split and mass.
- Pre-Draft Arbitrage Board contrasting draft position against tracked bend.

### 14. Statistical Plan
Nested OLS regressions with heteroskedasticity-consistent HC3 standard errors; Grouped-Binomial logistic GLM with quasi-binomial overdispersion adjustment; 2,000-athlete block bootstrapping; 3-fold leave-one-draft-year-out cross-validation.

### 15. Main Failure Conditions
- Small sample size ($N=29$).
- Boundary significance: Quasi-binomial $p = 0.0540$ crosses alpha; Solomon-excluded $p = 0.1048$.
- Mixed out-of-sample generalization: 2023 holdout cohort degrades by -9.7%.

### 16. What Evidence Would Convince an NFL Analyst
Evidence that adding Peak Bend explains an incremental +18.8% of quick-pressure variance over the 10-yard split ($p = 0.0153$) and successfully identifies late-round productive rushers who were unrated by the 3-cone drill.

---

## Candidate Brief 2: Combine Burst, Braking, and Short-Shuttle Movement Transfer

### 1. Research Question
Do continuous burst (tangential acceleration) and braking (tangential deceleration) profiles derived from the Combine `SHORT_SHUTTLE` and `FORTY_YARD_DASH` predict in-game regular-season kinematic movement intensity better than official stopwatch times?

### 2. Football Mechanism
The short shuttle tests lateral braking into a 180-degree plant followed by explosive drive-phase burst. In live games, players constantly accelerate and decelerate within tight spatial pockets. If an athlete has superior neuromuscular braking capacity, they should reach higher peak decelerations and re-accelerations in games.

### 3. Historical or Scouting Motivation
The 5-10-5 pro agility shuttle is a standard Combine test, but hand-timing and laser splits measure only total elapsed time, hiding whether an athlete won the drill through elite entry braking or superior exit acceleration.

### 4. Exact Combine Drill and Movement Signal
- **Drills:** `SHORT_SHUTTLE` (170 participants) and `FORTY_YARD_DASH` (418 participants).
- **Signals:** Maximum tangential acceleration ($\max a_{\text{tan}}$), minimum tangential acceleration (braking, $\min a_{\text{tan}}$), and 90th percentile scalar speed ($s_{90}$).

### 5. Exact Regular-Season Game Outcome
In-game 90th percentile peak acceleration and deceleration across all regular-season snaps from `game_tracking_{2023,2024,2025}.csv`.

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `combine_results.csv` on `nfl_id`; fused with `game_tracking_*.csv` on `nfl_id` across 250,000+ player-snaps.

### 7. Sample-Size and Cohort Feasibility
- 170 prospects in `SHORT_SHUTTLE` (42 with 2+ reps).
- 104 prospects with $\ge 50$ regular-season snaps.
- High sample size and complete-case linkage.

### 8. Likely Confounders
Player snap volume, offensive/defensive play type, field surface (turf vs. grass), weather, and game blowout score differential.

### 9. Repeatability Requirements
Moderate test-retest reliability across repeated short shuttle trials ($r \approx 0.55 - 0.65$).

### 10. Relevant Prior Work
- **Guarav Bansal (2026), `bansal1600/kaggle-NFL-big-data-2027`**: This exact question was the primary thesis of Bansal's public GitHub repository.

### 11. Potential Novelty
**FATAL DEFICIT (ZERO NOVELTY).** Completely scooped by Bansal (2026). Section 3 of Bansal's paper already published the exact correlations between short shuttle burst/braking and in-game burst/braking ($\rho = 0.58$ and $\rho = 0.64$).

### 12. Practical Decision the Result Could Improve
Player conditioning and athletic profiling, but minimal draft board leverage beyond existing shuttle times.

### 13. Potential Visualization
Bivariate scatter plot of Combine shuttle burst vs. NFL game burst.

### 14. Statistical Plan
Partial rank correlations controlling for weight and position; family-wise permutation tests.

### 15. Main Failure Conditions
Immediate referee disqualification for duplicating an existing public GitHub submission.

### 16. What Evidence Would Convince an NFL Analyst
Cannot convince an analyst of an insight they have already read on GitHub.

---

## Candidate Brief 3: Defensive Line First-Step Launch Mechanics & Pass-Rush Production

### 1. Research Question
Does instantaneous launch acceleration ($a_{\text{tan}}$ at $t \le 1.0\text{s}$) in the Combine `PASS_RUSH_DRILL` or 40-yard dash predict NFL rookie get-off speed (`player_get_off`) and pressure generation better than the official 10-yard split?

### 2. Football Mechanism
Defensive linemen must fire out of a three-point stance at the snap. An explosive first step threatens the offensive lineman's pass set before the blocker can establish anchor.

### 3. Historical or Scouting Motivation
Coaches emphasize "get-off" as the primary prerequisite for interior and edge pressure. Scouts visually evaluate first-step explosion during on-field drills.

### 4. Exact Combine Drill and Movement Signal
- **Drill:** `PASS_RUSH_DRILL` (118 DL participants, 106 with 2+ reps) and `FORTY_YARD_DASH` (93 DL participants).
- **Signal:** Instantaneous speed at $1.0\text{s}$ post-movement trigger, peak initial tangential acceleration ($\max a_{\text{tan}}$), and peak jerk ($da/dt$).

### 5. Exact Regular-Season Game Outcome
Mean rookie in-game get-off time (`player_play.player_get_off`, seconds from snap to forward movement) and pressure rate across regular-season pass snaps.

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `player_play.csv` on `nfl_id` where `player_get_off.notna()`.

### 7. Sample-Size and Cohort Feasibility
- 118 DL prospects in `PASS_RUSH_DRILL`; 81 qualifiers with $\ge 20$ in-game get-off records.
- $N = 42$ EDGE rushers with complete 10-yard splits and regular-season get-off data.

### 8. Likely Confounders
Cadence variation (hard count, silent count), line-of-scrimmage alignment (2-point vs. 3-point stance), offensive pass set, and player body weight.

### 9. Repeatability Requirements
High repeatability in `PASS_RUSH_DRILL` ($r \approx 0.65 - 0.75$).

### 10. Relevant Prior Work
Bansal (2026) evaluated DL burst; Next Gen Stats publishes in-game get-off times.

### 11. Potential Novelty
Low. Sensor acceleration in straight-line drive phases has been extensively studied.

### 12. Practical Decision the Result Could Improve
Evaluating interior penetrators vs. run-stopping space eaters.

### 13. Potential Visualization
Time-series acceleration profile comparing first-step curves of elite vs. average rushers.

### 14. Statistical Plan
Multiple regression predicting in-game `player_get_off` controlling for 10-split and body weight.

### 15. Main Failure Conditions
- **Empirical Failure:** In our direct test (`test_forty_dl.py`), after controlling for body weight ($t = +3.826, p < 0.001$) and official 10-split ($t = +1.356, p = 0.179$), sensor launch speed has **$t = +0.389, p = 0.698$ (zero incremental predictive value)**.
- First-step speed is heavily dominated by body mass.

### 16. What Evidence Would Convince an NFL Analyst
Evidence that sensor launch speed explains get-off variance beyond the 10-yard split—which the data explicitly refute ($p = 0.698$).

---

## Candidate Brief 4: Wide Receiver Route Break Deceleration & Separation

### 1. Research Question
Does tracked braking deceleration entering the route apex ($\min a_{\text{tan}}$) and exit burst in Combine route drills predict regular-season separation at pass forward on cutting routes against man coverage?

### 2. Football Mechanism
Against man coverage, wide receivers create separation by dropping their hips rapidly, violently decelerating at the route stem, and exploding out of the break. Receivers who cannot decelerate efficiently round off their routes, allowing defensive backs to maintain tight coverage leverage.

### 3. Historical or Scouting Motivation
Scouts evaluate route running as "sharpness" or "deceleration into the break". Stopwatch tests measure only straight-line speed, ignoring the braking ability required to run curls, digs, and out routes.

### 4. Exact Combine Drill and Movement Signal
- **Drills:** `DAGGER_ROUTE_LEFT` (107 WRs), `CURL_ROUTE_RIGHT` (103 WRs), `SLANT_ROUTE_LEFT` (107 WRs).
- **Signal:** Peak braking deceleration entering the break apex ($\min a_{\text{tan}}$), angular velocity of heading change ($d\theta/dt$), and exit acceleration.

### 5. Exact Regular-Season Game Outcome
Mean separation at pass forward (`player_play.separation_at_pass_forward`) on cutting routes (`SLANT`, `OUT`, `IN`, `CORNER`, `HITCH`) against `MAN_COVERAGE`.

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `player_play.csv` on `nfl_id` where `route_ran` and `separation_at_pass_forward` are non-null.

### 7. Sample-Size and Cohort Feasibility
- 107 WR prospects in route drills.
- 70 WRs with $\ge 20$ rookie regular-season routes with recorded separation; 57 complete cases with 10-split.

### 8. Likely Confounders
Quarterback throw accuracy, defensive back coverage technique (press vs. off-man), pass-rush pressure affecting throw timing, and route stem depth.

### 9. Repeatability Requirements
**FATAL DEFICIT:** Over 95% of WRs ran each route drill **exactly once** (repeat attempts exist for only 3 to 8 players). Test-retest reliability cannot be calculated.

### 10. Relevant Prior Work
Bansal (2026) evaluated 43 route-drill-to-game pairs and found 38 of 43 had $|\rho| < 0.25$ with mixed signs.

### 11. Potential Novelty
Moderate theoretical novelty, but scientifically invalid due to unrepeatable single-rep drills.

### 12. Practical Decision the Result Could Improve
Evaluating route-running technicians vs. pure vertical deep threats.

### 13. Potential Visualization
Trajectory curvature and speed profile entering and exiting a curl route break.

### 14. Statistical Plan
OLS regression of separation on route braking controlling for 40 speed and body weight.

### 15. Main Failure Conditions
- **Empirical Directional Inversion:** In our empirical test (`test_cutting_and_yac.py`), drill burst entered with a **statistically significant negative coefficient** on in-game separation ($\beta = -0.0587, p = 0.010$)—faster drill burst produced *worse* separation in games.
- Coach pacing and ball delivery distort rep mechanics.

### 16. What Evidence Would Convince an NFL Analyst
Evidence that drill sharpness positively predicts game separation—which the data directly contradict ($p = 0.010$, negative sign).

---

## Candidate Brief 5: Defensive Back Backpedal-to-Break Transition Mechanics

### 1. Research Question
Does transition pause latency (time spent at speed $< 1.5\text{ yd/s}$ during directional reversal) in the Combine `BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION` drill predict rookie NFL coverage efficiency?

### 2. Football Mechanism
Defensive backs backpedal to keep the receiver in front while reading route stems. When the receiver breaks, the DB must transition out of the backpedal, open his hips, and drive forward to contest the pass. Hesitation or a high center of mass creates a "click-and-close" latency that surrenders open separation.

### 3. Historical or Scouting Motivation
Coaches emphasize "fluid hips" and "quick transition" in DB evaluation. Scouts watch the backpedal drill closely to identify stiff cornerbacks who must be converted to safety.

### 4. Exact Combine Drill and Movement Signal
- **Drill:** `BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION` (122 DBs, 119 with 2+ reps).
- **Signal:** Transition duration (dwell time where $s < 1.5\text{ yd/s}$ during heading reversal) and break burst acceleration.

### 5. Exact Regular-Season Game Outcome
Intended target: Coverage EPA allowed, target rate, or cushion maintenance on pass snaps.

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `player_play.csv` on `nfl_id` where `coverage_assignment.notna()`.

### 7. Sample-Size and Cohort Feasibility
- 122 DBs in transition drill (97.5% repeat rate).
- 66 DBs with $\ge 50$ rookie coverage snaps.
- **FATAL OUTCOME BARRIER:** In `player_play.csv`, **`target == True` is 100% null (0 records) for defensive backs**, and **`separation_at_pass_forward` is 100% null (0 records) for defensive backs**. The fields exist exclusively on the offensive receiver row.

### 8. Likely Confounders
Scheme coverage shell (Cover 1 vs. Cover 3 vs. Quarters), safety help over the top, pass rush intensity, and targeted receiver quality.

### 9. Repeatability Requirements
High drill participation, but Bansal (2026) found DB drill retest reliability was low ($\rho = 0.06 - 0.12$).

### 10. Relevant Prior Work
BDB 2021 coverage responsibility models (Stern et al.).

### 11. Potential Novelty
High theoretical novelty, but blocked by data infrastructure.

### 12. Practical Decision the Result Could Improve
Evaluating press-man vs. off-zone cornerbacks.

### 13. Potential Visualization
Spatial trajectory of backpedal deceleration, heading pivot, and break acceleration.

### 14. Statistical Plan
Would require building a complex, ad-hoc spatial matching model across 22 million game tracking frames to guess the assigned defender.

### 15. Main Failure Conditions
- **Fatal Data Barrier:** Individual coverage outcomes do not exist in the competition tables for DBs.
- Guessing coverage assignments via nearest-defender algorithms introduces severe spatial confounding that judges will penalize.

### 16. What Evidence Would Convince an NFL Analyst
Direct coverage success metrics on identified assignments—which the dataset does not provide.

---

## Candidate Brief 6: Offensive Line Pass-Set Kick-Slide Mechanics & Pressure Allowed

### 1. Research Question
Does tracked kick-slide set depth, peak backward velocity, and lateral stability in the Combine `PASS_RUSH_DROP` drill predict regular-season pass protection efficiency (pressure allowed rate, peak pressure probability allowed) for offensive tackles?

### 2. Football Mechanism
Offensive tackles must execute explosive backward vertical sets to reach the cornering depth before the edge rusher turns the corner. If a tackle's kick-slide lacks depth or velocity, the edge rusher beats him on a high-side speed rush. Conversely, if a tackle oversets, he leaves an inside lane open.

### 3. Historical or Scouting Motivation
Evaluating tackle pass sets is a cornerstone of offensive line scouting. Traditional testing (40-yard dash, bench press) does not measure backward or lateral movement in a football-specific pass set.

### 4. Exact Combine Drill and Movement Signal
- **Drill:** `PASS_RUSH_DROP` (120 OL participants, 118 with 2+ reps—98.3% repeat rate).
- **Signal:** Vertical set depth ($\max |\Delta y|$), peak backward speed ($v_{\text{back}}$), and lateral stability metrics.

### 5. Exact Regular-Season Game Outcome
Pressure allowed rate (`player_play.pressure_allowed` sum / count) and mean `peak_pressure_probability_allowed` on confirmed pass protection snaps ($N = 25,017$ snaps across 84 rookie OL).

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `player_play.csv` on `nfl_id` where `pressure_allowed.notna()`.

### 7. Sample-Size and Cohort Feasibility
- 120 OL prospects in `PASS_RUSH_DROP`.
- 57 OL with $\ge 50$ rookie pass snaps (24 Tackles, 28 Guards, 5 Centers).
- For Tackles alone: $N = 24$ total, $N = 20$ complete cases with 10-split.

### 8. Likely Confounders
Opposing edge rusher quality, quarterback pocket drift, play-action vs. true dropback pass sets, and interior help (slide protection).

### 9. Repeatability Requirements
**FATAL RELIABILITY TRAP:** In our empirical audit (`test_ol_pass_protection.py`), across 118 repeat-tested OL, kick-slide set depth test-retest reliability is **$r = -0.057$ (literally unrepeatable noise)**. Why? Because coaches direct the drill and whistle the rep to a stop at arbitrary distances.

### 10. Relevant Prior Work
BDB 2023 pass protection models; offensive line analytics literature.

### 11. Potential Novelty
High domain interest, but fatally undermined by measurement invalidity.

### 12. Practical Decision the Result Could Improve
Evaluating offensive tackle pass protection viability.

### 13. Potential Visualization
Kick-slide set depth trajectory plot comparing starting tackles against backups.

### 14. Statistical Plan
OLS regression of pressure allowed rate on kick-slide velocity controlling for draft pick and weight.

### 15. Main Failure Conditions
- **Fatal Measurement Unreliability:** $r = -0.057$ test-retest reliability.
- **Statistical Insignificance:** In an empirical regression on Tackles ($N=24$), draft pick dominates ($p = 0.029$), while kick-slide speed is completely non-significant ($t = -1.247, p = 0.227$).

### 16. What Evidence Would Convince an NFL Analyst
Proof that kick-slide depth is a reliable individual trait that predicts pass protection—which the data directly refute ($r = -0.057, p = 0.227$).

---

## Candidate Brief 7: Running Back Cut Mechanics & Rushing Production

### 1. Research Question
Do continuous braking and cutting mechanics in Combine drills predict regular-season rushing efficiency (yards after contact, rush EPA per carry) for rookie running backs?

### 2. Football Mechanism
Running backs must press the line of scrimmage, plant their outside foot, and make sharp directional cuts to exploit cutback lanes, followed by explosive burst through the second level.

### 3. Historical or Scouting Motivation
Evaluating a running back's "vision and cutback burst" has traditionally relied on subjective film review.

### 4. Exact Combine Drill and Movement Signal
Intended signal: Cut angle velocity and acceleration out of the cut in RB drills.

### 5. Exact Regular-Season Game Outcome
Yards after contact, rush yards over expected, and rush EPA per attempt.

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `player_play.csv` on `nfl_id` for running backs.

### 7. Sample-Size and Cohort Feasibility
**FATAL DATA ABSENCE (ZERO COHORT IN COMPETITION DATA):**
- In `players.csv`, **only 1 player** has position `RB` (nfl_id 58249).
- In `combine_results.csv`, position groups are restricted strictly to `DB`, `OL`, `DL`, `WR`, `TE`.
- **Zero running backs exist in the competition dataset.**

### 8. Likely Confounders
Offensive line run blocking, defensive box count, run concept (zone vs. gap/power).

### 9. Repeatability Requirements
Cannot be evaluated due to absence of data.

### 10. Relevant Prior Work
BDB 2020 rushing models (RYOE).

### 11. Potential Novelty
N/A.

### 12. Practical Decision the Result Could Improve
Evaluating running back draft stock.

### 13. Potential Visualization
N/A.

### 14. Statistical Plan
Infeasible.

### 15. Main Failure Conditions
Complete absence of running backs in the official competition tables.

### 16. What Evidence Would Convince an NFL Analyst
Cannot be pursued under competition rules.

---

## Candidate Brief 8: Tight End Route Acceleration & Contested Target Efficiency

### 1. Research Question
Does acceleration out of intermediate route breaks in Combine positional drills predict rookie regular-season contested catch efficiency and targeted EPA for tight ends?

### 2. Football Mechanism
Tight ends are physical mismatches working the middle of the field against linebackers and safeties. Creating functional separation requires bursting out of stem breaks to establish body leverage at the catch point.

### 3. Historical or Scouting Motivation
Modern NFL offenses prioritize "move" tight ends who function as primary receiving weapons (e.g., Travis Kelce, Sam LaPorta). Evaluating route dynamism is critical for pre-draft grading.

### 4. Exact Combine Drill and Movement Signal
- **Drills:** `WHEEL_ROUTE_LEFT` (40 TEs), `IN_ROUTE_LEFT` (40 TEs), `FLAT_ROUTE_LEFT` (42 TEs), `HOOK_ROUTE_RIGHT` (41 TEs).
- **Signal:** Tangential acceleration exiting the break and speed retention.

### 5. Exact Regular-Season Game Outcome
Catch rate over expected and EPA per target on rookie regular-season pass plays (`player_play.target == True`).

### 6. Required Source Tables and Join Keys
`combine_tracking.csv` joined to `player_play.csv` on `nfl_id` where `target == True`.

### 7. Sample-Size and Cohort Feasibility
- 42 drafted TEs in `combine_results.csv`.
- Only 26 TEs recorded at least 1 target in their rookie regular season.
- **Only 15 TEs recorded $\ge 15$ targets** (insufficient statistical power).
- Route drills have **0 repeated attempts** (100% single-rep).

### 8. Likely Confounders
Quarterback quality, offensive scheme, contested catch coverage density, and tight end blocking snap share.

### 9. Repeatability Requirements
Zero repeated attempts in TE route drills (test-retest reliability cannot be calculated).

### 10. Relevant Prior Work
Tight end receiving efficiency literature.

### 11. Potential Novelty
Moderate, but undermined by sample-size deficit.

### 12. Practical Decision the Result Could Improve
Evaluating dual-threat tight ends.

### 13. Potential Visualization
TE route trajectory with velocity color gradient.

### 14. Statistical Plan
Linear regression of targeted EPA on exit acceleration.

### 15. Main Failure Conditions
- Severe sample-size bottleneck ($N=15$ qualifiers).
- Zero repeat attempts (untestable measurement reliability).
- Confounded by low target volume.

### 16. What Evidence Would Convince an NFL Analyst
Evidence on a robust sample—which 15 tight ends cannot deliver.
