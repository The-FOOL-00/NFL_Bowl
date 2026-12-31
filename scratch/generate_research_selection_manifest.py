import json
import time

manifest = {
    "manifest_version": "1.0.0",
    "generated_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "competition": {
        "name": "NFL Big Data Bowl 2027: Combine-to-NFL Performance",
        "platform": "Kaggle",
        "url": "https://www.kaggle.com/competitions/nfl-big-data-bowl-2027",
        "prize_pool_usd": 100000,
        "submission_deadline": "2027-01-06T23:59:59Z",
        "rubric_weights": {
            "football_usefulness_relevance": 0.30,
            "data_science_correctness_innovation": 0.30,
            "writeup_clarity_completeness": 0.20,
            "visualization_accuracy_accessibility": 0.20
        },
        "format_constraints": {
            "max_words": 2000,
            "max_figures_and_tables": 9,
            "standalone_kaggle_notebook": True,
            "prohibited_private_data": True
        }
    },
    "decision_summary": {
        "final_decision": "SUBSTANTIALLY REVISE AND FORTIFY QUANTIFYING THE ARC",
        "decision_code": "OPTION_B_SUBSTANTIALLY_REVISE",
        "lead_candidate_id": "Cand_1_EDGE_Bend",
        "runner_up_candidate_id": "Cand_6_OL_Pass_Set",
        "rationale": "Cand 1 is the sole candidate across the portfolio that passes all binding hard gates on valid linkage, measurement reliability, and incremental predictive signal beyond the 10-split. All alternative position groups fail hard gates due to data nulls (DBs have 0 target/separation records), unrepeatable noise (OL kick-slide r=-0.057), empirical inversion (WR burst has negative correlation with separation), or fatal scooping by Bansal1600 (DL shuttle burst). Retaining Cand 1 requires substantial revisions: replacing the flawed blitzing filter with Candidate 2A, addressing the Bansal critique, and disclosing mixed holdout results (2023 degrades by -9.69%)."
    },
    "candidates": [
        {
            "rank": 1,
            "candidate_id": "Cand_1_EDGE_Bend",
            "name": "EDGE Pass-Rush Curvilinear Bend in Run-the-Hoop",
            "position_group": "EDGE (DE/OLB)",
            "combine_drill": "RUN_THE_HOOP_DRILL",
            "target_outcome": "Rookie Quick Pressure Rate (<2.5s) on confirmed pass rushes",
            "sample_size_n": 29,
            "total_qualified_prospects": 40,
            "drill_participation_pct": 93.94,
            "test_retest_r": 0.4882,
            "weighted_score": 85.5,
            "gate_status": "PASS (WITH STRICT QUALIFICATIONS)",
            "key_risks": [
                "Small estimation sample (N=29)",
                "Quasi-binomial overdispersion p=0.0540 crosses nominal 0.05 threshold",
                "Significance sensitive to Day 3 standout Javon Solomon (p=0.1048 without him)",
                "Leave-one-draft-year-out testing degrades by -9.69% on the 2023 holdout cohort"
            ],
            "key_evidence": [
                "Baseline R^2 = 0.1498 -> Augmented R^2 = 0.3380 (Delta R^2 = +0.1882, F=6.82, p=0.0153)",
                "Binomial GLM Odds Ratio = 1.268 (p=0.0106)",
                "MacKinnon-White HC3 robust p=0.0464",
                "2,000-athlete block bootstrap 95% CI: [0.0006, 0.0207] (p=0.0400)",
                "Solves the 63.6% 3-cone opt-out crisis via 93.9% hoop participation rate",
                "Identifies actionable Day 3 pre-draft arbitrage (Solomon, Johnson vs. Tyler Baron)"
            ]
        },
        {
            "rank": 2,
            "candidate_id": "Cand_6_OL_Pass_Set",
            "name": "Offensive Line Pass-Set Kick-Slide Depth & Pressure Allowed",
            "position_group": "OL (Tackles/Guards)",
            "combine_drill": "PASS_RUSH_DROP / PASS_PRO-MIRROR",
            "target_outcome": "Rookie regular-season pressure allowed rate (<2.5s) on pass protection",
            "sample_size_n": 20,
            "total_qualified_prospects": 57,
            "drill_participation_pct": 98.3,
            "test_retest_r": -0.057,
            "weighted_score": 64.0,
            "gate_status": "FAIL (MEASUREMENT UNRELIABILITY)",
            "key_risks": [
                "Negative test-retest reliability r=-0.057 across N=118 repeat trials (unstandardized coach whistle)",
                "Kick-slide speed has p=0.227 in Tackles regression, dominated by draft pick (p=0.029)"
            ],
            "key_evidence": [
                "Preserved as secondary backup: 25,017 regular-season pass snaps across 84 rookie OL"
            ]
        },
        {
            "rank": 3,
            "candidate_id": "Cand_2_Shuttle_Xfer",
            "name": "Short Shuttle & 40 Burst/Braking Movement Transfer",
            "position_group": "All (WR, DB, DL, OL, TE)",
            "combine_drill": "SHORT_SHUTTLE / FORTY_YARD_DASH",
            "target_outcome": "In-game 90th percentile peak acceleration and deceleration",
            "sample_size_n": 104,
            "total_qualified_prospects": 104,
            "drill_participation_pct": 33.3,
            "test_retest_r": 0.610,
            "weighted_score": 63.5,
            "gate_status": "FAIL (FATAL NOVELTY HARD GATE)",
            "key_risks": [
                "Completely scooped by Guarav Bansal (2026), Section 3 (rho=0.58 and 0.64 already published)",
                "Low front-office decision utility beyond existing stopwatch numbers"
            ],
            "key_evidence": [
                "High statistical power (N=104) and split-half reliability in games"
            ]
        },
        {
            "rank": 4,
            "candidate_id": "Cand_4_WR_Route_Break",
            "name": "Wide Receiver Route Break Deceleration & Separation",
            "position_group": "WR",
            "combine_drill": "DAGGER / CURL / SLANT ROUTES",
            "target_outcome": "Mean separation at pass forward on cutting routes vs man coverage",
            "sample_size_n": 57,
            "total_qualified_prospects": 70,
            "drill_participation_pct": 100.0,
            "test_retest_r": 0.080,
            "weighted_score": 61.0,
            "gate_status": "FAIL (UNRELIABILITY & DIRECTIONAL INVERSION)",
            "key_risks": [
                "Zero repeat attempts (<8% repeat rate) in route drills",
                "Empirical drill burst correlates NEGATIVELY with game separation (beta=-0.0587, p=0.010)"
            ],
            "key_evidence": [
                "Large sample of qualified routes (14,733 records with separation)"
            ]
        },
        {
            "rank": 5,
            "candidate_id": "Cand_3_DL_First_Step",
            "name": "DL First-Step Launch Mechanics & Pass-Rush Production",
            "position_group": "DL / EDGE",
            "combine_drill": "PASS_RUSH_DRILL / FORTY_YARD_DASH",
            "target_outcome": "Mean in-game player_get_off time & rookie pressure rate",
            "sample_size_n": 42,
            "total_qualified_prospects": 81,
            "drill_participation_pct": 100.0,
            "test_retest_r": 0.685,
            "weighted_score": 57.0,
            "gate_status": "FAIL (NOVELTY & STATISTICAL REDUNDANCY)",
            "key_risks": [
                "Sensor launch speed adds zero incremental value over body weight and 10-split (p=0.698)",
                "Scooped by Bansal DL burst analysis"
            ],
            "key_evidence": [
                "14,990 player_get_off records in regular-season game data"
            ]
        },
        {
            "rank": 6,
            "candidate_id": "Cand_8_TE_Route_Accel",
            "name": "TE Intermediate Route Acceleration & Contested Target EPA",
            "position_group": "TE",
            "combine_drill": "FLAT_ROUTE / IN_ROUTE / WHEEL_ROUTE",
            "target_outcome": "Contested catch rate & targeted EPA per pass attempt",
            "sample_size_n": 15,
            "total_qualified_prospects": 26,
            "drill_participation_pct": 100.0,
            "test_retest_r": 0.000,
            "weighted_score": 55.5,
            "gate_status": "FAIL (SAMPLE BOTTLENECK & UNRELIABILITY)",
            "key_risks": [
                "Severe sample bottleneck: only 15 TEs have >=15 rookie targets",
                "Zero repeated attempts across all TE route drills"
            ],
            "key_evidence": [
                "Under-analyzed position group"
            ]
        },
        {
            "rank": 7,
            "candidate_id": "Cand_5_DB_Transition",
            "name": "DB Backpedal-to-Break Latency & Coverage Outcomes",
            "position_group": "DB (CB/S)",
            "combine_drill": "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
            "target_outcome": "Coverage EPA allowed, targeted passer rating allowed, cushion",
            "sample_size_n": 0,
            "total_qualified_prospects": 66,
            "drill_participation_pct": 97.5,
            "test_retest_r": 0.090,
            "weighted_score": 52.5,
            "gate_status": "FAIL (FATAL OUTCOME BARRIER)",
            "key_risks": [
                "Fatal data barrier: DB target=True is 0 records; separation is 0 records in player_play.csv",
                "Requires speculative 22M-row game tracking spatial guessing"
            ],
            "key_evidence": [
                "122 DBs in transition drill with 97.5% repeat rate"
            ]
        },
        {
            "rank": 8,
            "candidate_id": "Cand_7_RB_Cuts",
            "name": "RB Braking & Cutback Acceleration vs Rushing Efficiency",
            "position_group": "RB",
            "combine_drill": "WAVE DRILL / 40-YARD DASH",
            "target_outcome": "Yards after contact & rushing EPA per carry",
            "sample_size_n": 0,
            "total_qualified_prospects": 0,
            "drill_participation_pct": 0.0,
            "test_retest_r": 0.0,
            "weighted_score": 0.0,
            "gate_status": "DISQUALIFIED (ZERO COHORT IN DATA)",
            "key_risks": [
                "Running backs are NOT included in the official competition dataset (only 1 player in players.csv)"
            ],
            "key_evidence": [
                "None"
            ]
        }
    ],
    "authoritative_results_summary": {
        "candidate_id": "Cand_1_EDGE_Bend",
        "cohort": "Rookie Regular-Season EDGE Rushers (DE/OLB)",
        "sample_size": 29,
        "pass_rush_opportunities": 4723,
        "quick_pressures": 158,
        "baseline_ols_r2": 0.149794,
        "augmented_ols_r2": 0.338021,
        "delta_r2": 0.188227,
        "f_stat": 6.8241,
        "f_pvalue": 0.01527,
        "hc3_robust_pvalue": 0.046409,
        "quasi_binomial_pvalue": 0.053991,
        "solomon_excluded_pvalue": 0.104845,
        "bootstrap_95_ci": [0.0006, 0.0207],
        "lodyo_aggregate_rmse_lift_pct": 9.77,
        "lodyo_2023_holdout_lift_pct": -9.69,
        "lodyo_2024_holdout_lift_pct": 14.42,
        "lodyo_2025_holdout_lift_pct": 26.65,
        "repeatability_all_dl_n": 10,
        "repeatability_all_dl_r": 0.4882,
        "repeatability_edge_n": 6,
        "repeatability_edge_r": 0.5424
    }
}

with open("validation/research_selection_manifest.json", "w") as f:
    json.dump(manifest, f, indent=2)

print("Saved validation/research_selection_manifest.json successfully!")
