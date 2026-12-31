import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.metrics import mean_squared_error

players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
hoop = pd.read_csv("data/dl_hoop_kinematics.csv")

pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "display_name", "draft_year", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="left")

dl_positions = ["DE", "DT", "NT", "OLB"]
dl_pp = pp_games[pp_games["nfl_position"].isin(dl_positions)].copy()

# Rookie regular season pass plays
rookie_reg_pass = dl_pp[
    (dl_pp["season"] == dl_pp["draft_year"]) &
    (dl_pp["season_type"] == "REG") &
    dl_pp["pass_result"].notna() &
    (dl_pp["play_nullified_by_penalty"] != "Y")
].copy()

# Aggregate by player
p_agg = rookie_reg_pass.groupby("nfl_id").agg(
    pass_rush_opps=("play_id", "count"),
    quick_pressures=("quick_pressure", lambda x: (x == 1.0).sum()),
    pressures=("time_to_pressure", lambda x: x.notna().sum()),
    sacks=("sack", "sum")
).reset_index()

p_agg["quick_pressure_rate"] = p_agg["quick_pressures"] / p_agg["pass_rush_opps"]

# Merge with player info, combine results, hoop kinematics
df_all = p_agg.merge(players, on="nfl_id", how="inner")
df_all = df_all.merge(combine[["nfl_id", "ten_yd_split", "combine_weight", "forty"]], on="nfl_id", how="left")
df_all = df_all.merge(hoop, on=["nfl_id", "draft_year"], how="inner")

df_all["position_group"] = df_all["nfl_position"].map({"DE": "EDGE", "OLB": "EDGE", "DT": "INTERIOR", "NT": "INTERIOR"})
df_all["draft_overall_pick_imputed"] = df_all["draft_overall_pick"].fillna(260)

# Filter min 20 pass rush opps
df_valid = df_all[df_all["pass_rush_opps"] >= 20].copy()
print(f"Total valid players (>=20 rookie pass opps): {len(df_valid)}")
print(f"  EDGE: {(df_valid['position_group'] == 'EDGE').sum()}")
print(f"  INTERIOR: {(df_valid['position_group'] == 'INTERIOR').sum()}")

# 1. Interior Model
int_df = df_valid[df_valid["position_group"] == "INTERIOR"].copy()
for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
    int_df[f"{col}_z"] = (int_df[col] - int_df[col].mean()) / int_df[col].std()
int_clean = int_df.dropna(subset=["ten_yd_split_z", "hoop_max_centripetal_accel_z", "quick_pressure_rate"]).copy()

m_int_base = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=int_clean).fit()
m_int_aug = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=int_clean).fit()

print(f"\nINTERIOR LINEMEN (N = {len(int_clean)}):")
print(f"Base R2: {m_int_base.rsquared:.4f}, Aug R2: {m_int_aug.rsquared:.4f}")
print("Augmented Interior Model:")
print(m_int_aug.summary().tables[1])

# 2. Pooled Model with Position Interaction
edge_df = df_valid[df_valid["position_group"] == "EDGE"].copy()
for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
    edge_df[f"{col}_z"] = (edge_df[col] - edge_df[col].mean()) / edge_df[col].std()
edge_clean = edge_df.dropna(subset=["ten_yd_split_z", "hoop_max_centripetal_accel_z", "quick_pressure_rate"]).copy()

pooled = pd.concat([edge_clean, int_clean], ignore_index=True)
pooled["is_edge"] = (pooled["position_group"] == "EDGE").astype(int)

m_interact = smf.ols(
    "quick_pressure_rate ~ is_edge * hoop_max_centripetal_accel_z + is_edge * ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z",
    data=pooled
).fit()
print("\n" + "="*70)
print("POOLED MODEL: EDGE vs INTERIOR INTERACTION")
print("="*70)
print(m_interact.summary().tables[1])

# 3. Binomial / GLM Model for EDGE Rushers (Count of Quick Pressures out of Pass Rush Opportunities)
print("\n" + "="*70)
print("BINOMIAL GLM FOR EDGE RUSHERS")
print("="*70)
glm_base = smf.glm(
    "quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z",
    data=edge_clean,
    family=sm.families.Binomial()
).fit()
glm_aug = smf.glm(
    "quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z",
    data=edge_clean,
    family=sm.families.Binomial()
).fit()
print("GLM Augmented Model (Peak Bend added):")
print(glm_aug.summary().tables[1])
print(f"Deviance change: {glm_base.deviance - glm_aug.deviance:.2f}")

# 4. Athlete-Level Bootstrap for Peak Bend Coefficient (N=1000 resamples)
print("\n" + "="*70)
print("ATHLETE-LEVEL BOOTSTRAP (1,000 iterations)")
print("="*70)
np.random.seed(42)
boot_betas = []
n_players = len(edge_clean)

for _ in range(1000):
    sample = edge_clean.sample(n=n_players, replace=True)
    try:
        m = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=sample).fit()
        boot_betas.append(m.params["hoop_max_centripetal_accel_z"])
    except:
        pass

boot_betas = np.array(boot_betas)
print(f"Bootstrap Mean Beta: {boot_betas.mean():.4f}")
print(f"Bootstrap 95% CI: [{np.percentile(boot_betas, 2.5):.4f}, {np.percentile(boot_betas, 97.5):.4f}]")
print(f"Bootstrap p-value (proportion <= 0): {(boot_betas <= 0).mean():.4f}")

# 5. Leave-One-Draft-Year-Out Validation
print("\n" + "="*70)
print("LEAVE-ONE-DRAFT-YEAR-OUT VALIDATION (EDGE RUSHERS)")
print("="*70)
years = sorted(edge_clean["draft_year"].unique())
for holdout_year in years:
    train = edge_clean[edge_clean["draft_year"] != holdout_year]
    test = edge_clean[edge_clean["draft_year"] == holdout_year]
    
    m_b = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=train).fit()
    m_a = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=train).fit()
    
    rmse_b = np.sqrt(mean_squared_error(test["quick_pressure_rate"], m_b.predict(test)))
    rmse_a = np.sqrt(mean_squared_error(test["quick_pressure_rate"], m_a.predict(test)))
    diff_pct = (1 - rmse_a / rmse_b) * 100
    print(f"Holdout Year {holdout_year} (N_test={len(test)}): Baseline RMSE = {rmse_b:.5f}, Augmented RMSE = {rmse_a:.5f} ({diff_pct:+.2f}%)")
