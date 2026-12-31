import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
hoop = pd.read_csv("data/dl_hoop_kinematics.csv")

pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "display_name", "draft_year", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="left")

# Filter DL/EDGE
dl_positions = ["DE", "DT", "NT", "OLB"]
dl_pp = pp_games[pp_games["nfl_position"].isin(dl_positions)].copy()
dl_pp["position_group"] = dl_pp["nfl_position"].map({"DE": "EDGE", "OLB": "EDGE", "DT": "INTERIOR", "NT": "INTERIOR"})

# Strict Rookie Regular Season
rookie_reg = dl_pp[(dl_pp["season"] == dl_pp["draft_year"]) & (dl_pp["season_type"] == "REG")].copy()

# Base pass plays (excluding penalty nullifications)
pass_base = rookie_reg[rookie_reg["pass_result"].notna() & (rookie_reg["play_nullified_by_penalty"] != "Y")].copy()

print(f"Total Rookie Regular Season DL pass plays: {len(pass_base)}")
print(f"  EDGE: {(pass_base['position_group'] == 'EDGE').sum()}")
print(f"  INTERIOR: {(pass_base['position_group'] == 'INTERIOR').sum()}")

# Candidate 1: All pass plays (Denominator = count of pass_result.notna())
cand1 = pass_base.copy()

# Candidate 2A: Excluding confirmed explicit coverage drops ONLY
cov_drop_mask_2a = (cand1["coverage_assignment"].notna() & (cand1["coverage_assignment"] != "NO_ASSIGNMENT"))
cand2a = cand1[~cov_drop_mask_2a].copy()

# Candidate 2B: Excluding coverage drops OR blitzing == False (logged code)
cov_drop_mask_2b = cov_drop_mask_2a | (cand1["blitzing"] == False)
cand2b = cand1[~cov_drop_mask_2b].copy()

# Candidate 3: blitzing == True strictly
cand3 = cand1[cand1["blitzing"] == True].copy()

# Candidate 4: player_get_off.notna() on pass plays
cand4 = cand1[cand1["player_get_off"].notna()].copy()

candidates = {
    "Cand 1: All Pass Plays (Unfiltered)": cand1,
    "Cand 2A: Pass Plays Excl. Explicit Coverage Drops (Defensible True Rusher)": cand2a,
    "Cand 2B: Logged Denominator (Cov Drops | blitzing == False)": cand2b,
    "Cand 3: Strictly Tagged Rushers (blitzing == True)": cand3,
    "Cand 4: Tracked Get-Off Pass Plays (player_get_off.notna())": cand4
}

def evaluate_denominator(df_plays, name, min_opps=20):
    agg = df_plays.groupby(["nfl_id", "position_group"]).agg(
        opps=("play_id", "count"),
        qp=("quick_pressure", lambda x: (x == 1.0).sum()),
        sacks=("sack", "sum"),
        pressures=("time_to_pressure", lambda x: x.notna().sum())
    ).reset_index()
    agg["qp_rate"] = agg["qp"] / np.maximum(agg["opps"], 1)
    
    # Merge with players, combine, hoop
    m = agg.merge(players[["nfl_id", "draft_year", "draft_overall_pick", "display_name"]], on="nfl_id")
    m = m.merge(combine[["nfl_id", "ten_yd_split", "combine_weight"]], on="nfl_id", how="left")
    m = m.merge(hoop[["nfl_id", "draft_year", "hoop_max_centripetal_accel"]], on=["nfl_id", "draft_year"], how="inner")
    m["draft_overall_pick_imputed"] = m["draft_overall_pick"].fillna(260)
    
    # EDGE model
    edge = m[(m["position_group"] == "EDGE") & (m["opps"] >= min_opps)].copy()
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        edge[f"{col}_z"] = (edge[col] - edge[col].mean()) / edge[col].std()
    clean = edge.dropna(subset=["ten_yd_split_z", "hoop_max_centripetal_accel_z", "qp_rate"]).copy()
    
    m_b = smf.ols("qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=clean).fit()
    m_a = smf.ols("qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=clean).fit()
    f_stat, p_f, _ = m_a.compare_f_test(m_b)
    
    # Binomial GLM
    glm = smf.glm(
        "qp + I(opps - qp) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z",
        data=clean,
        family=sm.families.Binomial()
    ).fit()
    
    return {
        "name": name,
        "n_edge": len(clean),
        "total_opps": clean["opps"].sum(),
        "total_qp": clean["qp"].sum(),
        "mean_qp_rate": clean["qp_rate"].mean(),
        "base_r2": m_b.rsquared,
        "aug_r2": m_a.rsquared,
        "delta_r2": m_a.rsquared - m_b.rsquared,
        "f_stat": f_stat,
        "f_pval": p_f,
        "bend_coef": m_a.params["hoop_max_centripetal_accel_z"],
        "bend_t": m_a.tvalues["hoop_max_centripetal_accel_z"],
        "bend_p": m_a.pvalues["hoop_max_centripetal_accel_z"],
        "glm_bend_coef": glm.params["hoop_max_centripetal_accel_z"],
        "glm_or": np.exp(glm.params["hoop_max_centripetal_accel_z"]),
        "glm_p": glm.pvalues["hoop_max_centripetal_accel_z"]
    }

print("\n" + "="*85)
print("COMPARISON OF CANDIDATE DENOMINATORS FOR ROOKIE EDGE RUSHERS")
print("="*85)

results = []
for name, df_c in candidates.items():
    res = evaluate_denominator(df_c, name)
    results.append(res)
    print(f"\n>>> {name}")
    print(f"    N athletes = {res['n_edge']}, Total Opps = {res['total_opps']:,}, Total Quick Pressures = {res['total_qp']:,}")
    print(f"    Mean Quick Pressure Rate: {res['mean_qp_rate']:.4f}")
    print(f"    Base R2: {res['base_r2']:.4f} | Aug R2: {res['aug_r2']:.4f} (Delta R2: +{res['delta_r2']:.4f})")
    print(f"    Partial F-test: F = {res['f_stat']:.2f}, p-value = {res['f_pval']:.4f}")
    print(f"    Peak Bend Coef: beta = {res['bend_coef']:+.4f} (t = {res['bend_t']:+.2f}, p = {res['bend_p']:.4f})")
    print(f"    Binomial GLM: Odds Ratio = {res['glm_or']:.3f} (p = {res['glm_p']:.4f})")

# Summary Table
df_res = pd.DataFrame(results)
print("\n" + "="*85)
print("SUMMARY TABLE OF CANDIDATE DENOMINATORS")
print("="*85)
print(df_res[["name", "n_edge", "total_opps", "base_r2", "aug_r2", "bend_coef", "bend_p", "glm_or", "glm_p"]].to_string(index=False))
