import pandas as pd

# Define the criteria and weights
# Football decision value: 25%
# Novelty relative to inspected public entries: 20%
# Valid Combine-to-NFL linkage: 15%
# Statistical feasibility and expected precision: 15%
# Feature reliability and measurement validity: 10%
# Robustness and prospective generalization: 10%
# Storytelling and visualization potential: 5%

weights = {
    "football_decision_value": 0.25,
    "novelty": 0.20,
    "valid_linkage": 0.15,
    "statistical_feasibility": 0.15,
    "feature_reliability": 0.10,
    "robustness": 0.10,
    "storytelling": 0.05
}

candidates = [
    {
        "candidate_id": "Cand_1_EDGE_Bend",
        "title": "EDGE Pass-Rush Bend in Run-the-Hoop Drill",
        "position_group": "EDGE / DL",
        "combine_drill": "RUN_THE_HOOP_DRILL",
        "tracking_feature": "Peak Centripetal Acceleration (a_c = v^2 * kappa)",
        "nfl_outcome": "Rookie Quick Pressure Rate (<2.5s) on confirmed pass rushes",
        "sample_size_n": 29,  # 29 complete case, 40 qualified
        "hard_gate_pass": "PASS (Conditionally)",
        "hard_gate_issues": "Small N=29, boundary p-values (HC3 p=0.0465, quasi-binom p=0.0538, sandwich p=0.0872), retest N=10",
        "football_decision_value": 9.0,
        "novelty": 6.5,
        "valid_linkage": 7.5,
        "statistical_feasibility": 5.5,
        "feature_reliability": 5.0,
        "robustness": 5.5,
        "storytelling": 9.0,
        "justification": "Solves 3-cone opt-out crisis (63% opt-out); provides actionable draft arbitrage; direct production outcome; but constrained by N=29 and moderate retest (r=0.49)."
    },
    {
        "candidate_id": "Cand_2_DL_Burst",
        "title": "DL/EDGE First-Step Burst & Get-Off in Pass-Rush Drill / 40",
        "position_group": "DL / EDGE",
        "combine_drill": "PASS_RUSH_DRILL / FORTY_YARD_DASH",
        "tracking_feature": "Peak tangential acceleration at launch / speed at 1.0s",
        "nfl_outcome": "NFL player_get_off and pressure rate",
        "sample_size_n": 42,
        "hard_gate_pass": "FAIL (Novelty & Baseline Dominance)",
        "hard_gate_issues": "Severely scooped by Bansal1600 (DL shuttle burst -> NFL burst -> pressure); 40 acceleration has p=0.698 over body weight and 10-split",
        "football_decision_value": 7.0,
        "novelty": 2.5,
        "valid_linkage": 6.5,
        "statistical_feasibility": 6.0,
        "feature_reliability": 6.5,
        "robustness": 4.5,
        "storytelling": 5.5,
        "justification": "Directly duplicative of Bansal1600's primary DL finding; empirical test shows sensor acceleration adds zero over body weight (p=0.698)."
    },
    {
        "candidate_id": "Cand_3_OL_Pass_Set",
        "title": "Offensive Line Pass-Set Mechanics & Pressure Allowed",
        "position_group": "OL (Tackles/Guards)",
        "combine_drill": "PASS_RUSH_DROP / PASS_PRO_MIRROR_DRILL",
        "tracking_feature": "Kick-slide set depth, peak backward velocity, lateral stability",
        "nfl_outcome": "Rookie regular-season pressure allowed rate (N=25k pass snaps)",
        "sample_size_n": 24,  # 24 Tackles with >=50 snaps, 46 OL complete case
        "hard_gate_pass": "FAIL (Measurement Reliability & Statistical Signal)",
        "hard_gate_issues": "Set depth test-retest r = -0.057 (unstandardized coach whistle); kick-slide speed p = 0.227 on Tackles; draft pick dominates (p=0.029)",
        "football_decision_value": 8.0,
        "novelty": 7.5,
        "valid_linkage": 6.5,
        "statistical_feasibility": 4.5,
        "feature_reliability": 2.5,
        "robustness": 3.5,
        "storytelling": 6.5,
        "justification": "High theoretical football value, but coach-whistled kick-slide depth has negative retest reliability (r=-0.057) and fails to predict pressure allowed (p=0.23)."
    },
    {
        "candidate_id": "Cand_4_DB_Transition",
        "title": "Defensive Back Backpedal-to-Break Transition Mechanics",
        "position_group": "DB (CB/S)",
        "combine_drill": "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
        "tracking_feature": "Deceleration in backpedal, transition pause latency, break acceleration",
        "nfl_outcome": "NFL coverage efficiency (EPA allowed, cushion)",
        "sample_size_n": 65,  # 65 DBs with >=50 coverage snaps
        "hard_gate_pass": "FAIL (Outcome Definition & Data Nulls)",
        "hard_gate_issues": "Zero player_play records have DB separation or DB target=True; requires noisy 22M-row game tracking spatial reconstruction; Bansal retest r=0.06",
        "football_decision_value": 7.5,
        "novelty": 7.0,
        "valid_linkage": 3.0,
        "statistical_feasibility": 4.0,
        "feature_reliability": 3.0,
        "robustness": 3.0,
        "storytelling": 6.0,
        "justification": "Fatal outcome limitation: player_play.csv has 0 separation and 0 targets for DBs; ad-hoc game tracking matching is fraught with assignment error."
    },
    {
        "candidate_id": "Cand_5_WR_Route_Break",
        "title": "Wide Receiver Route-Drill Deceleration vs Cutting Separation",
        "position_group": "WR",
        "combine_drill": "DAGGER_ROUTE_LEFT / CURL_ROUTE_RIGHT / SLANT_ROUTE_LEFT",
        "tracking_feature": "Entry deceleration, speed retention at apex, COD angle velocity",
        "nfl_outcome": "Separation at pass forward on cutting routes vs man coverage",
        "sample_size_n": 57,  # 57 complete cases with >=50 routes and 10yd split
        "hard_gate_pass": "FAIL (Reliability & Directional Signal)",
        "hard_gate_issues": "Only 1 rep per WR in route drills (retest N=3-8); empirical burst has wrong sign (beta=-0.0587, p=0.010); Bansal found 38/43 route pairs |r|<0.25",
        "football_decision_value": 7.5,
        "novelty": 6.5,
        "valid_linkage": 6.5,
        "statistical_feasibility": 5.5,
        "feature_reliability": 2.5,
        "robustness": 3.5,
        "storytelling": 7.0,
        "justification": "Zero repeat attempts at Combine route drills; in-game route separation negatively correlates with drill burst (p=0.01); coach pacing confounds reps."
    },
    {
        "candidate_id": "Cand_6_Universal_Speed",
        "title": "Universal Acceleration Profiling: Flying 20 vs Drive Phase in the 40",
        "position_group": "All (WR, DB, RB, DL, OL)",
        "combine_drill": "FORTY_YARD_DASH",
        "tracking_feature": "Drive phase vs Flying 20 ratio, peak instantaneous velocity timing",
        "nfl_outcome": "NFL in-game peak speed (90th percentile), rookie snap volume",
        "sample_size_n": 250, # 250 players with 40 tracking and >=50 snaps
        "hard_gate_pass": "FAIL (Novelty & Scouting Actionability)",
        "hard_gate_issues": "Bansal Section 3 already published 40 peak speed vs stopwatch time for WRs; sports science flying split analysis is saturated in public domain",
        "football_decision_value": 5.5,
        "novelty": 3.0,
        "valid_linkage": 8.0,
        "statistical_feasibility": 9.0,
        "feature_reliability": 9.0,
        "robustness": 8.0,
        "storytelling": 5.5,
        "justification": "Excellent sample size (N=250) and reliability (r=0.90), but low novelty (scooped by Bansal and public literature) and weak front-office leverage beyond track speed."
    }
]

df = pd.DataFrame(candidates)

# Compute weighted score
df["weighted_score"] = (
    df["football_decision_value"] * weights["football_decision_value"] +
    df["novelty"] * weights["novelty"] +
    df["valid_linkage"] * weights["valid_linkage"] +
    df["statistical_feasibility"] * weights["statistical_feasibility"] +
    df["feature_reliability"] * weights["feature_reliability"] +
    df["robustness"] * weights["robustness"] +
    df["storytelling"] * weights["storytelling"]
).round(2)

# Rank candidates
df = df.sort_values("weighted_score", ascending=False).reset_index(drop=True)
df["rank"] = df.index + 1

# Select and order columns
cols = [
    "rank", "candidate_id", "title", "position_group", "combine_drill",
    "tracking_feature", "nfl_outcome", "sample_size_n", "hard_gate_pass",
    "hard_gate_issues", "football_decision_value", "novelty", "valid_linkage",
    "statistical_feasibility", "feature_reliability", "robustness",
    "storytelling", "weighted_score", "justification"
]
df = df[cols]

df.to_csv("validation/candidate_scorecard.csv", index=False)
print("Scorecard written successfully to validation/candidate_scorecard.csv")
print("\nRANKINGS:")
for _, r in df.iterrows():
    print(f"Rank {r['rank']}: {r['candidate_id']} | Weighted Score: {r['weighted_score']:.2f} | Gate: {r['hard_gate_pass']}")
