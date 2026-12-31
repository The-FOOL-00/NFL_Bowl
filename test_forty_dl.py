import pandas as pd
import numpy as np
from scipy.signal import savgol_filter
import statsmodels.formula.api as smf

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

dl_players = set(players[players["nfl_position"].isin(["DE", "DT", "NT", "OLB"])]["nfl_id"])
forty_dl = ct[(ct["drill_name"] == "FORTY_YARD_DASH") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(dl_players))].copy()
forty_dl["time"] = pd.to_datetime(forty_dl["time"])
forty_dl = forty_dl.sort_values(["event_id", "time"]).reset_index(drop=True)

print(f"DL Forty yard dash rows: {len(forty_dl):,}, unique players: {forty_dl['nfl_id'].nunique()}")

def analyze_forty(g):
    if len(g) < 15:
        return None
    t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
    s = g["s"].to_numpy()
    a = g["a"].to_numpy()
    
    # First 1.5 seconds: initial drive phase
    drive_mask = (t >= 0.0) & (t <= 1.5)
    if not np.any(drive_mask):
        return None
        
    peak_accel_1s = np.max(a[drive_mask])
    time_to_peak_accel = t[drive_mask][np.argmax(a[drive_mask])]
    speed_at_1s = s[np.argmin(np.abs(t - 1.0))]
    
    # Calculate jerk (da/dt) during initial launch
    dt = np.diff(t)
    da = np.diff(a)
    jerk = da / np.maximum(dt, 0.05)
    peak_jerk = np.max(jerk[:10]) if len(jerk) >= 10 else np.nan
    
    return {
        "event_id": g["event_id"].iloc[0],
        "nfl_id": g["nfl_id"].iloc[0],
        "draft_year": g["draft_year"].iloc[0],
        "peak_accel_1s": peak_accel_1s,
        "time_to_peak_accel": time_to_peak_accel,
        "speed_at_1s": speed_at_1s,
        "peak_jerk": peak_jerk
    }

forty_feats = []
for event_id, group in forty_dl.groupby("event_id"):
    res = analyze_forty(group)
    if res:
        forty_feats.append(res)

forty_df = pd.DataFrame(forty_feats)
player_forty = forty_df.groupby(["draft_year", "nfl_id"]).agg(
    mean_peak_accel=("peak_accel_1s", "mean"),
    mean_speed_at_1s=("speed_at_1s", "mean"),
    mean_peak_jerk=("peak_jerk", "mean")
).reset_index()

# Merge with player_play get_off
dl_pp = pp[pp["nfl_id"].isin(player_forty["nfl_id"]) & pp["player_get_off"].notna()].copy()
dl_summary = dl_pp.groupby("nfl_id").agg(
    snaps=("play_id", "count"),
    mean_get_off=("player_get_off", "mean"),
    quick_pressure_rate=("quick_pressure", lambda x: np.nanmean(x == 1.0))
).reset_index()

merged = player_forty.merge(dl_summary, on="nfl_id").merge(combine[["nfl_id", "forty", "ten_yd_split", "combine_weight"]], on="nfl_id")
merged = merged.merge(players[["nfl_id", "display_name", "nfl_position", "draft_overall_pick"]], on="nfl_id")

print("\nCorrelations with In-Game Get Off (lower is faster):")
for col in ["ten_yd_split", "forty", "mean_peak_accel", "mean_speed_at_1s", "mean_peak_jerk", "combine_weight"]:
    valid = merged.dropna(subset=[col, "mean_get_off"])
    corr = np.corrcoef(valid[col], valid["mean_get_off"])[0, 1]
    print(f"  {col}: r = {corr:.3f} (N={len(valid)})")

# Regression model: Does sensor acceleration add value over electronic ten_yd_split?
m_getoff = smf.ols("mean_get_off ~ ten_yd_split + mean_speed_at_1s + combine_weight", data=merged).fit()
print("\nRegression Predicting In-Game Get-Off:")
print(m_getoff.summary().tables[1])
print(f"R-squared: {m_getoff.rsquared:.4f}")
