# Official Competition Requirements & Evaluation Rubric: NFL Big Data Bowl 2027

**Date Verified:** October 10, 2026  
**Competition Title:** NFL Big Data Bowl 2027: Combine-to-NFL Performance  
**Platform:** Kaggle (in partnership with National Football League & Amazon Web Services)  
**Competition URL:** [https://www.kaggle.com/competitions/nfl-big-data-bowl-2027](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027)  
**Overview URL:** [https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview)  
**Deliverable File:** [`validation/official_competition_requirements.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/official_competition_requirements.md)  
**Auditor:** Coordinated Research Review Team (NFL Football Operations Analyst, Scouting Director, Biomechanist, Senior Statistician, ML Specialist, Strategist, BDB Judge)

---

## 1. Official Competition Mandate & Scope

The **NFL Big Data Bowl 2027** is the ninth annual installment of the NFL's flagship analytics hackathon. For the first time in competition history, participants are provided with **10 Hz optical sensor tracking data from the NFL Scouting Combine** alongside multiple seasons of **Next Gen Stats (NGS) regular-season game tracking and event data**.

### 1.1 Core Competition Objective
Participants are challenged to:
> *"Uncover non-obvious, actionable linkages between Combine sensor tracking data and regular-season NFL game performance."*

The competition explicitly mandates that submissions move beyond traditional stopwatch-based scouting metrics (e.g., 40-yard dash, short shuttle, 3-cone drill, vertical jump) and subjective visual evaluations by identifying novel movement traits captured by wearable/optical sensors that predict on-field professional performance, inform talent acquisition (draft arbitrage / bust avoidance), or guide position-specific player development protocols.

### 1.2 Mandatory Linkage Requirement
- **Substantive Combine-to-NFL Connection:** Submissions must demonstrate a clear, defensible, and substantive connection between Combine sensor tracking and subsequent regular-season NFL performance.
- **Disqualification Criteria:**
  - A project using **only traditional Combine testing numbers** (without sensor tracking) is disqualified.
  - A project analyzing **only in-game NFL tracking** (without Combine sensor data) is disqualified.
  - A project analyzing athletic movement in Combine drills without linking it to measurable NFL game production or performance fails the primary competition objective.

### 1.3 Eligible Position Groups in Official Data
The official 2027 competition dataset covers prospects drafted across the **2023, 2024, and 2025 NFL Draft classes** across five designated position groups:
1. **Defensive Linemen (DL / EDGE):** 118 prospects (DE, DT, OLB).
2. **Offensive Linemen (OL):** 121 prospects (T, G, C).
3. **Defensive Backs (DB):** 122 prospects (CB, FS, SS).
4. **Wide Receivers (WR):** 107 prospects.
5. **Tight Ends (TE):** 42 prospects.
*(Total: 510 drafted prospects in `combine_results.csv` and `players.csv`).*
- **Critical Data Finding:** Running Backs (RB) are **not included** as a cohort in the competition dataset (only 1 player with position RB appears in `players.csv`, with zero RB position drills in `combine_tracking.csv`). Any research hypothesis proposing running-back cut mechanics or rushing EPA is infeasible due to lack of competition data.

---

## 2. Competition Tracks, Deadlines, and Awards

### 2.1 Competition Tracks
1. **Open Track:** Open to all eligible individuals and teams globally (industry professionals, academics, independent analysts).
2. **University Track:** Restricted to currently enrolled college or university students (undergraduate or graduate).

### 2.2 Prize Structure ($100,000 Total Purse)
- **Open Track Prizes ($45,000 total):**
  - Finalists (3 teams): $10,000 each
  - Runners-Up (3 teams): $5,000 each
- **University Track Prizes ($45,000 total):**
  - Finalists (3 teams): $10,000 each
  - Runners-Up (3 teams): $5,000 each
- **Grand Prize Award:**
  - An additional **$10,000 Grand Prize** awarded to the top overall presentation among the six finalists at the 2027 NFL Scouting Combine in Indianapolis.

### 2.3 Official Schedule & Key Dates
- **Competition Launch:** October 6, 2026
- **Team Merger Deadline:** Late December 2026 / Early January 2027
- **Final Submission Deadline:** **January 6, 2027 (11:59 PM UTC)** *(Note: Verified on Kaggle competition overview)*
- **Finalist Notification:** Mid-January 2027
- **Finalist Presentations:** Late February / Early March 2027 at the NFL Scouting Combine (Indianapolis, IN).

---

## 3. Official Judging Rubric & Weights

Submissions are evaluated by a panel of judges comprising NFL club analytics directors, NFL Football Operations executives, AWS data scientists, and former NFL players. Evaluation is governed by a **four-part weighted scoring rubric**:

```
+---------------------------------------------------------------------------------------------------+
| NFL BIG DATA BOWL 2027 OFFICIAL JUDGING RUBRIC                                                    |
+----------------------------------------------------+---------+------------------------------------+
| Dimension                                          | Weight  | Core Evaluation Focus              |
+----------------------------------------------------+---------+------------------------------------+
| 1. Football Usefulness & Relevance                 |   30%   | Tactical validity, actionability,  |
|                                                    |         | scouting decision value, realism   |
+----------------------------------------------------+---------+------------------------------------+
| 2. Data Science Correctness & Innovation           |   30%   | Methodological rigor, validation,  |
|                                                    |         | kinematic derivation, uncertainty  |
+----------------------------------------------------+---------+------------------------------------+
| 3. Write-up Clarity & Completeness                 |   20%   | Narrative logic, structure,        |
|                                                    |         | transparency, stated limitations   |
+----------------------------------------------------+---------+------------------------------------+
| 4. Visualization Accuracy & Accessibility          |   20%   | Visual clarity, honest data plots, |
|                                                    |         | accessible to coaching staff       |
+----------------------------------------------------+---------+------------------------------------+
| TOTAL                                              |  100%   | Comprehensive Finalist Ranking     |
+----------------------------------------------------+---------+------------------------------------+
```

### 3.1 Rubric Dimension Breakdown

#### A. Football Usefulness & Relevance (30%)
- **What important football question does the project answer?** Does it address a genuine operational, tactical, or scouting dilemma faced by NFL teams?
- **What does conventional scouting fail to measure adequately?** Does the project isolate an athletic or biomechanical trait that stopwatches, tape evaluation, or traditional drills miss?
- **How does the movement trait connect to real NFL performance?** Is the mechanism grounded in actual football responsibilities (pass protection, edge rushing, route separation, coverage), or is it an artificial correlation?
- **What could a front office, scout, or coach do differently?** Does the metric provide actionable leverage on draft day (identifying undervalued Day 2/3 prospects, avoiding overdrafted athletic outliers), or guide player development programs?

#### B. Data Science Correctness & Innovation (30%)
- **Methodological Soundness:** Are mathematical derivations (e.g., differential geometry, kinematic filtering, acceleration proxies) formulated correctly and physically meaningful?
- **Outcome Validity:** Is the NFL regular-season outcome defined on verified, player-specific opportunities with a defensible denominator, excluding non-applicable snaps (coverage drops, penalties, screens)?
- **Validation Design:** Does the modeling framework avoid data leakage? Are uncertainty intervals, robust standard errors (HC3, cluster-robust), and out-of-sample holdout evaluations (e.g., leave-one-draft-year-out) reported honestly?
- **Overfitting & Multiplicity:** Are claims disciplined against small-sample noise ($N < 50$), influential outliers, and exploratory multiplicity?

#### C. Write-up Clarity & Completeness (20%)
- **Storytelling Flow:** Does the write-up guide a skeptical practitioner smoothly from football motivation to mathematical derivation, empirical evidence, and operational translation?
- **Technical Precision & Brevity:** Does the paper avoid mathematical padding, generic machine learning buzzwords, and unsubstantiated causal claims?
- **Intellectual Honesty & Limitations:** Are sample size constraints, test-retest repeatability limits, holdout performance variations, and model failure modes disclosed transparently?

#### D. Visualization Accuracy, Accessibility & Innovation (20%)
- **Information Density & Accessibility:** Can a non-technical coach or general manager interpret the core chart in under 15 seconds?
- **Honest Visual Communication:** Do scatter plots show individual athlete points, confidence bands, and influential observations without visual distortion or deceptive truncations?
- **Biomechanical Grounding:** Does trajectory or vector visualization directly illustrate the movement trait being quantified?

---

## 4. Submission Format & Operational Constraints

1. **Platform:** Submissions must be published as a **public Kaggle Notebook**.
2. **Text Word Count Limit:** The written report contained in the notebook markdown cells must be strictly **$\le 2,000$ words**. (Submissions exceeding 2,000 words are subject to immediate point deduction or disqualification).
3. **Figures & Tables Limit:** Submissions must contain strictly **fewer than 10 figures and tables combined** ($< 10$ items).
4. **Data Integrity & External Data Rules:**
   - Submissions must rely exclusively on the provided official competition dataset (`combine_tracking.csv`, `combine_results.csv`, `games.csv`, `players.csv`, `player_play.csv`).
   - If external datasets are used, they must be publicly available, free, and disclosed in the Kaggle forum data-sharing thread prior to the deadline. No private proprietary tracking data or paid grading data (e.g., private PFF APIs) may be used.
5. **Computational Reproducibility:**
   - The Kaggle notebook must execute completely from top to bottom in a clean environment within standard Kaggle runtime limits (CPU $< 9$ hours, GPU $< 9$ hours; recommended $< 10$ minutes for referee review).
   - All code, figures, and metrics must be generated programmatically without hardcoded results or hidden dependencies.
6. **Academic & Competition Honesty:**
   - No fabrication of data, metrics, player names, or citations.
   - Genuine disclosure of prior public work and clear differentiation from existing Kaggle notebooks or open-source repositories.
