import pandas as pd
import numpy as np
from scipy.signal import savgol_filter
import statsmodels.formula.api as smf

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
games = pd.read_csv("data/games.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

ol_players = players[players["nfl_position"].isin(["T", "G", "C"])].copy()
ol_ids = set(ol_players["nfl_id"])

ol_drop = ct[(ct["drill_name"] == "PASS_RUSH_DROP") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(ol_ids))].copy()
ol_drop = ol_drop.sort_values(["nfl_id", "attempt", "time"]).reset_index(drop=True)

def extract_drop_features(rep):
    if len(rep) < 10:
        return None
    x = rep["x"].to_numpy()
    y = rep["y"].to_numpy()
    w = min(7, len(x) - (1 - len(x) % 2))
    vx = savgol_filter(x, w, 2, deriv=1, delta=0.1)
    vy = savgol_filter(y, w, 2, deriv=1, delta=0.1)
    v = np.hypot(vx, vy)
    ax = savgol_filter(x, w, 2, deriv=2, delta=0.1)
    ay = savgol_filter(y, w, 2, deriv=2, delta=0.1)
    a = np.hypot(ax, ay)
    
    set_depth = float(np.max(np.hypot(x - x[0], y - y[0])))
    peak_speed = float(np.max(v))
    peak_accel = float(np.max(a))
    
    return {
        "nfl_id": int(rep["nfl_id"].iloc[0]),
        "attempt": int(rep["attempt"].iloc[0]),
        "set_depth": set_depth,
        "peak_speed": peak_speed,
        "peak_accel": peak_accel
    }

rep_feats = [extract_drop_features(g) for _, g in ol_drop.groupby(["nfl_id", "attempt"])]
rep_df = pd.DataFrame([f for f in rep_feats if f is not None])

ol_feat_player = rep_df.groupby("nfl_id").agg({
    "set_depth": "mean",
    "peak_speed": "mean",
    "peak_accel": "mean"
}).reset_index()

pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "nfl_position", "draft_year"]], on="nfl_id", how="left")
pp_reg = pp_games[(pp_games["season_type"] == "REG") & (pp_games["season"] == pp_games["draft_year"])].copy()
ol_pp = pp_reg[pp_reg["nfl_id"].isin(ol_ids) & pp_reg["pressure_allowed"].notna()].copy()

ol_nfl = ol_pp.groupby("nfl_id").agg(
    pass_snaps=("pressure_allowed", "count"),
    pressures_allowed=("pressure_allowed", "sum")
).reset_index()
ol_nfl["pressure_rate"] = ol_nfl["pressures_allowed"] / ol_nfl["pass_snaps"]

merged = ol_players.merge(combine[["nfl_id", "ten_yd_split", "forty", "combine_weight", "arm_length"]], on="nfl_id", how="left")
merged = merged.merge(ol_feat_player, on="nfl_id", how="inner").merge(ol_nfl, on="nfl_id", how="inner")

# Clean numeric columns
for col in ["ten_yd_split", "forty", "combine_weight", "arm_length", "draft_overall_pick", "set_depth", "peak_speed", "peak_accel", "pressure_rate"]:
    merged[col] = pd.to_numeric(merged[col], errors="coerce")

m50 = merged[merged["pass_snaps"] >= 50].copy()
print("Correlations with pressure_rate (N=57, >=50 pass snaps):")
for col in ["ten_yd_split", "forty", "combine_weight", "arm_length", "draft_overall_pick", "set_depth", "peak_speed", "peak_accel"]:
    v = m50.dropna(subset=[col, "pressure_rate"])
    r = np.corrcoef(v[col].values.astype(float), v["pressure_rate"].values.astype(float))[0, 1]
    print(f"  {col}: r = {r:+.3f} (N={len(v)})")

print("\nTackles only (N=24):")
tackles = m50[m50["nfl_position"] == "T"].copy()
for col in ["ten_yd_split", "forty", "combine_weight", "arm_length", "draft_overall_pick", "set_depth", "peak_speed", "peak_accel"]:
    v = tackles.dropna(subset=[col, "pressure_rate"])
    r = np.corrcoef(v[col].values.astype(float), v["pressure_rate"].values.astype(float))[0, 1]
    print(f"  {col}: r = {r:+.3f} (N={len(v)})")

m_reg = smf.ols("pressure_rate ~ combine_weight + draft_overall_pick + peak_speed", data=tackles).fit()
print("\nRegression on Tackles:")
print(m_reg.summary().tables[1])
