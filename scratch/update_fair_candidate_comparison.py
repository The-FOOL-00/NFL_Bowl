import pandas as pd

comparison_data = [
    {
        "rank": 1,
        "candidate_id": "Cand_1_EDGE_Bend",
        "candidate_name": "EDGE Pass-Rush Curvilinear Bend in Run-the-Hoop",
        "position_group": "EDGE (DE/OLB)",
        "combine_drill": "RUN_THE_HOOP_DRILL",
        "football_usefulness_score_30pct": 25.5,  # 8.5/10 * 30
        "data_science_score_30pct": 21.0,        # 7.0/10 * 30
        "writeup_clarity_score_20pct": 17.0,     # 8.5/10 * 20
        "visualization_score_20pct": 17.0,       # 8.5/10 * 20
        "total_weighted_score": 80.5,
        "hard_gate_reliability": "UNRESOLVED",
        "hard_gate_outcome_validity": "PASS",
        "hard_gate_novelty": "PASS",
        "gate_status": "CONDITIONALLY VIABLE (RELIABILITY UNRESOLVED, OUTCOME PASS)",
        "evidence_supporting_score": "Delta R^2 = +0.188 (F=6.82, p=0.0153); Binomial GLM OR=1.268 (p=0.0106); HC3 p=0.0464; 93.9% drill participation solves the 63.6% 3-cone missingness problem.",
        "evidence_weakening_score": "Small sample size (N=29); quasi-binomial overdispersion p=0.0540 crosses 0.05; Solomon exclusion attenuates p to 0.1048; 2023 holdout degrades by -9.69%.",
        "biggest_uncertainty": "Test-retest reliability across repeated trials: with only 10 repeat-tested DL prospects, Pearson r=0.4882 has 95% CI [-0.20, +0.85] spanning zero; in estimation cohort (N=4), r=0.1637.",
        "skeptical_nfl_analyst_objection": "Is this a real physical trait or an exploratory artifact of 29 prospects heavily influenced by one Day 3 standout (Javon Solomon)? Can we trust single-attempt Combine reps to evaluate players?",
        "sensitivity_under_alternative_weights": "Dominates any weighting regime prioritizing Decision Value (rank 1 at 35% DecVal) or Novelty. Drops to rank 2 only under extreme Sample Size weighting (>40% StatFeas), but competitors fail hard gates.",
        "main_reason_to_retain_or_reject": "RETAIN & FORTIFY AS EXPLORATORY SCREENING TOOL: Sole candidate across portfolio with verified outcome linkage, non-scooped novelty, and incremental explanatory signal beyond the 10-split."
    },
    {
        "rank": 2,
        "candidate_id": "Cand_6_OL_Pass_Set",
        "candidate_name": "OL Pass-Set Kick-Slide Depth & Pressure Allowed",
        "position_group": "OL (Tackles/Guards)",
        "combine_drill": "PASS_RUSH_DROP / PASS_PRO-MIRROR",
        "football_usefulness_score_30pct": 22.5,  # 7.5/10 * 30
        "data_science_score_30pct": 10.5,        # 3.5/10 * 30
        "writeup_clarity_score_20pct": 14.0,     # 7.0/10 * 20
        "visualization_score_20pct": 14.0,       # 7.0/10 * 20
        "total_weighted_score": 61.0,
        "hard_gate_reliability": "FAIL",
        "hard_gate_outcome_validity": "PASS",
        "hard_gate_novelty": "PASS",
        "gate_status": "FAIL (MEASUREMENT UNRELIABILITY & ZERO SIGNAL)",
        "evidence_supporting_score": "High football interest; universal drill participation (120 of 121 OL; 98.3% repeat rate); 25,017 pass snaps in regular season.",
        "evidence_weakening_score": "Kick-slide set depth has negative test-retest reliability (r = -0.057) across 118 athletes; kick-slide speed has p=0.227 on Tackles (N=20), and Delta R^2 is +0.0002.",
        "biggest_uncertainty": "Whether any posture or deceleration metric in pass set can be extracted that is not dictated by arbitrary coach whistles.",
        "skeptical_nfl_analyst_objection": "Coaches blow the whistle to end kick-slide reps at arbitrary depths. You are analyzing coach whistle timing, not offensive tackle pass protection skill.",
        "sensitivity_under_alternative_weights": "Remains rank 2 or 3 across all weighting schemes; cannot advance due to failing the Reliability hard gate.",
        "main_reason_to_retain_or_reject": "REJECT AS PRIMARY: Primary feature has negative test-retest reliability (r=-0.057) and zero incremental statistical signal (p=0.955 in matched regression)."
    },
    {
        "rank": 3,
        "candidate_id": "Cand_2_Shuttle_Xfer",
        "candidate_name": "Short Shuttle & 40 Burst/Braking Movement Transfer",
        "position_group": "All (WR, DB, DL, OL, TE)",
        "combine_drill": "SHORT_SHUTTLE / FORTY_YARD_DASH",
        "football_usefulness_score_30pct": 15.0,  # 5.0/10 * 30
        "data_science_score_30pct": 19.5,        # 6.5/10 * 30
        "writeup_clarity_score_20pct": 13.0,     # 6.5/10 * 20
        "visualization_score_20pct": 12.0,       # 6.0/10 * 20
        "total_weighted_score": 59.5,
        "hard_gate_reliability": "PASS",
        "hard_gate_outcome_validity": "FAIL",
        "hard_gate_novelty": "FAIL",
        "gate_status": "FAIL (FATAL NOVELTY COLLAPSE & ZERO PRODUCTION SIGNAL)",
        "evidence_supporting_score": "High sample size (N=104 qualifiers); moderate test-retest reliability (r ~ 0.60); large multi-season snap pool.",
        "evidence_weakening_score": "FATALLY SCOOPED: Guarav Bansal already published the exact correlations between short shuttle burst/braking and in-game burst/braking; empirical test on EDGE pressure yields p=0.887 (Delta R^2=+0.003).",
        "biggest_uncertainty": "Whether any defensible un-scooped niche exists in short shuttle tracking.",
        "skeptical_nfl_analyst_objection": "This was already published on GitHub by Guarav Bansal. Furthermore, 80%+ of drafted edge rushers skipped the shuttle, so this cannot guide our draft board.",
        "sensitivity_under_alternative_weights": "Scores higher under raw Sample Size weights, but is immediately disqualified by the Novelty and Outcome hard gates.",
        "main_reason_to_retain_or_reject": "REJECT: Completely scooped by public repository; empirical regression confirms zero incremental value for edge pressure (p=0.887)."
    },
    {
        "rank": 4,
        "candidate_id": "Cand_4_WR_Route_Break",
        "candidate_name": "WR Route Break Deceleration & Man Separation",
        "position_group": "WR",
        "combine_drill": "DAGGER / CURL / SLANT ROUTES",
        "football_usefulness_score_30pct": 19.5,  # 6.5/10 * 30
        "data_science_score_30pct": 10.5,        # 3.5/10 * 30
        "writeup_clarity_score_20pct": 13.0,     # 6.5/10 * 20
        "visualization_score_20pct": 13.0,       # 6.5/10 * 20
        "total_weighted_score": 56.0,
        "hard_gate_reliability": "UNRESOLVED",
        "hard_gate_outcome_validity": "FAIL",
        "hard_gate_novelty": "PASS",
        "gate_status": "FAIL (ZERO SIGNAL & SINGLE-REP UNRELIABILITY)",
        "evidence_supporting_score": "Qualified sample of N=55 WR complete cases; extensive separation tracking in player_play.csv (14,733 rows).",
        "evidence_weakening_score": "Single-rep drill format (retest uncomputable); empirical regression reveals route braking adds zero explanatory value for separation (Delta R^2=+0.001, p=0.852).",
        "biggest_uncertainty": "Confounding from quarterback pass placement and coach-directed route stem pacing.",
        "skeptical_nfl_analyst_objection": "In route drills, receivers adjust their tempo to the coach's throw. You cannot measure independent separation ability on air against static cones.",
        "sensitivity_under_alternative_weights": "Remains in bottom tier due to lack of empirical statistical association (p=0.852).",
        "main_reason_to_retain_or_reject": "REJECT: Single-rep drill unreliability combined with empirical failure to predict game separation (p=0.852)."
    },
    {
        "rank": 5,
        "candidate_id": "Cand_3_DL_First_Step",
        "candidate_name": "DL First-Step Launch Mechanics & Pass-Rush Production",
        "position_group": "DL / EDGE",
        "combine_drill": "PASS_RUSH_DRILL / FORTY_YARD_DASH",
        "football_usefulness_score_30pct": 16.5,  # 5.5/10 * 30
        "data_science_score_30pct": 13.5,        # 4.5/10 * 30
        "writeup_clarity_score_20pct": 11.0,     # 5.5/10 * 20
        "visualization_score_20pct": 11.0,       # 5.5/10 * 20
        "total_weighted_score": 52.0,
        "hard_gate_reliability": "PASS",
        "hard_gate_outcome_validity": "FAIL",
        "hard_gate_novelty": "FAIL",
        "gate_status": "FAIL (NOVELTY SCOOP & ZERO INCREMENTAL SIGNAL)",
        "evidence_supporting_score": "High drill participation (118 DL); 14,990 player_get_off records in game data; repeatable launch speed.",
        "evidence_weakening_score": "Empirical regression proves sensor launch speed adds zero incremental value over body weight and 10-split (p=0.698); heavily scooped by Bansal.",
        "biggest_uncertainty": "Whether lateral displacement out of stance contains unmeasured pass-rush information.",
        "skeptical_nfl_analyst_objection": "Get-off time in straight-line drills is heavily dominated by body weight. Once you know a 255-lb edge rusher's 10-split, tracking gives no new information.",
        "sensitivity_under_alternative_weights": "Remains low-ranked due to zero incremental explanatory power.",
        "main_reason_to_retain_or_reject": "REJECT: Redundant with body mass and electronic 10-split; scooped by public repository."
    },
    {
        "rank": 6,
        "candidate_id": "Cand_8_TE_Route_Accel",
        "candidate_name": "TE Intermediate Route Acceleration & Contested Target EPA",
        "position_group": "TE",
        "combine_drill": "FLAT_ROUTE / IN_ROUTE / WHEEL_ROUTE",
        "football_usefulness_score_30pct": 18.0,  # 6.0/10 * 30
        "data_science_score_30pct": 10.5,        # 3.5/10 * 30
        "writeup_clarity_score_20pct": 11.0,     # 5.5/10 * 20
        "visualization_score_20pct": 11.0,       # 5.5/10 * 20
        "total_weighted_score": 50.5,
        "hard_gate_reliability": "UNRESOLVED",
        "hard_gate_outcome_validity": "FAIL",
        "hard_gate_novelty": "PASS",
        "gate_status": "FAIL (SAMPLE BOTTLENECK & UNRELIABILITY)",
        "evidence_supporting_score": "Universal participation in TE route drills (42 of 42 TEs); novel focus on under-analyzed position group.",
        "evidence_weakening_score": "Crippling sample bottleneck: only 15 TEs have >=15 rookie targets; zero repeated attempts across all TE route drills.",
        "biggest_uncertainty": "Whether a 15-player sample can support any credible econometric inference.",
        "skeptical_nfl_analyst_objection": "You only have 15 tight ends with meaningful targets. A single broken coverage play could create an entirely spurious statistical correlation.",
        "sensitivity_under_alternative_weights": "Fails across all regimes due to fatal sample-size bottleneck.",
        "main_reason_to_retain_or_reject": "REJECT: Severe sample-size bottleneck (N=15) and zero repeat attempts preclude reliable modeling."
    },
    {
        "rank": 7,
        "candidate_id": "Cand_5_DB_Transition",
        "candidate_name": "DB Backpedal-to-Break Latency & Coverage Outcomes",
        "position_group": "DB (CB/S)",
        "combine_drill": "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
        "football_usefulness_score_30pct": 19.5,  # 6.5/10 * 30
        "data_science_score_30pct": 6.0,         # 2.0/10 * 30
        "writeup_clarity_score_20pct": 11.0,     # 5.5/10 * 20
        "visualization_score_20pct": 11.0,       # 5.5/10 * 20
        "total_weighted_score": 47.5,
        "hard_gate_reliability": "FAIL",
        "hard_gate_outcome_validity": "FAIL",
        "hard_gate_novelty": "PASS",
        "gate_status": "FAIL (FATAL DATA OUTCOME BARRIER)",
        "evidence_supporting_score": "122 DBs in transition drill with 97.5% repeat rate; high domain interest in backpedal transition.",
        "evidence_weakening_score": "FATAL DATA BARRIER: Zero target=True and zero separation records exist for DBs in player_play.csv; Bansal found retest reliability is near-zero (r=0.06).",
        "biggest_uncertainty": "How to attribute coverage responsibility without speculative spatial matching.",
        "skeptical_nfl_analyst_objection": "player_play.csv does not record who was covering the receiver. Any spatial nearest-defender model will misattribute zone coverage hand-offs.",
        "sensitivity_under_alternative_weights": "Disqualified by Outcome Validity hard gate regardless of weights.",
        "main_reason_to_retain_or_reject": "REJECT: Fatal data barrier in competition tables; direct player coverage outcomes do not exist."
    },
    {
        "rank": 8,
        "candidate_id": "Cand_7_RB_Cuts",
        "candidate_name": "RB Braking & Cutback Acceleration vs Rushing Efficiency",
        "position_group": "RB",
        "combine_drill": "WAVE DRILL / 40-YARD DASH",
        "football_usefulness_score_30pct": 0.0,
        "data_science_score_30pct": 0.0,
        "writeup_clarity_score_20pct": 0.0,
        "visualization_score_20pct": 0.0,
        "total_weighted_score": 0.0,
        "hard_gate_reliability": "FAIL",
        "hard_gate_outcome_validity": "FAIL",
        "hard_gate_novelty": "FAIL",
        "gate_status": "DISQUALIFIED (ZERO COHORT IN DATA)",
        "evidence_supporting_score": "None. Running backs are not included in the official BDB 2027 dataset.",
        "evidence_weakening_score": "Exactly 1 player with position RB in players.csv; zero RB drills in combine_tracking.csv.",
        "biggest_uncertainty": "None.",
        "skeptical_nfl_analyst_objection": "Running backs are not in the competition dataset.",
        "sensitivity_under_alternative_weights": "Disqualified under all conditions.",
        "main_reason_to_retain_or_reject": "DISQUALIFY: Infeasible under official competition dataset constraints."
    }
]

df = pd.DataFrame(comparison_data)
df.to_csv("validation/fair_candidate_comparison.csv", index=False)
print("Saved updated validation/fair_candidate_comparison.csv successfully!")
