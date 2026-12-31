# Direct Game-Tracking Validation Report: Sensor-to-Sensor Linkage Audit

**Audit Date:** October 10, 2026  
**Auditor:** Senior NFL Player-Tracking Research Scientist & Biomechanics Reviewer  
**Repository Location:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Output Target:** `validation/game_tracking_validation.md`

---

## 1. Executive Summary: What Has and Has Not Been Established

A major claim in earlier drafts was that 10 Hz Combine hoop tracking exhibits direct, independent kinematic transfer to 10 Hz live NFL game tracking, evidenced by:
1. An empirical correlation of $r = +0.230$ between Combine Peak Bend and in-game cornering acceleration across 42,947 segmented pass-rush trajectories.
2. Case-study trajectory overlays comparing Chop Robinson (elite bend sack) against Tyler Baron ("washed wide on 3rd & 10").

This forensic audit inspected the underlying scripts (`process_all_game_tracking.py`, `analyze_game_tracking_results.py`, `generate_drill_to_game_figure.py`) and verified:
- **The bivariate correlation $r = +0.230$ is real but confounded:** When controlling for 10-yard split and body weight in multiple regression, Combine Peak Bend has **no statistically significant relationship with in-game cornering acceleration ($p = 0.758$)**.
- **Case-Study Narrative Defect:** Tyler Baron's featured in-game trajectory (game `2025092900`, play `3796`) was an **inside run play by De'Von Achane**, not a 3rd & 10 pass-rush where he was washed wide by an offensive tackle.
- **Kaggle Notebook Execution Reality:** Processing all three multi-gigabyte game tracking files (22.65 million frames) takes significant time and memory. The public Kaggle notebook does not execute this extraction live, relying instead on player-play outcomes.

---

## 2. In-Game Trajectory Extraction Pipeline Audit

### 2.1 File Inputs and Volume
The in-game extraction pipeline in `src/extract_game_rush_kinematics.py` and `process_all_game_tracking.py` processed:
- `game_tracking_2023.csv`: 3,665,443 frames
- `game_tracking_2024.csv`: 7,827,944 frames
- `game_tracking_2025.csv`: 11,160,903 frames
- **Total Processed Frames:** **22,654,290 frames**

### 2.2 Segmentation & Trajectory Boundaries
- Grouping key: `(game_id, play_id, nfl_id)`
- Start event: `ball_snap`
- Terminal events: `pass_forward`, `sack`, `qb_strip_sack`, `tackle`, `first_contact`, `fumble`, `out_of_bounds`
- Quality filters:
  - Minimum frames $\ge 8$ ($0.8\text{s}$)
  - Linear displacement $\ge 1.0\text{ yard}$
  - Path length $\ge 1.0\text{ yard}$
- **Total Valid Segmented Trajectories:** **42,947 plays** across 115 players, saved in `data/in_game_rush_trajectories.csv`.

**Pipeline Quality Verdict:** The geometrical smoothing (Savitzky-Golay $N=9, p=2$) and trajectory path efficiency calculations ($\text{displacement} / \text{path\_length}$) in `extract_game_rush_kinematics.py` are mathematically sound. However, the play-key filter relied on `player_get_off.notna()`, which included running plays.

---

## 3. Forensic Audit of the Claimed Correlation ($r = +0.230$)

In `analyze_game_tracking_results.py`, player-level mean in-game centripetal acceleration was correlated with Combine hoop bend across $N=59$ EDGE rushers:

### Bivariate Correlation Matrix (Athlete Level, $N=59$):
- Combine Peak Bend vs. In-Game Mean Centripetal Accel: **$r = +0.230$**
- Combine Peak Bend vs. In-Game Mean Curvature: **$r = +0.223$**
- Combine Peak Bend vs. In-Game Mean Speed: **$r = +0.231$**
- Combine 10-Yard Split vs. In-Game Mean Centripetal Accel: **$r = -0.554$**
- Combine Weight vs. In-Game Mean Centripetal Accel: **$r = -0.512$**

### Multiple Regression (Direct Kinematic Transfer):
$$\text{In-Game Mean } a_c = \alpha + \beta_1 (\text{Peak Bend}) + \beta_2 (\text{10-Yd Split}) + \beta_3 (\text{Weight}) + \varepsilon$$

| Variable | Coefficient | Standard Error | $t$-statistic | $p$-value |
| :--- | :---: | :---: | :---: | :---: |
| **Intercept** | 8.9010 | 1.764 | 5.047 | $< 0.001$ |
| **Combine Peak Bend ($a_{c,\max}$)** | **+0.0259** | **0.084** | **+0.310** | **0.7583** |
| **10-Yard Split** | -2.1294 | 1.017 | -2.093 | **0.0421** |
| **Combine Weight** | -0.0090 | 0.003 | -3.089 | **0.0039** |

### Critical Finding:
While lighter, faster edge rushers generally corner with higher acceleration in games, **Combine Peak Bend provides zero incremental predictive power ($p = 0.758$) over the 10-yard split and weight for predicting in-game cornering acceleration**.
The bivariate correlation $r = +0.230$ is entirely collinear with straight-line speed ($r = -0.55$) and body mass ($r = -0.51$).
> [!IMPORTANT]
> **Audit Recommendation:** The claim that Combine Peak Bend directly predicts in-game cornering acceleration ($r = +0.230$) must be **withdrawn from the primary thesis**. The true empirical contribution of Peak Bend is predicting **in-game quick-pressure conversion rate (<2.5s)**, not in-game average running curvature.

---

## 4. Play-Level Forensic Verification: Chop Robinson & Tyler Baron

Figure 1 in `generate_drill_to_game_figure.py` and Section 2 of `submission_writeup.md` featured direct play trajectory comparisons:

### 4.1 Chop Robinson Play Verification
- **Game ID:** `2024121502` (Week 15, 2024: MIA at HOU)
- **Play ID:** `2974`
- **Player:** Chop Robinson (`nfl_id`: 57142, OLB)
- **`player_play.csv` Record:**
  - `play_description`: `(3:03) (Shotgun) C.Stroud sacked at HST 31 for -7 yards (C.Robinson).`
  - `sack`: `1.0`
  - `time_to_pressure`: `4.5` seconds
  - `quick_pressure`: `False`
- **Audit Findings:**
  - Chop Robinson did indeed sack C.J. Stroud on this play.
  - However, the sack took **4.5 seconds**—it was a second-effort or coverage sack, **not a sub-2.5s quick pressure**. Calling this an example of "quick bend into the pocket" misrepresents the play's temporal mechanics.

### 4.2 Tyler Baron Play Verification
- **Game ID:** `2025092900` (Week 4, 2025: NYJ at MIA)
- **Play ID:** `3796`
- **Player:** Tyler Baron (`nfl_id`: 58381, DE)
- **`player_play.csv` Record:**
  - `play_description`: `(3:47) (Shotgun) D.Achane up the middle to NYJ 18 for no gain (Q.Williams; J.Sherwood).`
  - `sack`: `NaN`
  - `time_to_pressure`: `NaN`
  - `quick_pressure`: `NaN`
- **Audit Findings:**
  - This play was an **inside handoff to running back De'Von Achane up the middle**.
  - It was **not a pass-rush play**. Tyler Baron was not rushing the passer, was not facing a 3rd & 10 pass-set, and was not "washed wide by an offensive tackle." His wide track was containment or pursuit on an inside run.

---

## 5. Required Corrections for Submission Hardening

1. **Remove Unverified Direct Kinematic Transfer Claims:**
   - Remove the claim: *"High-bend prospects directly reproduce tighter, higher-force cornering arcs in live NFL games (r = +0.23)"*.
   - Replace with the accurate finding: Combine Peak Bend predicts **sub-2.5s quick pressure rate** in the pocket, while in-game curvilinear tracking averages are dominated by play design, scheme, and rusher weight.
2. **Reframe Figure 1:**
   - Figure 1 should illustrate the **biomechanical geometry of the Combine 'Run the Hoop' drill itself**, showing how differential geometry isolates curvature $\kappa(t)$ and centripetal acceleration $a_c(t)$ from straight-line speed.
   - If in-game trajectory overlays are shown, select a confirmed, certified sub-2.5s quick pressure play where the rusher directly defeats an offensive tackle's pass set on an actual passing down.
3. **Kaggle Notebook Standalone Integrity:**
   - The submission notebook must cleanly link Combine tracking to regular-season performance via `player_play.csv` and `combine_tracking.csv`, running synchronously without requiring external multi-gigabyte pre-calculated CSVs.
