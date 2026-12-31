import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
hoop = pd.read_csv("data/dl_hoop_kinematics.csv")

# Merge pp with games
pp_games = pp.merge(games[["game_id", "season", "season_type", "week"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "display_name", "draft_year", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="left")

dl_positions = ["DE", "DT", "NT", "OLB"]
dl_pp = pp_games[pp_games["nfl_position"].isin(dl_positions)].copy()

print(f"Total DL plays: {len(dl_pp):,}")

# Filter 1: Rookie Regular Season plays only
rookie_reg = dl_pp[(dl_pp["season"] == dl_pp["draft_year"]) & (dl_pp["season_type"] == "REG")].copy()
print(f"Total Rookie Regular Season DL plays: {len(rookie_reg):,}")

# What constitutes pass-rush opportunities in Rookie Regular Season?
# Definition A (Original Pipeline, but restricted to Rookie Regular Season):
# pass_rush_mask = (player_get_off.notna() | time_to_pressure.notna() | time_to_qb_hurry.notna() | sack > 0 | quick_pressure == 1.0)
# pass_rush_snaps = count of player_get_off.notna()
rookie_pr_orig_mask = (
    rookie_reg["player_get_off"].notna() |
    rookie_reg["time_to_pressure"].notna() |
    rookie_reg["time_to_qb_hurry"].notna() |
    (rookie_reg["sack"] > 0) |
    (rookie_reg["quick_pressure"] == 1.0)
)
rookie_reg_a = rookie_reg[rookie_pr_orig_mask].copy()

p_agg_a = rookie_reg_a.groupby("nfl_id").agg(
    total_snaps=("play_id", "count"),
    pass_rush_snaps=("player_get_off", lambda x: x.notna().sum()),
    quick_pressures=("quick_pressure", lambda x: (x == 1.0).sum()),
    sacks=("sack", "sum"),
    pressures=("time_to_pressure", lambda x: x.notna().sum())
).reset_index()

p_agg_a["quick_pressure_rate"] = p_agg_a["quick_pressures"] / np.maximum(p_agg_a["pass_rush_snaps"], 1)

# Definition B (Clean Pass Play Denominator):
# Pass plays where pass_result is notna (excluding nullified by penalty if any)
pass_plays_mask = rookie_reg["pass_result"].notna() & (rookie_reg["play_nullified_by_penalty"] != "Y")
rookie_pass_b = rookie_reg[pass_plays_mask].copy()

p_agg_b = rookie_pass_b.groupby("nfl_id").agg(
    pass_rush_snaps=("play_id", "count"),
    quick_pressures=("quick_pressure", lambda x: (x == 1.0).sum()),
    sacks=("sack", "sum"),
    pressures=("time_to_pressure", lambda x: x.notna().sum())
).reset_index()

p_agg_b["quick_pressure_rate"] = p_agg_b["quick_pressures"] / np.maximum(p_agg_b["pass_rush_snaps"], 1)

def run_regression_on_agg(p_agg, label, min_snaps=20):
    merged = p_agg.merge(players, on="nfl_id", how="inner")
    merged = merged.merge(combine[["nfl_id", "ten_yd_split", "combine_weight", "forty"]], on="nfl_id", how="left")
    merged = merged.merge(hoop, on=["nfl_id", "draft_year"], how="inner")
    
    merged["position_group"] = merged["nfl_position"].map({"DE": "EDGE", "OLB": "EDGE", "DT": "INTERIOR", "NT": "INTERIOR"})
    merged["draft_overall_pick_imputed"] = merged["draft_overall_pick"].fillna(260)
    
    # Filter
    sub = merged[(merged["pass_rush_snaps"] >= min_snaps) & (merged["position_group"] == "EDGE")].copy()
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        sub[f"{col}_z"] = (sub[col] - sub[col].mean()) / sub[col].std()
    clean = sub.dropna(subset=["ten_yd_split_z", "hoop_max_centripetal_accel_z", "quick_pressure_rate"]).copy()
    
    m_base = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=clean).fit()
    m_aug = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=clean).fit()
    f_stat, p_f, _ = m_aug.compare_f_test(m_base)
    
    print(f"\n{'='*60}\n{label} (EDGE Rushers >= {min_snaps} snaps, N = {len(clean)})\n{'='*60}")
    print(f"Base R2: {m_base.rsquared:.4f} (Adj R2: {m_base.rsquared_adj:.4f})")
    print(f"Aug  R2: {m_aug.rsquared:.4f} (Adj R2: {m_aug.rsquared_adj:.4f})")
    print(f"F-test: F = {f_stat:.2f}, p = {p_f:.4f}")
    print(m_aug.summary().tables[1])
    return clean, m_base, m_aug

print("\n--- COMPARING OUTCOME DEFINITIONS ---")
run_regression_on_agg(p_agg_a, "Definition A: Rookie Regular Season with Original Play Mask", min_snaps=20)
run_regression_on_agg(p_agg_b, "Definition B: Rookie Regular Season on Valid Pass Plays", min_snaps=20)
run_regression_on_agg(p_agg_b, "Definition B: Rookie Regular Season on Valid Pass Plays", min_snaps=50)
