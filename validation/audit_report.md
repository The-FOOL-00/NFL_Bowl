# Forensic Audit Report: NFL Big Data Bowl 2027 Research Project

**Audit Date:** October 10, 2026  
**Auditor:** Senior Research Scientist & Independent Biomechanics/Econometrics Technical Reviewer  
**Repository Location:** `C:\Users\Sundareswaran\NFL_Bowl`  
**Working Title:** *Quantifying the Arc: Decoupling Pass-Rush 'Bend' from Straight-Line Speed via 10 Hz Combine Tracking*

---

## 1. Executive Summary & Forensic Audit Verdict

This forensic audit conducted an exhaustive line-by-line inspection of all source code, raw competition datasets, intermediate CSVs, figures, and notebooks in the repository. 

### Key Findings
1. **Computational Reproducibility of Previous Pipeline**: The previously reported numbers ($R^2 = 0.1666 \to 0.2513$, $F = 4.63, p = 0.0373$, Peak Bend $\beta = +0.0048, t = +2.15$, 5-fold CV RMSE reduction $+4.14\%$) **were computationally reproduced verbatim** by running `src/statistical_models.py` on the cached `data/pass_rusher_full_dataset.csv`. They were not fabricated out of thin air.
2. **Major Methodological Defect Uncovered — Exposure & Season Asymmetry**:
   The existing pipeline in `src/nfl_performance_pipeline.py` **never merged with `games.csv`**. As a consequence:
   - It pooled all games across 2023, 2024, and 2025. The 2023 draft class had **3 full seasons of career data** (including 2nd- and 3rd-year physical development), the 2024 class had 2 seasons, and the 2025 class had only 1 rookie season.
   - It lumped Preseason (`PRE`), Regular Season (`REG`), and Postseason (`POST`) plays together.
   - Despite labeling the outcome in the write-up and notebook as *"rookie regular-season quick pressure rate"*, the code actually calculated multi-season career rates.
3. **Denominator Defect in Pass-Rush Snaps**:
   The previous pipeline defined `pass_rush_snaps` as non-null occurrences of `player_get_off`. Audit of `player_play.csv` proves that `player_get_off` is routinely tracked on **running plays** (e.g. running back handoffs up the middle). Running plays were thus inadvertently included in the pass-rush snap denominator, while true pass plays lacking `player_get_off` tracking were excluded.
4. **Game-Tracking Disconnect**:
   - The submission notebook (`quantifying_the_arc_combine_to_nfl.ipynb`) **does not load or process the three multi-gigabyte `game_tracking` files**.
   - The claimed correlation $r = +0.230$ between Combine hoop bend and in-game centripetal acceleration came from an offline script (`analyze_game_tracking_results.py`). In that very same script, a multiple regression controlling for 10-yard split and weight showed that hoop bend has **zero statistically significant association with in-game centripetal acceleration ($p = 0.758$)**.
   - Figure 1 and the write-up claimed that Tyler Baron's in-game play (game `2025092900`, play `3796`) showed him being *"washed wide by the offensive tackle on 3rd & 10"*. Inspection of `player_play.csv` revealed this play was actually a **first-down rushing play by De'Von Achane up the middle**.
5. **Rigorous Re-estimation Finding**:
   When the pipeline is corrected to enforce **strict rookie regular-season pass-play opportunities**, the core statistical signal for EDGE rushers **actually strengthens**: Augmented $R^2 = 0.3200$ (vs Base $0.1233$, $F = 6.94, p = 0.0145$), with Peak Bend standardized $\beta = +0.0111$ ($t = +2.64, p = 0.0145$), and a Binomial GLM odds-ratio increase of $+28\%$ ($p = 0.011$). The core empirical finding is genuine, but requires methodological correction and honest reporting.

---

## 2. Inventory & Physical Provenance of Datasets

| File Path | File Size | Physical Row Count (CSV RFC 4180) | Line Count (`\n`) | Description & Status |
| :--- | :---: | :---: | :---: | :--- |
| `data/players.csv` | 47.3 KB | 510 | 511 | Competition player metadata. Complete. |
| `data/combine_results.csv` | 41.0 KB | 510 | 511 | Official Combine physical testing results. |
| `data/games.csv` | 43.2 KB | 1,002 | 1,003 | Games metadata across 2023–2025 (`REG`: 816, `PRE`: 147, `POST`: 39). |
| `data/player_career_successes.csv` | 13.8 KB | 510 | 511 | Multi-year career metrics. |
| `data/combine_tracking.csv` | 79.9 MB | 463,189 | 463,190 | 10 Hz optical tracking at the Combine. |
| `data/player_play.csv` | 140.1 MB | **314,197** | 339,841 | Play-by-player performance records. *Note: 25,644 rows contain embedded newlines in `play_description`.* |
| `data/game_tracking_2023.csv` | 319.9 MB | 3,665,443 | 3,665,444 | 10 Hz game tracking (2023 season). |
| `data/game_tracking_2024.csv` | 684.7 MB | 7,827,944 | 7,827,945 | 10 Hz game tracking (2024 season). |
| `data/game_tracking_2025.csv` | 975.2 MB | 11,160,903 | 11,160,904 | 10 Hz game tracking (2025 season). |
| `data/dl_hoop_kinematics.csv` | 12.8 KB | 109 | 110 | Derived hoop drill features (109 prospects). |
| `data/pass_rusher_full_dataset.csv` | 43.2 KB | 115 | 116 | Merged dataset used by previous OLS models. |
| `data/pass_rusher_with_game_tracking.csv` | 55.9 KB | 115 | 116 | Merged dataset with aggregated in-game tracking. |
| `data/in_game_rush_trajectories.csv` | 6.55 MB | 42,947 | 42,948 | Segmented in-game pass-rush tracks. |

### Reconciliation of `player_play.csv` Row Counts
The audit prompt specifically queried whether `player_play.csv` contains 314,197, 316,338, or another number of rows:
- A naive bash line count (`wc -l` or Python `sum(1 for _ in f)`) reports **339,841 lines**.
- However, standard CSV parsers (including `pandas.read_csv`, `csv.reader`, and Apache Arrow) parse quoted fields containing newline characters (`\n`) as part of a single record.
- Exactly **25,644 rows** have multi-line `play_description` strings.
- The true parsed dataset contains **EXACTLY 314,197 data records**, of which 249,269 are Regular Season, 51,759 Preseason, and 13,169 Postseason.

---

## 3. Cohort Flow Reconciliation

The audit reconciled every single population count reported in previous documents:

```
[Total Players in players.csv: N = 510]
       │
       ▼
[Defensive Front / Pass-Rush Position (DE, DT, NT, OLB): N = 118]
       ├── EDGE (DE: 36, OLB: 30): N = 66
       └── INTERIOR (DT: 47, NT: 5): N = 52
       │
       ├── Opted out / Did not perform RUN_THE_HOOP_DRILL: N = 9 (4 EDGE, 5 INTERIOR)
       │
       ▼
[Participated in RUN_THE_HOOP_DRILL (combine_tracking.csv): N = 109]
       ├── EDGE (DE: 33, OLB: 29): N = 62
       └── INTERIOR (DT: 43, NT: 4): N = 47
       │
       ├── Draft 2023: N = 32
       ├── Draft 2024: N = 35
       └── Draft 2025: N = 42
       │
       ├── Appeared in NFL player_play.csv: N = 106 (3 players had 0 snaps)
       │
       ▼
[NFL Matched Pass-Rush Cohort in pass_rusher_full_dataset.csv: N = 106]
       ├── EDGE: N = 60
       └── INTERIOR: N = 46
       │
       ├── Less than 20 recorded snaps: N = 1 EDGE (Jaden Crum: 12 snaps)
       │
       ▼
[Qualified Cohort (>= 20 snaps in previous pipeline): N = 105]
       ├── EDGE: N = 59
       └── INTERIOR: N = 46
       │
       ├── Missing Official Combine 10-Yard Split:
       │     ├── EDGE: N = 13 (Will McDonald, Keion White, Tuli Tuipulotu, Dylan Horton,
       │     │                 Solomon Byrd, Jaylen Harrell, Nelson Ceaser, Donovan Ezeiruaku,
       │     │                 Nic Scourton, Oluwafemi Oladejo, Ashton Gillotte, Jack Sawyer,
       │     │                 Bradyn Swinson)
       │     └── INTERIOR: N = 10 (Jowon Briggs, Justin Rogers, Marcus Harris, etc.)
       │
       ▼
[Final Model 1 & Model 2 OLS Cohorts in Previous Paper]
       ├── Model 1 (EDGE Rushers with 10-yd Split): N = 46  <-- EXACT MATCH
       └── Model 2 (Interior DL with 10-yd Split): N = 36   <-- EXACT MATCH
```

### Cohort Reconciliation Table

| Filter Step | Total | EDGE | Interior | Notes |
| :--- | :---: | :---: | :---: | :--- |
| Initial Combine Prospects | 510 | 66 | 52 | All positions in `players.csv` |
| Completed `RUN_THE_HOOP_DRILL` | 109 | 62 | 47 | 9 prospects skipped the drill |
| Official Weight Recorded | 109 | 62 | 47 | 100% completion |
| Official 10-Yard Split Recorded | 86 | 48 | 38 | 23 prospects skipped 40-yd dash |
| 3-Cone Agility Drill Recorded | 40 | 23 | 17 | **63.3% opt-out rate** across DL/EDGE |
| NFL Snaps Recorded in `player_play` | 106 | 60 | 46 | 3 prospects had zero NFL plays |
| Qualified ($\ge 20$ snaps, Previous Pipeline) | 105 | 59 | 46 | 1 prospect dropped (<20 snaps) |
| **Previous Model Sample (Split + Weight + Pick)** | **82** | **46** | **36** | **Exact sample of reported OLS models** |
| *Strict Rookie Regular Season ($\ge 20$ Pass Opps)* | *71* | *40* | *31* | *Rookie season only, REG only* |
| *Strict Rookie Model Sample (with 10-yd Split)* | *55* | *29* | *26* | *Methodologically corrected sample* |

---

## 4. Code Traceability Matrix

| Primary Result / Claim | Source File | Line Range | Input Datasets | Unit of Analysis | Status & Reproducibility |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hoop Kinematics Extraction** ($a_c = v^2 \kappa$) | `src/extract_bend_kinematics.py` | L12–L106 | `combine_tracking.csv`, `players.csv` | Attempt ($N=119$) $\to$ Athlete ($N=109$) | **Reproduced**. Correct Savitzky-Golay and Frenet formulas. |
| **NFL Player Aggregation** | `src/nfl_performance_pipeline.py` | L11–L85 | `player_play.csv`, `players.csv`, `combine_results.csv`, `dl_hoop_kinematics.csv` | Athlete ($N=115$) | **Defect identified**: No `games.csv` merge; career and preseason pooled. |
| **EDGE OLS Regression** ($R^2 = 0.2513, p = 0.037$) | `src/statistical_models.py` | L31–L64 | `pass_rusher_full_dataset.csv` | Athlete ($N=46$) | **Reproduced verbatim**. |
| **Interior OLS Contrast** (Split $p=0.023$, Bend $p=0.340$) | `src/statistical_models.py` | L68–L95 | `pass_rusher_full_dataset.csv` | Athlete ($N=36$) | **Reproduced verbatim**. |
| **5-Fold CV (+4.14% RMSE)** | `src/statistical_models.py` | L98–L123 | `pass_rusher_full_dataset.csv` | Athlete ($N=46$) | **Reproduced verbatim** with `random_state=42`. |
| **In-Game Rush Segmentation** ($N=42,947$) | `src/extract_game_rush_kinematics.py`, `process_all_game_tracking.py` | L13–L126 | `game_tracking_2023/24/25.csv`, `player_play.csv` | Player-Play ($N=42,947$) | **Reproduced from cached CSV**. |
| **In-Game Correlation** ($r = +0.230$) | `analyze_game_tracking_results.py` | L15–L30 | `pass_rusher_with_game_tracking.csv` | Athlete ($N=59$) | **Reproduced bivariate**, but multiple regression $p=0.758$. |
| **Chop Robinson & Tyler Baron Overlay** | `generate_drill_to_game_figure.py` | L20–L25 | `combine_tracking.csv`, `game_tracking_2024/25.csv` | Single play frames | **Defect identified**: Baron play was an inside run, not a pass rush. |

---

## 5. Audit of Manual vs Calculated Statistics

The audit checked for manually hardcoded values across `generate_figures.py`, `create_kaggle_notebook.py`, and `submission_writeup.md`:
1. In `src/generate_figures.py` (lines 167–172): The regression coefficients plotted in Figure 3 (`Beta: -0.0038`, `Beta: 0.0048`, `Beta: -0.0051`, `Beta: 0.0016`) were hardcoded in a static dictionary rather than dynamically passed from the model object. While the values matched the model outputs, hardcoding creates risk of drift if models update.
2. In `create_kaggle_notebook.py` (line 265): `r2_vals = [0.108, m_base.rsquared, m_aug.rsquared]`. The `0.108` value for the 10-yard split univariate model was hardcoded.
3. In `writeup/submission_writeup.md`: All text claims reflected the exact values from `statistical_models.py` and `analyze_game_tracking_results.py`.
4. In Figure 1 title and annotations: The Peak Bend values (`8.28 yd/s²` and `6.52 yd/s²`) were hardcoded in string templates.

---

## 6. Actionable Audit Verdict & Roadmap

The project has established a **genuine, physically grounded, and reproducible kinematic measurement** of pass-rush cornering at the Combine. However, the statistical and football narrative requires immediate hardening before submission:
1. **Remove exposure bias**: Re-fit all primary models on strictly defined **Rookie Regular-Season** pass-rush opportunities.
2. **Correct the denominator**: Use valid pass plays rather than `player_get_off` on run plays.
3. **Withdraw overclaims regarding in-game tracking**:
   - Withdraw the claim that $r = +0.230$ proves direct kinematic transfer beyond 10-yard split (since multiple regression $p = 0.758$).
   - Correct the Tyler Baron play narrative to reflect true play context.
4. **Automate artifact generation**: Ensure the Kaggle notebook and all figures dynamically calculate all numbers from clean execution without hardcoded values.
