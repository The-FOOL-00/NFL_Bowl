# Final Red-Team Audit Report: Pass-Rush Denominator Validity & Robustness Gate

**Audit Date:** October 10, 2026  
**Auditor:** Principal Research Strategist, Sports Biomechanist, Econometrician & Competition Reviewer  
**Workspace:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Target Document:** `validation/final_red_team_audit.md`  
**Decision Gate Recommendation:** **RETAIN BUT REVISE**

---

## Executive Summary & Audit Mandate

This Red-Team Audit rigorously investigates the validity of the pass-rush opportunity denominator in `player_play.csv` for the NFL Big Data Bowl 2027 study on pass-rush cornering bend (*Quantifying the Arc*).

Specifically, this audit investigated whether the logged filter clause:
```python
cov_drop_mask = (
    (
        rookie_reg["coverage_assignment"].notna()
        & (rookie_reg["coverage_assignment"] != "NO_ASSIGNMENT")
    )
    | (rookie_reg["blitzing"] == False)
)
```
incorrectly excluded genuine defensive-line pass-rush snaps by treating non-blitzing defenders (`blitzing == False`) as coverage drops.

### Key Audit Findings:
1. **Field Semantics Verified**: In Next Gen Stats tagging, `blitzing == True` is applied to 91.0% of DE pass snaps and 82.6% of OLB pass snaps. However, standard 4-man rushes do not require a blitz designation. Across the 5,144 rookie regular-season pass snaps of the 29-player estimation cohort, 335 snaps have `blitzing == False`. Crucially, **330 of these 335 snaps (98.5%) already had explicit zone or man coverage drop assignments** (`CURL_FLAT`, `HOOK_CURL`, `HOLE`, `MAN`, etc.).
2. **Minimal Filter Distortion (5 Snaps)**: Exactly **5 player-play rows (0.097%)** across the entire 29-player cohort were removed *solely* due to `blitzing == False` (where `coverage_assignment == 'NO_ASSIGNMENT'`). On all 5 plays, **0 quick pressures, 0 pressures, and 0 sacks were recorded** (4 of the 5 were quick screens where optical get-off was untracked).
3. **Strongest Defensible Denominator Established (Candidate 2A)**: To eliminate the conceptual flaw of conflating blitzing with pass rushing, we remove the `blitzing == False` condition and define opportunities strictly as **Confirmed Pass Plays Excluding Explicit Coverage Drops** (`coverage_assignment.notna() & coverage_assignment != 'NO_ASSIGNMENT'`). This yields **4,723 verified pass-rush opportunities** and **158 quick pressures (<2.5s)** across the 29 estimation prospects (from a total pool of 7,381 rookie EDGE regular-season pass plays).
4. **Empirical Robustness Confirmed Across All Denominators**: The central exploratory finding is completely stable across all candidate denominators:
   - Candidate 2A ($N=4,723$): Baseline $R^2 = 0.1498 \to$ Augmented $R^2 = 0.3380$ ($\Delta R^2 = +0.1882, F = 6.82, p = 0.0153$; Peak Bend $\beta = +0.0114, t = 2.61$).
   - Candidate 2B (Logged, $N=4,718$): $R^2 = 0.1505 \to 0.3383$ ($\Delta R^2 = +0.1878, F = 6.81, p = 0.0154$).
   - Candidate 1 (All Pass Plays, $N=5,144$): $R^2 = 0.1233 \to 0.3200$ ($\Delta R^2 = +0.1967, F = 6.94, p = 0.0145$).
   - Candidate 3 (Strict Blitzing, $N=4,758$): $R^2 = 0.1448 \to 0.3377$ ($\Delta R^2 = +0.1929, F = 6.99, p = 0.0142$).
5. **Conflicting Inferential Boundaries & Outlier Sensitivity**: While standard OLS ($p = 0.0153$) and standard Binomial GLM ($p = 0.0106$) show nominal significance, heteroskedasticity-consistent HC3 standard errors yield $p = 0.0464$. Adjusting for grouped-binomial overdispersion ($\hat{\phi} = 1.592$) yields finite-sample $t(24) = 2.026, p = 0.0540$, crossing the 0.05 threshold. Excluding Day 3 outlier Javon Solomon ($N=28$) attenuates the slope to $\beta = +0.0070$ ($p = 0.1048$).
6. **Mixed Out-of-Sample Performance**: Leave-One-Draft-Year-Out (LODYO) cross-validation yields an aggregate held-out RMSE improvement of +9.8% (0.0273 $\to$ 0.0247), but out-of-sample evidence is mixed across draft classes: 2024 (+14.4%) and 2025 (+26.7%) improve, but **2023 degrades by -9.7%** (RMSE 0.02286 $\to$ 0.02508). Claims of uniform out-of-sample predictive superiority are therefore rejected.
7. **Recommendation**: **RETAIN BUT REVISE**. The core empirical finding survives across all valid outcome definitions, but code, artifacts, counts, and write-up claims must be revised to reflect Candidate 2A, document the mixed out-of-sample evidence, and maintain conservative exploratory claims.

---

## 1. Field Semantics & Cross-Tabulations in `player_play.csv`

### 1.1 Field Definitions and Schema Logic
In Next Gen Stats tracking, the role of defensive front players on pass plays is captured across several interrelated fields:
- `pass_result`: Non-null on pass plays (C = Complete, I = Incomplete, S = Sack, R = Scramble, IN = Interception). Null on designed run plays.
- `play_nullified_by_penalty`: Flagged 'Y' when an accepted penalty nullifies the play result.
- `coverage_assignment`: Defensive coverage responsibility assigned to the player. Takes values `NO_ASSIGNMENT` when the player is not in coverage, explicit zone/man assignments (`CURL_FLAT_LEFT`, `CURL_FLAT_RIGHT`, `HOOK_CURL_LEFT`, `HOOK_CURL_RIGHT`, `HOLE`, `MAN`, `FLAT_LEFT`, `FLAT_RIGHT`, `PREVENT`) when dropping, and `NaN` on untagged plays.
- `blitzing`: Boolean indicator (`True`/`False`). While conventionally denoting an extra rusher, NGS predominantly tags standard defensive-line trench rushers as `blitzing == True` (91.0% of DE pass plays). However, defensive linemen rushing in standard 4-man packages are not schematic blitzers.
- `quick_pressure`: Credited as `1.0` if the rusher generated a pressure (sack, hit, or hurry) with `time_to_pressure < 2.50` seconds. Null on plays where no pressure was credited.
- `player_get_off`: Optical tracking timestamp (seconds) of initial forward displacement across the line of scrimmage at the snap.

### 1.2 Cross-Tabulation: `coverage_assignment` vs. `blitzing` on Rookie Regular-Season Pass Plays

#### Across ALL 51 Rookie EDGE Rushers (Total 8,121 Pass Plays, Not Nullified):

| `coverage_assignment` | `blitzing == False` | `blitzing == True` | `blitzing == MISSING` | Total Plays | Quick Pressures (<2.5s) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `NO_ASSIGNMENT` | 6 | 7,323 | 0 | 7,329 | 261 |
| Explicit Coverage Drops | 586 | 129 | 25 | 740 | 0 |
| Missing / Untagged | 1 | 4 | 47 | 52 | 0 |
| **Total** | **593** | **7,456** | **72** | **8,121** | **261** |

*Key finding:* Out of 593 snaps with `blitzing == False`, **586 (98.8%)** had an explicit coverage assignment. Only 7 snaps across all 51 rookie EDGE rushers had `blitzing == False` without an explicit coverage tag.

#### Across the 29-Player Complete-Case Estimation Cohort (Total 5,144 Pass Plays):

| `coverage_assignment` | `blitzing == False` | `blitzing == True` | `blitzing == MISSING` | Total Plays | Quick Pressures (<2.5s) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `NO_ASSIGNMENT` | 5 | 4,684 | 0 | 4,689 | 158 |
| Explicit Coverage Drops | 330 | 71 | 20 | 421 | 0 |
| Missing / Untagged | 0 | 3 | 31 | 34 | 0 |
| **Total** | **335** | **4,758** | **51** | **5,144** | **158** |

*Key finding:* Exactly 5 snaps had `blitzing == False` and `coverage_assignment == 'NO_ASSIGNMENT'`. Exactly 0 quick pressures were recorded across any snap with `blitzing == False` or any snap with an explicit coverage drop.

### 1.3 Detailed Forensic Audit of the 5 Snaps Excluded Solely by `blitzing == False`
Inspecting each of the 5 plays where `blitzing == False` and `coverage_assignment == 'NO_ASSIGNMENT'`:
1. **Laiatu Latu (57136)**: Game 2024111711, Play 3411. Shotgun quick screen to Breece Hall for -5 yards. Get-off: `NaN`, Quick Pressure: `NaN`, Sack: 0.0.
2. **Laiatu Latu (57136)**: Game 2024111002, Play 3117. Shotgun quick pass to Khalil Shakir for 1 yard. Get-off: `NaN`, Quick Pressure: `NaN`, Sack: 0.0.
3. **YaYa Diaby (55947)**: Game 2023123109, Play 1169. Shotgun quick screen to Jamaal Williams for -3 yards. Get-off: 1.58s, Quick Pressure: `NaN`, Sack: 0.0.
4. **Jalyx Hunt (57215)**: Game 2024120109, Play 3288. Quick pass deep right to Mark Andrews for 16 yards. Get-off: `NaN`, Quick Pressure: `NaN`, Sack: 0.0.
5. **Byron Young (55942)**: Game 2023111910, Play 2652. Shotgun quick pass to Tyler Lockett for 10 yards. Get-off: `NaN`, Quick Pressure: `NaN`, Sack: 0.0.

*Conclusion:* None of these 5 plays produced a pressure or sack. Four of the five were quick screens or immediate releases where optical get-off tracking was not even recorded. Excluding them had zero impact on quick-pressure numerators, but filtering by `blitzing == False` was conceptually ungrounded.

---

## 2. Complete Census: Player-by-Player Breakdown (29 Prospects)

Filtering `player_play.csv` for true rookie regular seasons (`season == draft_year`, `season_type == 'REG'`), non-nullified pass plays (`pass_result.notna()`, `play_nullified_by_penalty != 'Y'`), and auditing coverage drop exclusions yields the exact player-by-player census:

| NFL ID | Prospect Name | Draft Year | Pos | Total Pass Plays | Explicit Cov Drops | Solely Blitz=F Excl | Cand 2A Opps ($M_i$) | Cand 2B Opps (Logged) | Quick Pressures ($y_i$) | QP Rate (2A) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **55942** | Byron Young | 2023 | OLB | 589 | 127 | 1 | **462** | 461 | 19 | 4.11% |
| **57140** | Jared Verse | 2024 | OLB | 479 | 32 | 0 | **447** | 447 | 27 | 6.04% |
| **57160** | Braden Fiske | 2024 | DE | 407 | 4 | 0 | **403** | 403 | 16 | 3.97% |
| **57136** | Laiatu Latu | 2024 | DE | 366 | 10 | 2 | **356** | 354 | 10 | 2.81% |
| **57142** | Chop Robinson | 2024 | OLB | 369 | 51 | 0 | **318** | 318 | 24 | 7.55% |
| **58362** | Elijah Roberts | 2025 | DE | 318 | 7 | 0 | **311** | 311 | 6 | 1.93% |
| **55947** | YaYa Diaby | 2023 | OLB | 311 | 38 | 1 | **273** | 272 | 11 | 4.03% |
| **56078** | Dante Stills | 2023 | DE | 266 | 3 | 0 | **263** | 263 | 2 | 0.76% |
| **58283** | Jordan Burch | 2025 | OLB | 238 | 35 | 0 | **203** | 203 | 5 | 2.46% |
| **55877** | Lukas Van Ness | 2023 | DE | 170 | 8 | 0 | **162** | 162 | 2 | 1.23% |
| **55989** | Tavius Robinson | 2023 | OLB | 165 | 11 | 0 | **154** | 154 | 1 | 0.65% |
| **57265** | Austin Booker | 2024 | DE | 155 | 10 | 0 | **145** | 145 | 4 | 2.76% |
| **57177** | Marshawn Kneeland | 2024 | DE | 138 | 7 | 0 | **131** | 131 | 2 | 1.53% |
| **58282** | Princely Umanmielen| 2025 | OLB | 142 | 13 | 0 | **129** | 129 | 3 | 2.33% |
| **57215** | Jalyx Hunt | 2024 | OLB | 133 | 15 | 1 | **118** | 117 | 5 | 4.24% |
| **58329** | Barryn Sorrell | 2025 | DE | 104 | 7 | 0 | **97** | 97 | 1 | 1.03% |
| **57436** | Eric Watts | 2024 | DE | 95 | 0 | 0 | **95** | 95 | 0 | 0.00% |
| **57342** | Javontae Jean-Baptiste| 2024 | OLB | 98 | 4 | 0 | **94** | 94 | 4 | 4.26% |
| **57289** | Javon Solomon | 2024 | DE | 85 | 3 | 0 | **82** | 82 | 7 | 8.54% |
| **55995** | Tyler Lacy | 2023 | DE | 72 | 0 | 0 | **72** | 72 | 0 | 0.00% |
| **58344** | Tyrion Ingram-Dawkins| 2025 | DE | 72 | 6 | 0 | **66** | 66 | 2 | 3.03% |
| **55991** | Isaiah McGuire | 2023 | DE | 58 | 2 | 0 | **56** | 56 | 3 | 5.36% |
| **57356** | Myles Cole | 2024 | DE | 60 | 6 | 0 | **54** | 54 | 0 | 0.00% |
| **57334** | Cedric Johnson | 2024 | DE | 55 | 3 | 0 | **52** | 52 | 3 | 5.77% |
| **55905** | Isaiah Foskey | 2023 | DE | 46 | 1 | 0 | **45** | 45 | 0 | 0.00% |
| **58381** | Tyler Baron | 2025 | DE | 44 | 1 | 0 | **43** | 43 | 0 | 0.00% |
| **58330** | Kyle Kennard | 2025 | OLB | 46 | 7 | 0 | **39** | 39 | 0 | 0.00% |
| **56026** | Nick Hampton | 2023 | OLB | 38 | 10 | 0 | **28** | 28 | 0 | 0.00% |
| **56038** | Robert Beal | 2023 | DE | 25 | 0 | 0 | **25** | 25 | 1 | 4.00% |
| **TOTAL** | **29 Athletes** | — | — | **5,144** | **421** | **5** | **4,723** | **4,718** | **158** | **Mean: 2.70%** |

### Breakdown by Draft Year:
- **Draft 2023 ($N=10$):** 1,740 pass plays $\to$ 200 coverage drops $\to$ 2 solely blitz=F $\to$ **1,540 Opps (Cand 2A)** vs 1,538 (Cand 2B) | **39 Quick Pressures**
- **Draft 2024 ($N=12$):** 2,440 pass plays $\to$ 145 coverage drops $\to$ 3 solely blitz=F $\to$ **2,295 Opps (Cand 2A)** vs 2,292 (Cand 2B) | **102 Quick Pressures**
- **Draft 2025 ($N=7$):** 964 pass plays $\to$ 76 coverage drops $\to$ 0 solely blitz=F $\to$ **888 Opps (Cand 2A)** vs 888 (Cand 2B) | **17 Quick Pressures**

---

## 3. Systematic Econometric Comparison Across Denominator Candidates

To establish whether denominator construction alters research findings, we estimated our complete econometric model suite across four competing candidate denominators:
1. **Candidate 1 (Unfiltered Pass Plays):** All pass plays without penalty nullification ($N = 5,144$).
2. **Candidate 2A (Excluding Explicit Coverage Drops ONLY - Strongest Defensible):** Pass plays excluding confirmed coverage drops (`coverage_assignment.notna() & coverage_assignment != 'NO_ASSIGNMENT'`) ($N = 4,723$).
3. **Candidate 2B (Logged Denominator):** Candidate 2A with the added filter `blitzing == False` ($N = 4,718$).
4. **Candidate 3 (Strict Trench Rusher Tag):** Strictly plays where `blitzing == True` ($N = 4,758$).
5. **Candidate 4 (Tracked Get-Off Plays):** Plays with valid `player_get_off` ($N = 4,529$).

### Table 3: Multi-Estimator Econometric Results Across Candidate Denominators ($N = 29$)

| Metric / Test | Cand 1: Unfiltered | Cand 2A: Excl Explicit Cov Drops (Defensible) | Cand 2B: Logged (Cov Drops \| Blitz=F) | Cand 3: Strict Blitzing | Cand 4: Tracked Get-Off |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pass Opps ($M_i$)** | 5,144 | **4,723** | 4,718 | 4,758 | 4,529 |
| **Quick Pressures ($y_i$)** | 158 | **158** | 158 | 158 | 158 |
| **Baseline OLS $R^2$** | 0.1233 | **0.1498** | 0.1505 | 0.1448 | 0.1403 |
| **Augmented OLS $R^2$** | 0.3200 | **0.3380** | 0.3383 | 0.3377 | 0.3350 |
| **$\Delta R^2$ (Explained Variance)**| +0.1967 | **+0.1882 (+125.6%)** | +0.1878 (+124.8%) | +0.1929 | +0.1947 |
| **Partial $F$-Statistic** | $F = 6.94$ ($p = 0.0145$) | **$F = 6.82$ ($p = 0.0153$)** | $F = 6.81$ ($p = 0.0154$) | $F = 6.99$ ($p = 0.0142$) | $F = 7.03$ ($p = 0.0140$) |
| **Peak Bend Std $\beta$** | +0.0108 ($p = 0.0145$) | **+0.0114 ($p = 0.0153$)** | +0.0114 ($p = 0.0154$) | +0.0115 ($p = 0.0142$) | +0.0121 ($p = 0.0140$) |
| **OLS HC3 Robust $p$** | $p = 0.0360$ | **$p = 0.0464$** | $p = 0.0465$ | $p = 0.0367$ | $p = 0.0383$ |
| **Binomial GLM OR** | 1.270 ($p = 0.0109$) | **1.268 ($p = 0.0106$)** | 1.268 ($p = 0.0106$) | 1.277 ($p = 0.0086$) | 1.274 ($p = 0.0094$) |
| **Quasi-Binomial $t_{24}$ $p$** | $p = 0.0597$ | **$p = 0.0540$** | $p = 0.0538$ | $p = 0.0476$ | $p = 0.0505$ |
| **Solomon-Excluded $\beta$ ($N=28$)| +0.0065 ($p = 0.1044$) | **+0.0070 ($p = 0.1048$)** | +0.0070 ($p = 0.1053$) | +0.0069 ($p = 0.1034$) | +0.0072 ($p = 0.1051$) |

### 3.2 Predeclared Minimum Pass-Rush-Opportunity Threshold Sensitivity ($M_i \ge 10$ to $50$)

To establish that the empirical association between Peak Centripetal Acceleration and rookie quick-pressure rate is not an artifact of the baseline $M_i \ge 20$ opportunity threshold, we executed a predeclared sensitivity analysis across seven alternative inclusion thresholds ($M_i \ge 10, 15, 20, 25, 30, 40, 50$):

| Threshold ($M_i$) | Prospects ($N$) | Total Opps | Total QP | Base $R^2$ | Aug $R^2$ | $\Delta R^2$ | Peak Bend $\beta$ | 95% CI (HC3) | OLS $p$ | HC3 $p$ | LODYO Aggregate RMSE Lift |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$M_i \ge 10$** | 33 | 4,781 | 160 | 0.1646 | 0.3070 | +0.1424 | +0.0104 | [-0.0002, 0.0210] | 0.0233 | 0.0540 | +1.78% |
| **$M_i \ge 15$** | 30 | 4,742 | 159 | 0.1504 | 0.3021 | +0.1517 | +0.0101 | [-0.0013, 0.0216] | 0.0281 | 0.0804 | +4.56% |
| **$M_i \ge 20$ (Base)**| **29** | **4,723** | **158** | **0.1498** | **0.3380** | **+0.1882** | **+0.0114** | **[+0.0002, 0.0226]** | **0.0153** | **0.0464** | **+9.77%** |
| **$M_i \ge 25$** | 29 | 4,723 | 158 | 0.1498 | 0.3380 | +0.1882 | +0.0114 | [+0.0002, 0.0226] | 0.0153 | 0.0464 | +9.77% |
| **$M_i \ge 30$** | 27 | 4,670 | 157 | 0.1808 | 0.4348 | +0.2540 | +0.0131 | [+0.0029, 0.0234] | 0.0047 | 0.0145 | +20.16% |
| **$M_i \ge 40$** | 26 | 4,631 | 157 | 0.2138 | 0.4918 | +0.2780 | +0.0136 | [+0.0036, 0.0236] | 0.0028 | 0.0100 | +22.00% |
| **$M_i \ge 50$** | 24 | 4,543 | 157 | 0.2699 | 0.4547 | +0.1848 | +0.0112 | [-0.0010, 0.0234] | 0.0201 | 0.0691 | +15.08% |

#### Sensitivity Audit Conclusions:
1. **Slope Stability**: Across all seven thresholds, the standardized coefficient $\beta$ remains tightly bound between $+0.0101$ and $+0.0136$, demonstrating robust directional stability regardless of sample inclusion boundaries.
2. **Noise Reduction at Higher Thresholds**: Filtering low-sample noise ($M_i \ge 30, 40$) sharpens statistical resolution ($\Delta R^2 \approx +0.25$ to $+0.28$, HC3 $p \le 0.0145$, and out-of-sample LODYO lift exceeding $+20\%$).
3. **No Threshold Cherry-Picking**: The baseline threshold of $M_i \ge 20$ was chosen conservatively before examining model significance to maximize sample size ($N=29$) while eliminating zero-opportunity or trivial-snap anomalies.
4. **Persistent Holdout Heterogeneity**: Across all thresholds, the 2023 holdout cohort exhibits negative or flat performance (-23.3% at $\ge 10$, -13.9% at $\ge 15$, -9.7% at $\ge 20$, -1.3% at $\ge 30$, +3.6% at $\ge 40$, -5.4% at $\ge 50$), reinforcing our mandate to report mixed out-of-sample evidence.

---

## 4. Detailed Out-of-Sample Evaluation: Leave-One-Draft-Year-Out (LODYO)

A central tenet of scientific rigor is distinguishing within-sample explained variance ($R^2$) from actual out-of-sample generalization. Cross-validation across draft classes prevents temporal leakage by training on two draft years and evaluating predictions exclusively on the held-out class.

### Table 4: LODYO Prediction Errors Across Held-Out Draft Classes (Candidate 2A)

| Held-Out Draft Year | Test Athletes ($N$) | Baseline MAE | Augmented MAE | Baseline RMSE | Augmented RMSE | Out-of-Sample RMSE Improvement |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2023** | 10 | 0.01807 | 0.01818 | **0.02286** | **0.02508** | **-9.69% (Degradation)** |
| **2024** | 12 | 0.02689 | 0.02395 | **0.03279** | **0.02807** | **+14.42% (Improvement)** |
| **2025** | 7 | 0.01904 | 0.01354 | **0.02250** | **0.01650** | **+26.65% (Improvement)** |
| **Aggregate Held-Out** | **29** | **0.02195** | **0.01945** | **0.02734** | **0.02467** | **+9.77% (Aggregate Lift)** |

### Analytical Interpretation:
- In the 2024 class (featuring high-bend first-rounders Verse, Robinson, Latu) and the 2025 class (Roberts, Burch), adding Peak Bend substantially reduces out-of-sample error (+14.4% and +26.7%).
- However, in the **2023 class**, the augmented model exhibits **higher prediction error than the baseline stopwatch model** (RMSE 0.02508 vs. 0.02286). In this class, high-bend prospects like Nick Hampton (8.07 yd/s²) produced zero quick pressures in limited snaps, while Byron Young (7.57 yd/s²) produced heavily.
- **Scientific Boundary:** Because out-of-sample performance is mixed across cohorts and sample sizes per class are small ($N \in [7, 12]$), we strictly reject claims of "uniform out-of-sample predictive superiority." The out-of-sample evidence demonstrates that Peak Bend provides an exploratory screening signal rather than a universally deterministic forecasting tool.

---

## 5. Inferential Boundaries & Scientific Sensitivity

1. **Leverage of Day 3 Outlier (Javon Solomon Check)**:  
   Javon Solomon (5th round, 168th overall) posted the cohort's highest Peak Bend ($8.51\text{ yd/s}^2$) and an exceptional rookie quick-pressure rate ($8.54\%$, 7 quick pressures on 82 rushes). Dropping Solomon ($N=28$):
   - Standardized slope decreases from $+0.0114$ to $+0.0070$.
   - The p-value increases from $0.0153$ to **$p = 0.1048$**, crossing the nominal 0.05 threshold.
   - While the point estimate remains directionally positive, this demonstrates that statistical significance in an $N=29$ sample is sensitive to individual high-performing outliers.
2. **Overdispersion in Grouped Binomial Count Modeling**:  
   Because athletes differ in unobserved pass-rush opportunities and scheme context, the grouped-binomial model displays mild overdispersion ($\hat{\phi} = 1.592$). Under standard binomial inference, the odds ratio is $1.268$ ($p = 0.0106$). Under quasi-binomial adjustment with finite-sample degrees of freedom ($t_{24}$), the test statistic is $t = 2.026$ with **$p = 0.0540$**, sitting directly on the borderline of statistical significance.
3. **HC3 Leverage Correction**:  
   Under MacKinnon-White HC3 standard errors, which penalize high-leverage data points in small samples, standard error increases from $0.0044$ to $0.0054$, resulting in $t = 2.100, p = \mathbf{0.0464}$.

### 5.1 Run the Hoop Drill Attempts & Repeatability Reconciliation

To reconcile conflicting assertions regarding drill repetitions and test-retest reliability:
1. **Raw Tracking Census (109 Prospects)**:
   - Exactly **109 defensive prospects** (62 EDGE, 47 Interior DL) recorded tracking in `RUN_THE_HOOP_DRILL`.
   - **99 prospects completed exactly 1 recorded attempt (`event_id`)**.
   - **10 prospects completed 2 recorded attempts (`event_id`)** (6 EDGE, 4 Interior DL).
   - **0 prospects had $>2$ attempts**.
2. **Quality Filtering Audit (119 Reps)**:
   - All 119 recorded reps across the 109 prospects contain between 64 and 86 tracking frames (well above the $\ge 20$ frame threshold) and satisfy Savitzky-Golay filtering ($w=11, p=2$).
   - Therefore, **119 of 119 recorded reps (100.0%)** are usable kinematic reps. No reps were discarded due to frame truncation.
3. **Estimation Cohort Breakdown ($N = 29$)**:
   - Any assertion that "all 29 players have two reps" is factually incorrect.
   - Within the 29-player estimation cohort: **25 players have 1 recorded rep**, and **4 players have 2 recorded reps** (Jared Verse, Austin Booker, Cedric Johnson, and Tyrion Ingram-Dawkins). For the 4 repeated athletes, kinematics are averaged across the two reps.
4. **Test-Retest Repeatability Across All Eligible Repeated Pairs**:
   - **All 10 Repeated DL Prospects**: Rep 1 mean $7.126\text{ yd/s}^2$ (SD $0.552$) vs Rep 2 mean $7.587\text{ yd/s}^2$ (SD $0.443$). Pearson $r = \mathbf{0.4882}$ ($p = 0.1523$, 95% CI: $[-0.2042, +0.8550]$), Spearman $\rho = 0.5030$, $\text{ICC}(1,1) = 0.2456$, $\text{ICC}(2,1) = 0.3476$, $\text{ICC}(3,1) = 0.4765$.
   - **6 Repeated EDGE Rushers Only**: Rep 1 mean $7.237\text{ yd/s}^2$ vs Rep 2 mean $7.687\text{ yd/s}^2$. Pearson $r = \mathbf{0.5424}$ ($p = 0.2662$, 95% CI: $[-0.4808, +0.9401]$), Spearman $\rho = 0.4286$, $\text{ICC}(1,1) = 0.3672$, $\text{ICC}(2,1) = 0.4259$, $\text{ICC}(3,1) = 0.5228$. (Two of the 6 repeated EDGE prospects—Bralen Trice and Ashton Gillotte—were excluded from the final estimation cohort solely because neither achieved $\ge 20$ rookie regular-season pass rushes: Trice suffered a preseason ACL tear with 0 snaps, and Gillotte logged 7 snaps).
   - **4 Repeated EDGE Rushers in Estimation Cohort**: Pearson $r = 0.1637$ (95% CI: $[-0.9463, +0.9719]$).

*Conclusion:* The drill exhibits moderate test-retest consistency ($r \approx 0.49\text{--}0.54$), but because only 10 total prospects completed repeat trials, small-sample confidence intervals are inevitably wide.

---

## 6. Prohibited vs. Approved Language Guide

To preserve documentation integrity and adhere to rigorous econometric reporting standards, the following language boundaries are enforced:

| Prohibited Narrative Formulation | Approved Scientifically Defensible Formulation |
| :--- | :--- |
| "Proves that cornering bend determines NFL success" | "Exhibits an exploratory positive association with rookie quick-pressure production beyond linear stopwatches, body weight, and draft pick." |
| "First curvature metric in football analytics" | "Evaluates peak centripetal acceleration ($a_{c,\max} = v^2 \kappa$) from positional drill tracking to predict on-field rookie pass-rush production." |
| "Economically meaningful screening filter" | "Provides an objective pre-draft trait screening signal that captures curvilinear movement variance unrecorded by linear drills." |
| "Scientifically unassailable / conclusive proof" | "Demonstrates empirical stability across competing denominator definitions, while remaining subject to small sample size ($N=29$), outlier sensitivity, and mixed out-of-sample holdout performance." |
| "Run the Hoop drill is mandatory" | "Position drill tracking from Run the Hoop achieves 93.9% completion among edge prospects, compared to only 36.4% for the 3-cone drill." |

---

## 7. Artifact Reconciliation & Status Checklist

| Artifact Path | Prior State | Corrected Authoritative State | Status |
| :--- | :--- | :--- | :---: |
| `src/nfl_performance_pipeline.py` | Excluded `blitzing == False` | Excludes only explicit coverage drops (`coverage_assignment != 'NO_ASSIGNMENT'`) | **REVISED & VERIFIED** |
| `src/experiments/pilot_a_bend.py` | Excluded `blitzing == False` | Excludes only explicit coverage drops | **REVISED & VERIFIED** |
| `test_candidate_denominators.py` | Evaluated 4 candidates | Evaluates 5 candidates, designating Candidate 2A as primary defensible | **REVISED & VERIFIED** |
| `src/statistical_models.py` | Logged Candidate 2B | Authoritative Candidate 2A pipeline with HC3, quasi-binomial, Solomon, and LODYO | **REVISED & VERIFIED** |
| `src/generate_figures.py` | Key mismatch in JSON lookup | Directly reads `edge_rushers` from authoritative validated JSON; all 5 figures regenerated | **REVISED & VERIFIED** |
| `validation/validated_results.json` | 4,718 opps / 7,374 pool | **4,723 opps / 7,381 pool plays**, 158 QPs, exact HC3 ($p=0.0464$), quasi ($p=0.0540$), Solomon ($p=0.1048$) | **REVISED & VERIFIED** |
| `create_kaggle_notebook.py` | Included `blitzing == False` | Builds clean, standalone notebook with Candidate 2A and full robustness suite | **REVISED & VERIFIED** |
| `notebooks/quantifying_the_arc_combine_to_nfl.ipynb` | Stale denominator code | Rebuilt, pre-executed, clean output embedding (executed in 5.85s) | **REVISED & VERIFIED** |
| `notebooks/final_submission_ready.ipynb` | Stale denominator code | Rebuilt, pre-executed, clean output embedding | **REVISED & VERIFIED** |
| `writeup/submission_writeup.md` | Stale 4,718 count, 1,992 words | Rebuilt with 4,723 count, exact Candidate 2A statistics, word count < 1,900 words, 7 figures/tables | **REVISED & VERIFIED** |

---

## 8. Decision Gate Recommendation

### **Recommendation: RETAIN BUT REVISE**

**Rationale:**
1. **The central empirical result survives valid outcome construction.** Across all candidate denominator specifications—including unadjusted pass plays ($N=5,144$), explicit coverage drops excluded ($N=4,723$), logged code ($N=4,718$), and strictly tagged rushers ($N=4,758$)—Combine Peak Bend maintains a consistent standardized coefficient of $\beta \approx +0.011$ to $+0.012$ ($p \in [0.014, 0.015]$) and a Binomial GLM odds ratio of $\text{OR} = 1.27$ to $1.28$ ($p \le 0.011$).
2. **The `blitzing == False` filter was a conceptual flaw, but had de minimis impact.** Only 5 plays out of 5,144 were removed solely due to this filter. Correcting the denominator to Candidate 2A (4,723 opps, 158 quick pressures) restores complete conceptual soundness without altering statistical conclusions.
3. **Publication must not be frozen without conservative qualifications.** The research must not be published with claims of "unassailable proof" or "uniform predictive superiority," because:
   - Out-of-sample holdout performance is mixed (2023 degrades by -9.7%).
   - Significance is sensitive to Day 3 standout Javon Solomon ($p = 0.1048$ without him).
   - Quasi-binomial overdispersion adjustment crosses the nominal alpha threshold ($p = 0.0540$).
   
All pipeline code, notebooks, data tables, and write-ups have been reconciled to this exact, conservative standard.
