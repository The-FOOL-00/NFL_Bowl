import pandas as pd
import numpy as np
from scipy.signal import savgol_filter
import statsmodels.formula.api as smf

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

hoop = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["entity_type"] == "PLAYER")].copy()
hoop["time"] = pd.to_datetime(hoop["time"])
hoop = hoop.sort_values(["event_id", "time"]).reset_index(drop=True)

def analyze_hoop_attempt(g):
    if len(g) < 20:
        return None
    t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
    x = g["x"].to_numpy()
    y = g["y"].to_numpy()
    s = g["s"].to_numpy()
    
    # Smooth
    window = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
    if window < 5:
        return None
    x_s = savgol_filter(x, window, 2)
    y_s = savgol_filter(y, window, 2)
    
    dx = np.gradient(x_s, t)
    dy = np.gradient(y_s, t)
    d2x = np.gradient(dx, t)
    d2y = np.gradient(dy, t)
    
    speed_denom = np.maximum(dx**2 + dy**2, 0.25)**1.5
    curvature = np.abs(dx * d2y - dy * d2x) / speed_denom
    
    # Centripetal acceleration a_c = v^2 * kappa
    a_c = (dx**2 + dy**2) * curvature
    
    # Peak bend: top 10% curvature points
    bend_mask = curvature > np.quantile(curvature, 0.75)
    speed_in_bend = np.mean(s[bend_mask]) if np.any(bend_mask) else np.nan
    max_ac = np.max(a_c)
    
    return {
        "event_id": g["event_id"].iloc[0],
        "nfl_id": g["nfl_id"].iloc[0],
        "draft_year": g["draft_year"].iloc[0],
        "max_bend_speed": speed_in_bend,
        "max_centripetal_accel": max_ac,
        "peak_curvature": np.max(curvature),
        "mean_speed": np.mean(s),
        "max_speed": np.max(s)
    }

print("Extracting Run the Hoop features...")
hoop_features = []
for event_id, group in hoop.groupby("event_id"):
    res = analyze_hoop_attempt(group)
    if res:
        hoop_features.append(res)

hoop_df = pd.DataFrame(hoop_features)
print(f"Extracted hoop attempts: {len(hoop_df)}, unique players: {hoop_df['nfl_id'].nunique()}")

# Aggregate by player
player_hoop = hoop_df.groupby(["draft_year", "nfl_id"]).agg(
    mean_bend_speed=("max_bend_speed", "mean"),
    mean_centripetal_accel=("max_centripetal_accel", "mean"),
    mean_hoop_max_speed=("max_speed", "mean")
).reset_index()

# Merge with player_play get_off
dl_pp = pp[pp["nfl_id"].isin(player_hoop["nfl_id"]) & pp["player_get_off"].notna()].copy()
print(f"DL plays with player_get_off: {len(dl_pp):,}, unique players: {dl_pp['nfl_id'].nunique()}")

# Calculate player average get_off and pressure rate
dl_summary = dl_pp.groupby("nfl_id").agg(
    snaps=("play_id", "count"),
    mean_get_off=("player_get_off", "mean"),
    median_get_off=("player_get_off", "median"),
    quick_pressure_rate=("quick_pressure", lambda x: np.nanmean(x == 1.0)),
    sack_count=("sack", "sum")
).reset_index()

merged_dl = player_hoop.merge(dl_summary, on="nfl_id").merge(combine[["nfl_id", "forty", "ten_yd_split", "combine_weight", "three_cone"]], on="nfl_id")
merged_dl = merged_dl.merge(players[["nfl_id", "display_name", "nfl_position", "draft_overall_pick"]], on="nfl_id")

print("\nCorrelations with In-Game Mean Get-Off (lower is faster get-off):")
for col in ["ten_yd_split", "forty", "three_cone", "mean_bend_speed", "mean_centripetal_accel", "mean_hoop_max_speed"]:
    valid = merged_dl.dropna(subset=[col, "mean_get_off"])
    corr = np.corrcoef(valid[col], valid["mean_get_off"])[0, 1]
    print(f"  {col}: r = {corr:.3f} (N={len(valid)})")

print("\nCorrelations with Quick Pressure Rate (<2.5s pressure):")
for col in ["ten_yd_split", "forty", "three_cone", "mean_bend_speed", "mean_centripetal_accel", "mean_hoop_max_speed"]:
    valid = merged_dl.dropna(subset=[col, "quick_pressure_rate"])
    corr = np.corrcoef(valid[col], valid["quick_pressure_rate"])[0, 1]
    print(f"  {col}: r = {corr:.3f} (N={len(valid)})")

print("\nTop 10 Edge Rushers by Hoop Bend Speed:")
print(merged_dl.sort_values("mean_bend_speed", ascending=False)[["display_name", "draft_year", "nfl_position", "mean_bend_speed", "ten_yd_split", "mean_get_off", "quick_pressure_rate"]].head(10).to_string(index=False))
