# Quantifying the Arc: Pass-Rush Cornering Bend from 10 Hz Combine Tracking and Rookie NFL Performance

**Competition**: NFL Big Data Bowl 2027 | **Track**: Open Track (University Track eligibility pending)
**Public Kaggle Notebook**: [https://www.kaggle.com/code/thefool00/quantifying-the-arc] | **Code**: https://github.com/The-FOOL-00/NFL_Bowl

---

## 1. Executive Summary

NFL front offices anchor prospect evaluation to linear stopwatches (40-yard dash, 10-yard split), yet edge rushers rarely win linearly: their core demand is turning the perimeter and flattening toward the quarterback — the movement scouts call **"bend."** Traditional 3-cone drills measure stop-and-start reversal, and **63.6% of edge prospects had no recorded 3-cone result**, leaving cornering ability unmeasured for most of the draft class.

We extract **Peak Bend** — peak centripetal acceleration, $a_{c,\max} = \max_t [v(t)^2 \kappa(t)]$ — from 10 Hz optical tracking of the Combine's "Run the Hoop" drill (92.4% drill coverage), and link it to rookie regular-season quick-pressure rate (<2.5 s; 4,723 verified pass-rush opportunities, 158 quick pressures, N=29 complete cases).

**Headline finding.** The Peak Bend coefficient is **positive under every specification tested** ($\beta$ from +0.0069 to +0.0114 across eight pipeline variants), but its magnitude, significance, and out-of-sample value depend strongly on the **smoothing bandwidth** used to differentiate the tracking coordinates. Under the pre-specified primary specification (7-frame Savitzky-Golay window, direct polynomial derivatives), the association is positive but inconclusive ($\Delta R^2$ = +0.085, p = 0.115). Under wider windows — introduced post-hoc and reported strictly as sensitivity analyses — the association strengthens monotonically (11-frame: $\Delta R^2$ = +0.162, p = 0.026, held-out error +5.2% better than baseline). We report the full specification frontier rather than selecting a window after seeing results.

**Secondary checks.** Expanding the cohort to all 40 qualified edge rushers (removing the 10-yard-split requirement) yields a nominally significant association (p = 0.033) that does not survive robust standard errors (HC3 p = 0.128). Opportunity-weighted WLS at the primary specification is null (p = 0.531). The primary association is sensitive to one Day-3 outlier and to overdispersion adjustment. We frame Peak Bend as an **exploratory pre-draft screening diagnostic**, and the bandwidth dependence as a methodological finding about processing 10 Hz tracking data.

---

## 2. Kinematic Framework

Edge rushing follows a curvilinear path around the pocket perimeter. From 10 Hz coordinates we evaluate velocity and acceleration via Savitzky-Golay local quadratic derivatives, then path curvature and centripetal acceleration:

$$\kappa(t) = \frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{(\dot{x}^2 + \dot{y}^2)^{3/2}}, \qquad a_c(t) = v(t)^2\,\kappa(t), \qquad \text{Peak Bend} = \max_{t,\, v \ge 1.5 \text{ yd/s}} a_c(t)$$

with denominator regularization $\max(v^2, 0.25)^{1.5}$ and a low-speed mask. Optical tracking records 2D torso displacement — an acceleration proxy, not ground-reaction forces or joint torques; the geometry is classical, not a novel formula.

> **Figure 1**: *Peak Bend in Run the Hoop: Chop Robinson peaks at 8.41 yd/s² through a tight arc; Tyler Baron reaches only 6.81 yd/s² on a wider path (best recorded rep each; color = frame-level centripetal acceleration).*

## 3. Data and Opportunity Denominator

| Drill battery | EDGE (N=66) | Interior DL (N=52) | Coverage |
| :--- | :---: | :---: | :---: |
| Official weight | 66/66 | 52/52 | 100% |
| Electronic 10-yd split | 48/66 | 38/52 | 72.9% |
| 3-cone drill | 24/66 | 19/52 | **36.4% (63.6% no result)** |
| Run-the-Hoop tracking | 62/66 | 47/52 | **92.4%** |

*Table 1: Combine participation vs. positional-drill tracking coverage.*

Pass-rush opportunities (Candidate 2A denominator) are rookie regular-season confirmed pass plays excluding penalty-nullified snaps and snaps with explicit coverage-drop assignments (we deliberately do not filter on `blitzing == False`, which conflates blitzing with standard 4-man rushes). The quick-pressure numerator is deterministic in `time_to_pressure < 2.5 s`. Results are invariant across four alternative denominator definitions ($p \in [0.014, 0.015]$ under the wider-window sensitivity pipeline).

## 4. Straight-Line Decoupling

Stopwatches and cornering measure different things: 10-yard split correlates with Peak Bend at only $r = -0.30$ (over 90% of cornering variance uncaptured), while Peak Bend correlates with rookie quick-pressure rate at $r = +0.42$ vs. $r = -0.34$ for the split.

> **Figure 2**: *With near-identical splits (Latu 1.62 s, Baron 1.61 s), Latu achieves 8.73 yd/s² Peak Bend vs. Baron's 6.81 yd/s² — and a 2.8% vs. 0.0% rookie quick-pressure rate.*

## 5. Pre-Specified Primary Results (w = 7, N = 29)

| Term | Baseline | Augmented (+ Peak Bend) |
| :--- | :---: | :---: |
| 10-yd split (z) | -0.0050 (p=0.362) | -0.0041 (p=0.445) |
| Weight (z) | -0.0043 (p=0.404) | -0.0021 (p=0.679) |
| Draft pick (z) | -0.0036 (p=0.459) | -0.0022 (p=0.637) |
| **Peak Bend (z)** | — | **+0.0077 (p=0.115)** |
| $R^2$ | 0.1498 | 0.2352 ($\Delta$ = +0.085) |
| Nested F-test | — | F = 2.68, p = 0.115 |

*Table 2: Primary model. Predictors standardized; outcome on the quick-pressure-rate scale (+0.77 percentage points per 1 SD of Peak Bend).*

Robustness at the primary specification: HC3 $t_{24}$ = 1.127, p = 0.271; grouped-binomial OR = 1.061 (p = 0.472), quasi-binomial ($\hat\phi$ = 1.90) p = 0.607; opportunity-weighted WLS $\beta$ = +0.0024 (p = 0.531); excluding Day-3 outlier Javon Solomon attenuates $\beta$ to +0.0033 (p = 0.467); pooled leave-one-draft-year-out (LODYO) error is 5.05% worse than baseline (2023 −3.2%, 2024 −10.2%, 2025 +13.0%). Under weakly informative priors, the posterior probability that the Peak Bend coefficient is positive is **94.8%** (95% credible interval −0.0017 to +0.0167) — the highest of any predictor in the model (10-yard split 21%, weight 33%, draft pick 31%).

> **Figure 3**: *Standardized effects with 95% CIs from the primary model: Peak Bend (orange) against stopwatch speed, weight, and draft pick.*

## 6. Bandwidth Dependence: A Measurement Finding

Because Peak Bend is a second derivative of noisy 10 Hz coordinates, narrow smoothing windows amplify high-frequency sensor jitter (numerical differentiation scales noise by $(\Delta t)^{-2} = 100$), while wide windows smooth toward the macro-scale turn. Every estimator strengthens monotonically as the window widens:

| Window (span) | $\Delta R^2$ | OLS p | HC3 p | WLS p | $\beta$ | LODYO lift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| w=5 (0.40 s) | +0.078 | 0.133 | 0.293 | 0.338 | +0.0074 | −9.2% |
| **w=7 (0.60 s) — pre-specified primary** | **+0.085** | **0.115** | **0.271** | **0.531** | **+0.0077** | **−5.1%** |
| w=9 (0.80 s) | +0.125 | 0.054 | 0.154 | 0.127 | +0.0094 | +0.3% |
| w=11 (1.00 s) | +0.162 | 0.026 | 0.085 | 0.038 | +0.0105 | +5.2% |

*Table 3: Controlled window sensitivity (direct Savitzky-Golay derivatives, identical cohort, mask, and denominator). w ≥ 9 windows were introduced post-hoc and are reported strictly as sensitivity analyses; the pre-specified primary remains w=7.*

A coordinate-smoothing + central-difference variant at w=11 yields $\Delta R^2$ = +0.188, p = 0.015 (HC3 p = 0.046, quasi-binomial p = 0.054, LODYO +9.8%) — also post-hoc. Across all eight variants the coefficient never inverts ($\beta$ ∈ [+0.0069, +0.0114]) and prospect rankings are moderately stable (Spearman $\rho$ = 0.79–0.90).

**Interpretation, stated as hypothesis rather than conclusion:** the monotone pattern is consistent with narrow-window attenuation from sensor noise, but at N=29 we cannot distinguish noise attenuation from wide-window overfitting; the 2023 holdout degrades under every window. We therefore claim directional consistency and bandwidth dependence — not a validated predictive metric — and we do not promote any post-hoc window to primary (which would constitute HARKing).

> **Figure 4**: *Explained-variance gain (left) and held-out error change (right) across smoothing windows; navy = pre-specified primary w=7, gray = post-hoc sensitivity windows.*

## 7. Tracking-to-Tracking Translation (Exploratory)

As a post-hoc extension, we applied the identical primary-spec kinematics to 11,204 rookie regular-season pass-rush snaps from game tracking (Candidate 2A denominator; 277 quick pressures), asking whether Combine bend travels into game movement and produces quick pressure.

**Translation.** Across the N = 71 players with Combine bend and ≥ 20 tracked rushes, Combine Peak Bend correlates with in-game bend (mean per-snap peak centripetal acceleration) at ρ = 0.375 (p = 0.001) unconditionally and **ρ = 0.269 (p = 0.029)** after controlling for weight, draft pick, position group, and draft year — a significant tracking-to-tracking link. A w = 9 variant gives ρ = 0.310 (p = 0.008); in-game rankings are stable across windows (ρ = 0.977).

**Mechanism.** At snap level, sharper cornering is strongly associated with quick pressure: odds ratio 1.88 per 1 SD of snap peak centripetal acceleration (p < 10⁻⁴³, cluster-robust by player; rate rises 0.71% → 5.39% across quartiles). This is descriptive (same-play measurement) but confirms the metric captures the movement that beats blockers quickly.

**What does not hold.** Player-level in-game bend does not significantly predict quick-pressure rate (p = 0.28), and mediation analysis (Combine bend → in-game bend → quick pressure) is not established (indirect-effect 95% CI crosses zero). We report the chain as supportive translation evidence, not a validated pathway.

> **Figure 5**: *Translation chain: Combine vs. in-game bend (left), quick-pressure rate by cornering quartile (center), in-game bend stability across windows (right).*

## 8. Additional Robustness and Limitations

- **Full qualified cohort (N=40, no split control):** $\Delta R^2$ = +0.104, OLS p = 0.033, but HC3 p = 0.128 and WLS p = 0.202 — nominally significant only.
- **Predeclared opportunity-threshold sensitivity (M_i ≥ 10–50):** slopes stay positive and stable ($\beta$ ∈ [+0.005, +0.009]) across all seven thresholds, but no threshold reaches significance under the primary window (p ∈ [0.08, 0.31]) — the association is not an artifact of the M_i ≥ 20 cutoff.
- **Influential outlier:** Solomon (#2 Peak Bend at 8.50 yd/s², 8.5% quick-pressure rate) drives substantial leverage; significance disappears without him under every window.
- **Overdispersion:** quasi-binomial adjustment moves GLM significance across the 0.05 boundary at every window.
- **Out-of-sample heterogeneity:** only post-hoc wider windows beat baseline held-out error; 2023 degrades everywhere.
- **Small sample:** N=29 complete cases (11 qualified prospects lack electronic splits).
- **Repeatability unresolved:** only 10 prospects repeated the drill; test-retest r = 0.49 (95% CI [−0.20, +0.85]).

## 9. Front-Office Applications

1. **Pre-draft trait screening.** With 63.6% of edge prospects lacking 3-cone times, Peak Bend offers objective cornering evaluation for 92.4% of prospects: high-bend Day-3 targets (Cedric Johnson, Rd 6, 8.09 yd/s², 5.8% quick-pressure rate; Javon Solomon, Rd 5, 8.50 yd/s², 8.5%) vs. linear-only prospects (Tyler Baron, 10th-percentile bend at 6.81 yd/s², zero rookie quick pressures). Used as a film-review diagnostic, not a ranking rule.
2. **Scheme profiling.** Wide-9 alignments reward high bend; tight-front interior roles reward linear anchor (interior linemen show no bend association, p = 0.371).
3. **Tracking-data practice.** The bandwidth analysis gives analysts a concrete reason to report derivative-based metrics across smoothing windows rather than at a single arbitrary setting.

> **Figure 6**: *The curvilinear scouting matrix: bend vs. speed quadrant analysis.*

## 10. Conclusion

Peak centripetal acceleration from 10 Hz Combine tracking captures cornering variance that stopwatches miss, and its association with rookie quick-pressure production is directionally consistent across every specification we tested. Its statistical strength is bandwidth-dependent, outlier-sensitive, and not uniformly out-of-sample validated. We present it as an exploratory screening diagnostic and a transparent measurement case study — with the full specification frontier disclosed — rather than a proven scouting metric.

---

*Reproducibility: all models, figures, and checks execute from raw competition data in the attached public notebook ([https://www.kaggle.com/code/thefool00/quantifying-the-arc]); the analysis code is in the linked GitHub repository. Competition data (CC BY-NC 4.0) is not redistributed; it can be downloaded from the Kaggle competition page. AI assistance: code and writeup were developed with AI coding agents; every reported number was verified by independent re-execution of the full pipeline, locally and on Kaggle.*
