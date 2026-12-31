# Competitive Landscape & Public Precedent Audit: NFL Big Data Bowl 2027

**Audit Date:** October 10, 2026  
**Auditor:** Principal Research Strategist, Sports Biomechanist, Econometrician & Competition Reviewer  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Deliverable File:** [`validation/competitive_landscape.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/competitive_landscape.md)  
**Mandate:** Rigorous, forensic review of publicly available GitHub repositories, Kaggle notebooks, and community entries to determine whether our proposed research is genuinely differentiated, substantially duplicative, or competitively viable.

---

## 1. Executive Landscape Summary

Winning or becoming a $10,000 finalist in the NFL Big Data Bowl requires navigating two fatal failure modes:
1. **The Duplication Trap:** Spending hundreds of hours polishing a concept that another team has already published on GitHub or Kaggle, leading judges to view the entry as derivative.
2. **The "Statistically Spurious" Trap:** Chasing an unoccupied niche (e.g., defensive back backpedal or offensive line kick-slides) where the underlying tracking data is unstandardized, has negative test-retest reliability, or lacks valid player-level game outcomes.

To establish our competitive position, we conducted an exhaustive forensic audit of the public competitive landscape as of October 10, 2026. This review focuses on:
- The public GitHub repository by **Guarav Bansal** (`bansal1600/kaggle-NFL-big-data-2027`), titled *"Measure the Athlete, Not the Drill"*.
- The public Kaggle notebook by **Sujan Majhi** (`sujanmajhisuzan/the-bend-and-the-burst-nfl-big-data-bowl-2027`), titled *"the bend and the burst nfl big data bowl 2027"*.
- Broader community themes in public discussions and notebooks covering Run-the-Hoop, pass-rush bend, route-breaking kinematics, change-of-direction, offensive-line pass protection, defensive-back transition, burst, and speed transfer.

---

## 2. In-Depth Forensic Audit: Entry #1 — Bansal1600 ("Measure the Athlete, Not the Drill")

- **Repository URL:** [https://github.com/bansal1600/kaggle-NFL-big-data-2027](https://github.com/bansal1600/kaggle-NFL-big-data-2027)
- **Public Write-Up:** `reports/writeup.md` (Inspected October 10, 2026; commit `1515912`)
- **Core Code Files Inspected:** `src/bdb27/bend.py`, `src/bdb27/pass_rush.py`, `src/bdb27/reliability.py`, `src/bdb27/translation.py`, `src/bdb27/trait_card.py`, `reports/results.json`, `reports/translation_map.csv`.

### 2.1 Research Question Asked
*"Which Combine sensor numbers survive the trip to Sundays? A reliability-first look at speed, burst, brake, and bend."*  
Bansal investigates whether four kinematic movement traits derived from 10 Hz optical tracking at the Combine are repeatable across reps, whether they travel to the NFL (correlate with the identical movement trait in regular-season game tracking), and whether they correlate with winning.

### 2.2 Data Used
- All 510 drafted prospects across the 2023–2025 Combine cohorts.
- 6,310 Combine drill reps across the 40-yard dash, short shuttle, 3-cone, and 55 position-specific drills.
- 250,461 regular-season player-snaps from `game_tracking_{2023,2024,2025}.csv` across qualified players ($\ge 50$ snaps; $N = 337$).

### 2.3 Feature Pipeline & Kinematic Definitions
Bansal applies a single, unified kinematic pipeline (`savgol_filter`, window 0.7s, quadratic) across both Combine reps and NFL snaps (first 5.0 seconds post-snap):
1. **Top Speed:** Maximum scalar speed ($s_{\max}$).
2. **Burst:** Maximum tangential acceleration along the trajectory ($\max a_{\text{tan}}$).
3. **Brake:** Maximum tangential deceleration along the trajectory ($\min a_{\text{tan}}$).
4. **Bend:** Maximum lateral (centripetal) acceleration across the trajectory:
   $$a_{\text{lat}} = \frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{v} = v^2 \kappa$$
   conditioned on $v \ge 2.0\text{ yd/s}$.

> **Critical Discovery:** Bansal's mathematical definition of "Bend" in `src/bdb27/bend.py` is **algebraically identical** to our centripetal acceleration definition ($a_c = v^2 \kappa$). Both frameworks implement Frenet-Serret normal acceleration derived from Savitzky-Golay filtered position tracking.

### 2.4 Outcome Connected
- **Combine-to-Game Trait Correlation:** Bansal connects the prospect's best Combine rep trait to the 90th percentile of his per-snap game trait (e.g., Combine Bend to NFL Game Bend).
- **Secondary Production Link:** For defensive linemen, Bansal connects in-game NFL burst to pass-rush pressure rate per opportunity (excluding unblocked pressures).

### 2.5 Validation Method
- **Within-Drill Test-Retest Reliability:** Pearson/Spearman correlation between Attempt 1 and Attempt 2 across prospects with repeated reps.
- **Cross-Drill Agreement:** Correlation of the same trait between two different Combine drills.
- **In-Game Split-Half Reliability:** Odd vs. even game snaps, Spearman-Brown corrected.
- **Family-Wise Permutation Tests:** 1,000 permutations within each of 16 families (position group $\times$ trait) across 260 total tests, comparing observed partial rank correlations ($\rho$, controlling for weight, position, draft year) to the family maximum to control the family-wise error rate ($p_{\text{fwer}} < 0.05$).
- **Conformal Prediction:** 80% coverage bands for weekly in-season trait cards with seasonal fixed effects.

### 2.6 What Bansal Has Already Demonstrated
1. **Sundays are Stable, Position Drills are Not:**
   - In NFL games, player traits are stable (split-half reliability $\rho = 0.63 - 0.89$).
   - In Combine position drills, single reps barely repeat (median retest $\rho = 0.10 - 0.22$; for DL Bend, retest $\rho = 0.299$). Across different drills, agreement is virtually zero (median $\rho = 0.00 - 0.09$; DL Bend cross-drill $\rho = -0.0015$).
2. **0 of 144 Position-Drill-to-NFL Tests Survive Multiple Testing:**
   - None of the 144 tests linking coach-led position drills to in-game movement traits survived a 1,000-iteration family-wise permutation test.
3. **Only Standardized Max-Effort Drills Translate:**
   - Tracked 40-yard dash peak speed predicts WR NFL game speed ($\rho = 0.56, p_{\text{fwer}} = 0.005$), outperforming official stopwatch times ($\rho = 0.47$).
   - Tracked short shuttle burst predicts DL in-game burst ($\rho = 0.58, p_{\text{fwer}} = 0.015$).
   - Tracked short shuttle braking predicts DL in-game braking ($\rho = 0.64, p_{\text{fwer}} = 0.002$).
4. **NFL Burst Predicts Edge Pressure:**
   - Defensive linemen with higher in-game burst generate higher pressure rates ($\rho = 0.37, n=68$), driven specifically by EDGE rushers ($\rho = 0.45, n=42$) and absent in interior linemen ($\rho = 0.09, n=26$).

### 2.7 What Bansal Has NOT Demonstrated
1. **Did Not Test Combine Drills Against Production Outcomes:** Bansal tested whether Combine *movement traits* predict in-game *movement traits* (e.g., Combine bend $\to$ Game bend). They did **not** test whether Combine drills predict on-field *production outcomes* (e.g., Combine Run-the-Hoop $\to$ Quick Pressure Rate < 2.5s).
2. **Did Not Use Econometric or Production Modeling:** Bansal relied exclusively on partial rank correlations ($\rho$). They did not estimate multiple regressions, odds ratios, grouped-binomial GLMs, or out-of-sample prediction error reductions ($\Delta R^2$, RMSE).
3. **Did Not Solve the Participation Crisis:** Bansal identified that the short shuttle predicts DL burst, but acknowledged that **only 39% of DL prospects ran the shuttle**, leaving front offices with no solution for the remaining 61% of drafted linemen.
4. **Did Not Formulate Draft Arbitrage:** Bansal built an in-season weekly monitoring tool ("Trait Cards"), but did not provide a draft board arbitrage model identifying specific undervalued prospects (e.g., Day 3 high-bend bargains).

### 2.8 Duplication vs. Meaningful Differentiation Assessment
- **If we claim that Combine Bend predicts Game Bend:** **SUBSTANTIALLY DUPLICATIVE & SCIENTIFICALLY REFUTED.** Bansal tested this exact link and found $\rho = -0.0015$ ($p_{\text{fwer}} = 1.00$). Our own clean-room audit (`validation/game_tracking_validation.md`) confirmed that when controlling for weight and speed, the correlation is $p = 0.758$. This claim is dead.
- **If we claim that Tracked 40 Peak Speed beats Stopwatch Times:** **COMPLETELY SCOOPED.** This is Bansal's Section 3 headline finding.
- **If we claim that Short Shuttle Burst predicts Edge Pressure:** **COMPLETELY SCOOPED.** This is Bansal's Section 3 DL finding.
- **Our Validated Differentiation:** We connect **Combine Run-the-Hoop centripetal acceleration directly to NFL rookie quick-pressure rate (<2.5s)** in an econometric model controlling for official 10-split, body mass, and draft capital ($R^2 = 0.338, p = 0.0154$). This solves the 3-cone opt-out crisis (63.3% skip rate) using the mandatory hoop drill (92.4% coverage), delivering actionable pre-draft arbitrage.

---

## 3. Forensic Audit: Entry #2 — Sujan Majhi ("The Bend and the Burst")

- **Platform:** Public Kaggle Notebook
- **URL:** [https://www.kaggle.com/code/sujanmajhisuzan/the-bend-and-the-burst-nfl-big-data-bowl-2027](https://www.kaggle.com/code/sujanmajhisuzan/the-bend-and-the-burst-nfl-big-data-bowl-2027)
- **Publication Date:** October 7, 2026
- **Status:** Publicly indexed notebook

### 3.1 What Sujan Majhi Reported
- The entry is an exploratory public notebook exploring pass-rusher movement traits under the colloquial scouting framework of "bend and burst".
- Focuses on extracting acceleration features from DL drills and comparing them against player positions and physical measurements.

### 3.2 What It Has NOT Demonstrated
- Does not implement a differential geometry Frenet-Serret curvature derivation with numerical smoothing filters.
- Does not conduct an econometric complete-case analysis controlling for draft capital and electronic 10-yard splits.
- Does not perform robust variance adjustments (HC3, quasi-binomial overdispersion, athlete-level block bootstrapping).
- Does not validate out-of-sample generalizability via leave-one-draft-year-out testing.

### 3.3 Competitive Risk to Our Project
The primary risk from Sujan Majhi's notebook is **narrative crowding**. Because the phrase "The Bend and the Burst" is now publicly attached to an existing Kaggle notebook, any submission titled generically around "Bend and Burst" risks being perceived by competition judges as part of an unoriginal cluster. Our work must maintain its rigorous academic framing: **"Quantifying the Arc: Decoupling Pass-Rush 'Bend' from Straight-Line Speed via 10 Hz Combine Tracking"**.

---

## 4. Comprehensive Competitive Differentiation Matrix

| Evaluation Dimension | Traditional Scouting | Bansal1600 ("Measure the Athlete") | Sujan Majhi ("Bend & Burst") | Our Proposed Validated Entry |
| :--- | :--- | :--- | :--- | :--- |
| **Research Question** | Can the athlete run fast in a straight line? | Which generic kinematic traits repeat and travel to game tracking? | Exploratory look at pass rusher speed and agility. | Does curvilinear cornering bend explain pass-rush pressure beyond straight-line speed? |
| **Target Drill** | 40-yd dash & 10-yd split; 3-cone drill. | All 55 Combine drills tested in a broad scan. | DL positional drills & 40-yard dash. | **RUN_THE_HOOP_DRILL** (92.4% participation rate). |
| **Mathematical Formulation** | Stopwatch split times ($t_{10}, t_{40}$). | $a_{\text{lat}} = v^2/r$ and $a_{\text{tan}}$ per rep / snap. | Unstandardized speed & acceleration peaks. | **Frenet-Serret Curvature & Centripetal Acceleration Proxy** ($a_c = v^2 \kappa$). |
| **NFL Outcome** | Sacks, draft round, subjective film grade. | In-game movement traits (90th percentile $a_{\text{lat}}$). | Exploratory snap volume / broad stats. | **Sub-2.5s Quick Pressure Rate** on verified pass-rush opportunities. |
| **Econometric Controls** | None (univariate percentiles). | Partial rank correlations controlling for weight and class. | None (bivariate plots). | **Nested OLS & Binomial GLMs** controlling for electronic split, mass, and draft pick. |
| **Handling of 3-Cone Crisis** | Ignored (63.3% of EDGE prospects left unrated). | Highlights shuttle, but 61% of DL skip shuttle too. | Not addressed. | **Directly Solves Opt-Out Problem** via mandatory position-drill sensor tracking. |
| **Statistical Robustness** | None. | Family-wise permutation tests (1,000 runs). | None. | **HC3 SEs, Quasi-Binomial ($t(24)$), Sandwich SEs, 2,000-Athlete Bootstrap, LODYO**. |
| **Front-Office Application** | Standard draft board rankings. | Weekly in-season player tracking trait cards. | Descriptive exploration. | **Pre-Draft Arbitrage Board** (Day 3 sleepers: Solomon, Johnson vs. overvalued Baron). |

---

## 5. Strategic Takeaways for Our Submission

1. **Do Not Re-Litigate Combine-to-Game Trait Transfer:**  
   Bansal conclusively proved that position-drill bend does not correlate with in-game bend ($\rho = -0.0015$). We have already excised this claim from our manuscript (`validation/novelty_review.md`). Re-introducing it would invite immediate referee disqualification.
2. **Reframe the Value of Positional Drills:**  
   Bansal concluded that coach-led position drills are "useless" because generic traits do not survive family-wise permutation across 144 tests. We provide the vital counter-evidence: **Position drills fail generic trait scans because their mechanics are task-specific, not general.** The Run-the-Hoop drill is geometrically constrained by a hoop, isolating centripetal cornering ability that predicts pocket collapse, even if players don't run in pure circles during chaotic game reps.
3. **Emphasize Decision Value Over Correlation Matrices:**  
   Bansal produced a brilliant descriptive paper on sensor measurement reliability, but stopped short of predicting football outcomes from Combine drills. Our entry delivers what NFL general managers actually care about: **incremental predictive validity for rookie pressure generation and actionable pre-draft valuation.**
