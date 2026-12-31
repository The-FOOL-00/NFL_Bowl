# Tracking-to-Tracking Translation Chain & Bayesian Posterior — Verified Results

**Date:** 2026-12-31 · **Status:** executed verbatim from notebook cells 6–7, locally and on Kaggle (kernel v4, COMPLETE, zero errors; Kaggle log numbers match local exactly).

## Setup
In-game kinematics extracted from `game_tracking_{2023,2024,2025}.csv` with the **exact primary-spec method** (w = 7 direct Savitzky-Golay derivatives, delta = 0.1, v ≥ 1.5 yd/s mask; frame selection: ball_snap → first terminal event). A w = 9 coordinate-smoothing variant is computed alongside as a sensitivity. Snap keys: the notebook's Candidate 2A `pass_rushes` frame restricted to the 109-player DL cohort (11,306 keys → 11,204 extractable snaps; 277 quick pressures, 2.47%).

## Results (notebook cell 6 output, verified identical locally and on Kaggle)

| Test | Result |
|---|---|
| Chain cohort | N = 71 (Combine bend + ≥ 20 tracked in-game rushes) |
| Test A translation, plain Spearman | ρ = 0.375 (p = 0.0013) |
| Test A translation, partial (weight, draft pick, position group, draft year) | **ρ = 0.269 (p = 0.0289)** |
| Test A, p90 variant partial | ρ = 0.206 (p = 0.0967) |
| w = 9 sensitivity, plain | ρ = 0.310 (p = 0.0084) |
| In-game w7-vs-w9 ranking stability | ρ = 0.977 (p = 8.8e-48) |
| Test B1 player-level: in-game bend → QP rate | β = +0.0037 (p = 0.281, HC3 p = 0.286) — n.s. |
| Test B1 with Combine bend controlled | Combine bend p = 0.0138 (HC3 p = 0.0948) |
| Test B2 snap-level mechanism (11,204 snaps, 87 players, cluster-robust) | **OR = 1.881 per 1 SD (p = 3.5e-44)**; QP rate 0.71% → 5.39% across quartiles |
| Test C mediation (2,000-rep player bootstrap) | indirect = 0.000188, 95% CI [−0.000663, +0.001166] — **not established** |

## Bayesian posterior (notebook cell 7, primary spec N = 29)
Weakly informative priors (coefficient SD 0.05; Inv-Gamma(2, 0.0005) on σ²), 30,000 Gibbs iterations:

- **P(Peak Bend coefficient > 0) = 0.948**; posterior mean +0.0076; 95% credible interval [−0.0017, +0.0167]
- P(> 0) by predictor: intercept 1.000, ten-yard split 0.214, weight 0.333, draft pick 0.312, **peak bend 0.948** (highest of all predictors)
- Cohort reproduction verified before sampling: N = 29, β = +0.0076, p = 0.1146, R² 0.1498 → 0.2352 (exact match to primary spec)

## Interpretation (as written in the writeup)
Supportive tracking-to-tracking translation evidence (significant after controls) plus a strong descriptive snap-level mechanism; the player-level production link and formal mediation are **not** established and are reported as such. All chain analyses are post-hoc exploratory extensions, labeled accordingly in the writeup (Section 7).
