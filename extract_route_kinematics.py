import pandas as pd
import numpy as np
from scipy.signal import savgol_filter

# Load tracking data
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
players = pd.read_csv("data/players.csv")

# Focus on WR/TE cutting route drills
cutting_drills = [
    "SLANT_ROUTE_LEFT",
    "DAGGER_ROUTE_LEFT",
    "CURL_ROUTE_RIGHT",
    "SLOT_STRIKE_ROUTE_LEFT",
    "COMEBACK_ROUTE_RIGHT",
    "POST_CORNER_ROUTE_RIGHT",
    "SLOT_SAIL_ROUTE_RIGHT"
]

wr_te_ids = set(players[players["nfl_position"].isin(["WR", "TE"])]["nfl_id"])
routes_ct = ct[
    (ct["entity_type"] == "PLAYER") &
    (ct["nfl_id"].isin(wr_te_ids)) &
    (ct["drill_name"].isin(cutting_drills))
].copy()

routes_ct["time"] = pd.to_datetime(routes_ct["time"])
routes_ct = routes_ct.sort_values(["event_id", "time"]).reset_index(drop=True)

print(f"Tracking frames for cutting routes: {len(routes_ct):,}")
print(f"Unique attempts: {routes_ct['event_id'].nunique()}")
print(f"Unique players: {routes_ct['nfl_id'].nunique()}")

def analyze_attempt(g):
    """
    Extract kinematic features from a single route drill attempt:
    - Peak speed before cut
    - Minimum speed at cut apex
    - Apex speed retention ratio (v_apex / v_entry)
    - Peak deceleration into cut
    - Re-acceleration exit burst in 0.5s post-cut
    """
    if len(g) < 15:
        return None
    
    t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
    x = g["x"].to_numpy()
    y = g["y"].to_numpy()
    s = g["s"].to_numpy()
    
    # Calculate velocities and accelerations if dt is consistent (~0.1s)
    dt = np.diff(t)
    if len(dt) == 0 or np.median(dt) < 0.05 or np.median(dt) > 0.2:
        return None
    
    # Smooth coordinates using Savitzky-Golay filter to compute curvature
    window = min(9, len(x) if len(x) % 2 != 0 else len(x) - 1)
    if window < 5:
        return None
        
    x_smooth = savgol_filter(x, window, 2)
    y_smooth = savgol_filter(y, window, 2)
    
    # First derivatives (dx/dt, dy/dt)
    dx = np.gradient(x_smooth, t)
    dy = np.gradient(y_smooth, t)
    
    # Second derivatives (d2x/dt2, d2y/dt2)
    d2x = np.gradient(dx, t)
    d2y = np.gradient(dy, t)
    
    # Curvature: kappa = |dx*d2y - dy*d2x| / (dx^2 + dy^2)^(1.5)
    speed_sq = dx**2 + dy**2
    speed_denom = np.maximum(speed_sq, 0.25)**1.5
    curvature = np.abs(dx * d2y - dy * d2x) / speed_denom
    
    # Identify apex: point of maximum curvature (excluding first 0.5s and last 0.5s)
    valid_range = (t >= 0.5) & (t <= (t[-1] - 0.5))
    if not np.any(valid_range):
        return None
        
    valid_indices = np.where(valid_range)[0]
    apex_idx = valid_indices[np.argmax(curvature[valid_indices])]
    
    # Peak curvature
    max_curvature = curvature[apex_idx]
    if max_curvature < 0.15:  # Not a significant turn/cut
        return None
        
    # Pre-cut window (0.6s prior to apex)
    pre_window = (t >= t[apex_idx] - 0.6) & (t < t[apex_idx])
    # Post-cut window (0.5s after apex)
    post_window = (t > t[apex_idx]) & (t <= t[apex_idx] + 0.5)
    
    if not np.any(pre_window) or not np.any(post_window):
        return None
        
    v_entry = np.max(s[pre_window])
    v_apex = s[apex_idx]
    v_exit = np.max(s[post_window])
    
    # Speed retention ratio
    retention_ratio = v_apex / max(v_entry, 1.0)
    
    # Deceleration rate into break (entry to apex)
    t_entry = t[pre_window][np.argmax(s[pre_window])]
    dt_brake = max(t[apex_idx] - t_entry, 0.1)
    decel_rate = (v_entry - v_apex) / dt_brake
    
    # Re-acceleration burst (apex to exit)
    t_exit = t[post_window][np.argmax(s[post_window])]
    dt_accel = max(t_exit - t[apex_idx], 0.1)
    burst_rate = (v_exit - v_apex) / dt_accel
    
    return {
        "event_id": g["event_id"].iloc[0],
        "nfl_id": g["nfl_id"].iloc[0],
        "draft_year": g["draft_year"].iloc[0],
        "drill_name": g["drill_name"].iloc[0],
        "v_entry": v_entry,
        "v_apex": v_apex,
        "v_exit": v_exit,
        "retention_ratio": retention_ratio,
        "decel_rate": decel_rate,
        "burst_rate": burst_rate,
        "max_curvature": max_curvature,
        "cut_time": t[apex_idx]
    }

print("Extracting kinematic features across all route drill attempts...")
results = []
for event_id, group in routes_ct.groupby("event_id"):
    res = analyze_attempt(group)
    if res:
        results.append(res)

kin_df = pd.DataFrame(results)
print(f"Successfully extracted cuts from {len(kin_df):,} attempts!")
print(f"Unique players with measured cut kinematics: {kin_df['nfl_id'].nunique()}")

print("\nMean metrics by drill:")
print(kin_df.groupby("drill_name")[["v_entry", "v_apex", "retention_ratio", "decel_rate", "burst_rate", "max_curvature"]].mean().round(3))

# Aggregate by player across their route drills
player_kin = kin_df.groupby(["draft_year", "nfl_id"]).agg(
    n_cuts=("event_id", "count"),
    mean_retention=("retention_ratio", "mean"),
    mean_decel=("decel_rate", "mean"),
    mean_burst=("burst_rate", "mean"),
    mean_entry_speed=("v_entry", "mean"),
    mean_apex_speed=("v_apex", "mean")
).reset_index()

print("\nPlayer-level Kinematic Metrics (Top 10 players by Exit Burst):")
player_kin_named = player_kin.merge(players[["nfl_id", "display_name", "nfl_position", "draft_overall_pick"]], on="nfl_id")
print(player_kin_named.sort_values("mean_burst", ascending=False)[["display_name", "nfl_position", "draft_year", "n_cuts", "mean_retention", "mean_burst", "draft_overall_pick"]].head(10).to_string(index=False))

player_kin_named.to_csv("data/player_route_kinematics.csv", index=False)
print("\nSaved player route kinematics to data/player_route_kinematics.csv")
