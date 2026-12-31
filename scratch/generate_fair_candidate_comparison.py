import pandas as pd

comparison_data = [
    {
        "rank": 1,
        "candidate_id": "Cand_1_EDGE_Bend",
        "candidate_name": "EDGE Pass-Rush Curvilinear Bend in Run-the-Hoop",
        "position_group": "EDGE (DE/OLB)",
        "combine_drill": "RUN_THE_HOOP_DRILL",
        "football_usefulness_score_30pct": 27.0,  # 9.0/10 * 30
        "data_science_score_30pct": 22.5,        # 7.5/10 * 30
        "writeup_clarity_score_20pct": 18.0,     # 9.0/10 * 20
        "visualization_score_20pct": 18.0,       # 9.0/10 * 20
        "total_weighted_score": 85.5,
        "gate_status": "PASS (WITH STRICT QUALIFICATIONS)",
        "strongest_evidence": "Delta R^2 = +0.188 (R^2 0.150 -> 0.338, F=6.82, p=0.0153); Binomial GLM OR=1.268 (p=0.0106); solves 63.6% 3-cone opt-out crisis via 93.9% hoop participation.",
        "largest_risk": "Small sample size (N=29); quasi-binomial overdispersion p=0.0540 crosses 0.05; Solomon exclusion attenuates p to 0.1048; 2023 holdout degrades by -9.7%.",
        "competitive_overlap": "Bansal1600 implemented identical a_lat=v^2/r, but only tested trait transfer to game tracking (failed, rho=-0.0015). Sujan Majhi published exploratory EDA. Zero prior work connects hoop tracking to quick pressure rate in econometric models.",
        "expected_football_value": "Very High: Provides front offices with pre-draft Day 3 arbitrage board (targeting high-bend sleepers Solomon, Johnson; avoiding overvalued Tyler Baron).",
        "validation_quality": "High Rigor: Complete-case econometric specification; HC3 robust SEs; Quasi-binomial; 2,000-athlete bootstrap; 3-fold leave-one-draft-year-out cross-validation.",
        "main_reason_to_retain_or_reject": "RETAIN & FORTIFY: Sole candidate with valid Combine-to-NFL linkage, robust econometric modeling, high scouting decision value, and survival across all competing denominators.",
        "evidence_that_could_reverse_decision": "If 90th percentile bend fails to replicate in 2026 class, or if an alternative position group demonstrates equal decision value on N > 100 with zero opt-out crisis."
    },
    {
        "rank": 2,
        "candidate_id": "Cand_6_OL_Pass_Set",
        "candidate_name": "OL Pass-Set Kick-Slide Depth & Pressure Allowed",
        "position_group": "OL (Tackles/Guards)",
        "combine_drill": "PASS_RUSH_DROP / PASS_PRO-MIRROR",
        "football_usefulness_score_30pct": 24.0,  # 8.0/10 * 30
        "data_science_score_30pct": 12.0,        # 4.0/10 * 30
        "writeup_clarity_score_20pct": 14.0,     # 7.0/10 * 20
        "visualization_score_20pct": 14.0,       # 7.0/10 * 20
        "total_weighted_score": 64.0,
        "gate_status": "FAIL (MEASUREMENT RELIABILITY & STATISTICAL SIGNAL)",
        "strongest_evidence": "Universal drill participation (120 of 121 OL; 98.3% repeat rate) and large regular-season pass snap pool (25,017 snaps).",
        "largest_risk": "Kick-slide set depth has NEGATIVE test-retest reliability (r = -0.057) across 118 athletes because coach whistles dictate rep distance; kick-slide velocity p=0.227 on Tackles (N=24).",
        "competitive_overlap": "Unoccupied niche in BDB 2027; no public GitHub repository has successfully modeled OL pass-set depth.",
        "expected_football_value": "High in theory: Evaluating offensive tackle pass sets is a premier front-office concern.",
        "validation_quality": "Poor: Fails basic measurement reliability; draft pick completely dominates pass protection (p=0.029) while sensor tracking adds zero signal.",
        "main_reason_to_retain_or_reject": "REJECT AS LEAD (PRESERVE AS BACKUP): Cannot anchor a finalist submission on a primary feature that has negative test-retest reliability (r=-0.057).",
        "evidence_that_could_reverse_decision": "If kick-slide posture decay or trunk angle stabilization can be derived with ICC > 0.70 and statistically predicts pressure allowed on Tackles."
    },
    {
        "rank": 3,
        "candidate_id": "Cand_2_Shuttle_Xfer",
        "candidate_name": "Short Shuttle & 40 Burst/Braking Movement Transfer",
        "position_group": "All (WR, DB, DL, OL, TE)",
        "combine_drill": "SHORT_SHUTTLE / FORTY_YARD_DASH",
        "football_usefulness_score_30pct": 16.5,  # 5.5/10 * 30
        "data_science_score_30pct": 21.0,        # 7.0/10 * 30
        "writeup_clarity_score_20pct": 14.0,     # 7.0/10 * 20
        "visualization_score_20pct": 12.0,       # 6.0/10 * 20
        "total_weighted_score": 63.5,
        "gate_status": "FAIL (FATAL NOVELTY HARD GATE)",
        "strongest_evidence": "High sample size (N=104 qualifiers); strong test-retest reliability (r ~ 0.60); large multi-season snap coverage.",
        "largest_risk": "FATAL NOVELTY COLLAPSE: Guarav Bansal already published the exact correlations between short shuttle burst/braking and in-game burst/braking in Section 3 of their public repo.",
        "competitive_overlap": "Complete overlap with Bansal (2026). Submitting this guarantees immediate reviewer dismissal for plagiarism or derivative research.",
        "expected_football_value": "Low-to-Moderate: Demonstrates that athletes who move fast at the Combine also move fast in games, but provides little actionable pre-draft leverage.",
        "validation_quality": "High statistical power, but fundamentally derivative.",
        "main_reason_to_retain_or_reject": "REJECT: Completely scooped by public work. An entry that is not novel cannot win a $10,000 finalist prize.",
        "evidence_that_could_reverse_decision": "None. Prior publication on GitHub cannot be erased."
    },
    {
        "rank": 4,
        "candidate_id": "Cand_4_WR_Route_Break",
        "candidate_name": "WR Route Break Deceleration & Man Separation",
        "position_group": "WR",
        "combine_drill": "DAGGER / CURL / SLANT ROUTES",
        "football_usefulness_score_30pct": 21.0,  # 7.0/10 * 30
        "data_science_score_30pct": 12.0,        # 4.0/10 * 30
        "writeup_clarity_score_20pct": 14.0,     # 7.0/10 * 20
        "visualization_score_20pct": 14.0,       # 7.0/10 * 20
        "total_weighted_score": 61.0,
        "gate_status": "FAIL (UNRELIABILITY & DIRECTIONAL INVERSION)",
        "strongest_evidence": "Large sample of qualified WRs (N=70); extensive separation tracking in player_play.csv (14,733 records).",
        "largest_risk": "Zero repeat attempts in route drills (<8% repeat rate); empirical drill burst correlates NEGATIVELY with in-game separation (beta=-0.0587, p=0.010).",
        "competitive_overlap": "Bansal evaluated route pairs and found 38/43 had |rho| < 0.25 with unstable signs.",
        "expected_football_value": "High theoretical interest, but completely ruined by inverted empirical findings.",
        "validation_quality": "Unreliable single-rep drills confounded by coach passing tempo.",
        "main_reason_to_retain_or_reject": "REJECT: Severe unreliability and inverted empirical relationship (faster drill burst = worse game separation).",
        "evidence_that_could_reverse_decision": "If route stem deceleration can be isolated from coach pacing and positively predicts separation against press coverage."
    },
    {
        "rank": 5,
        "candidate_id": "Cand_3_DL_First_Step",
        "candidate_name": "DL First-Step Launch Mechanics & Pass-Rush Production",
        "position_group": "DL / EDGE",
        "combine_drill": "PASS_RUSH_DRILL / FORTY_YARD_DASH",
        "football_usefulness_score_30pct": 18.0,  # 6.0/10 * 30
        "data_science_score_30pct": 15.0,        # 5.0/10 * 30
        "writeup_clarity_score_20pct": 12.0,     # 6.0/10 * 20
        "visualization_score_20pct": 12.0,       # 6.0/10 * 20
        "total_weighted_score": 57.0,
        "gate_status": "FAIL (NOVELTY & EMPIRICAL REDUNDANCY)",
        "strongest_evidence": "118 DL participants in Pass Rush Drill; 14,990 player_get_off records in game data.",
        "largest_risk": "Empirical regression proves sensor launch speed adds ZERO incremental predictive value over body weight and 10-split (p=0.698); heavily scooped by Bansal.",
        "competitive_overlap": "High overlap with Bansal's DL burst analysis.",
        "expected_football_value": "Low: Does not provide front offices with any information not already captured by body mass.",
        "validation_quality": "Empirically rejected by partial regression diagnostics.",
        "main_reason_to_retain_or_reject": "REJECT: Biomechanically redundant with body mass; scooped by public repository.",
        "evidence_that_could_reverse_decision": "If first-step lateral displacement independently predicts interior run stop rate over body mass."
    },
    {
        "rank": 6,
        "candidate_id": "Cand_8_TE_Route_Accel",
        "candidate_name": "TE Intermediate Route Acceleration & Contested Target EPA",
        "position_group": "TE",
        "combine_drill": "FLAT_ROUTE / IN_ROUTE / WHEEL_ROUTE",
        "football_usefulness_score_30pct": 19.5,  # 6.5/10 * 30
        "data_science_score_30pct": 12.0,        # 4.0/10 * 30
        "writeup_clarity_score_20pct": 12.0,     # 6.0/10 * 20
        "visualization_score_20pct": 12.0,       # 6.0/10 * 20
        "total_weighted_score": 55.5,
        "gate_status": "FAIL (SAMPLE BOTTLENECK & UNRELIABILITY)",
        "strongest_evidence": "Universal participation in TE route drills (42 of 42 TEs); novel focus on under-analyzed position group.",
        "largest_risk": "Severe sample bottleneck: only 15 TEs have >=15 rookie targets; zero repeated attempts in route drills preclude reliability checks.",
        "competitive_overlap": "Low competitive overlap, but crippled by small sample size.",
        "expected_football_value": "Moderate: Modern move tight ends are high-value, but sample size is too fragile to support front-office decision-making.",
        "validation_quality": "Severely underpowered (N=15).",
        "main_reason_to_retain_or_reject": "REJECT: Insufficient sample size (N=15) and zero repeated reps preclude credible econometric modeling.",
        "evidence_that_could_reverse_decision": "If sample size expanded to include veteran seasons, which violates rookie-season Combine translation logic."
    },
    {
        "rank": 7,
        "candidate_id": "Cand_5_DB_Transition",
        "candidate_name": "DB Backpedal-to-Break Latency & Coverage Outcomes",
        "position_group": "DB (CB/S)",
        "combine_drill": "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
        "football_usefulness_score_30pct": 21.0,  # 7.0/10 * 30
        "data_science_score_30pct": 7.5,         # 2.5/10 * 30
        "writeup_clarity_score_20pct": 12.0,     # 6.0/10 * 20
        "visualization_score_20pct": 12.0,       # 6.0/10 * 20
        "total_weighted_score": 52.5,
        "gate_status": "FAIL (FATAL OUTCOME BARRIER)",
        "strongest_evidence": "122 DBs in transition drill with 97.5% repeat rate; high domain interest from defensive backs coaches.",
        "largest_risk": "FATAL OUTCOME BARRIER: Zero target=True and zero separation records exist for DBs in player_play.csv. Requires unvalidated spatial guesswork.",
        "competitive_overlap": "Unoccupied due to data barrier.",
        "expected_football_value": "High in theory, but completely unimplementable without speculative spatial reconstruction.",
        "validation_quality": "Unsound: Any model would be evaluating spatial guessing errors rather than real coverage skills.",
        "main_reason_to_retain_or_reject": "REJECT: Fatal data barrier in competition tables.",
        "evidence_that_could_reverse_decision": "If official competition organizers release assigned DB coverage target tags."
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
        "gate_status": "DISQUALIFIED (ZERO COHORT IN DATA)",
        "strongest_evidence": "None. Running backs are not included in the official BDB 2027 competition dataset.",
        "largest_risk": "Total lack of data: Exactly 1 player with position RB in players.csv; zero RB position drills in combine_tracking.csv.",
        "competitive_overlap": "N/A.",
        "expected_football_value": "Zero under competition rules.",
        "validation_quality": "Infeasible.",
        "main_reason_to_retain_or_reject": "REJECT / DISQUALIFY: Infeasible under official competition dataset constraints.",
        "evidence_that_could_reverse_decision": "None."
    }
]

df = pd.DataFrame(comparison_data)
df.to_csv("validation/fair_candidate_comparison.csv", index=False)
print("Saved validation/fair_candidate_comparison.csv successfully!")
print("\nTop 3 Candidates by Official Weighted Score (30/30/20/20):")
print(df[["rank", "candidate_id", "total_weighted_score", "gate_status"]].head(3))
