"""
extract_bend_kinematics.py
Extracts 10 Hz optical tracking kinematics from the NFL Scouting Combine
focusing on RUN_THE_HOOP_DRILL and PASS_RUSH_DRILL to quantify pass-rush bend.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

def extract_hoop_kinematics(combine_tracking_path: str, players_path: str) -> pd.DataFrame:
    """
    Parses RUN_THE_HOOP_DRILL 10 Hz coordinates and computes:
    - Path curvature kappa(t)
    - Instantaneous centripetal acceleration a_c(t) = v(t)^2 * kappa(t)
    - Peak bend velocity and mean centripetal force
    """
    ct = pd.read_csv(combine_tracking_path, low_memory=False)
    players = pd.read_csv(players_path)
    
    # Filter DL/EDGE player frames
    dl_positions = ["DE", "DT", "NT", "OLB"]
    dl_players = set(players[players["nfl_position"].isin(dl_positions)]["nfl_id"])
    
    hoop = ct[
        (ct["drill_name"] == "RUN_THE_HOOP_DRILL") &
        (ct["entity_type"] == "PLAYER") &
        (ct["nfl_id"].isin(dl_players))
    ].copy()
    
    hoop["time"] = pd.to_datetime(hoop["time"])
    hoop = hoop.sort_values(["event_id", "time"]).reset_index(drop=True)
    
    records = []
    
    for event_id, g in hoop.groupby("event_id"):
        if len(g) < 20:
            continue
            
        t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        s = g["s"].to_numpy()
        
        # Check sampling interval
        dt = np.diff(t)
        if len(dt) == 0 or np.median(dt) < 0.05 or np.median(dt) > 0.2:
            continue
            
        # Savitzky-Golay smoothing for smooth derivatives
        window = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if window < 5:
            continue
            
        x_s = savgol_filter(x, window, 2)
        y_s = savgol_filter(y, window, 2)
        
        # Velocity and acceleration components
        dx = np.gradient(x_s, t)
        dy = np.gradient(y_s, t)
        d2x = np.gradient(dx, t)
        d2y = np.gradient(dy, t)
        
        # Curvature kappa = |dx*d2y - dy*d2x| / (dx^2 + dy^2)^(1.5)
        v_sq = dx**2 + dy**2
        speed_denom = np.maximum(v_sq, 0.25)**1.5
        curvature = np.abs(dx * d2y - dy * d2x) / speed_denom
        
        # Centripetal acceleration a_c = v^2 * kappa
        a_c = v_sq * curvature
        
        # Apex bend defined as top 25% curvature window
        bend_mask = curvature > np.quantile(curvature, 0.75)
        bend_speed = np.mean(s[bend_mask]) if np.any(bend_mask) else np.nan
        
        records.append({
            "event_id": event_id,
            "nfl_id": int(g["nfl_id"].iloc[0]),
            "draft_year": int(g["draft_year"].iloc[0]),
            "attempt": int(g["attempt"].iloc[0]) if "attempt" in g.columns else 1,
            "frames": len(g),
            "duration_s": float(t[-1] - t[0]),
            "max_centripetal_accel": float(np.max(a_c)),
            "p90_centripetal_accel": float(np.quantile(a_c, 0.90)),
            "mean_centripetal_accel": float(np.mean(a_c)),
            "peak_curvature": float(np.max(curvature)),
            "mean_bend_speed": float(bend_speed),
            "max_speed": float(np.max(s)),
            "mean_speed": float(np.mean(s))
        })
        
    df_attempts = pd.DataFrame(records)
    
    # Aggregate to player level across repetitions using median/mean
    player_summary = df_attempts.groupby(["draft_year", "nfl_id"]).agg(
        hoop_attempts=("event_id", "count"),
        hoop_mean_centripetal_accel=("mean_centripetal_accel", "mean"),
        hoop_max_centripetal_accel=("max_centripetal_accel", "mean"),
        hoop_p90_centripetal_accel=("p90_centripetal_accel", "mean"),
        hoop_peak_curvature=("peak_curvature", "mean"),
        hoop_bend_speed=("mean_bend_speed", "mean"),
        hoop_max_speed=("max_speed", "mean")
    ).reset_index()
    
    return player_summary

if __name__ == "__main__":
    df = extract_hoop_kinematics("data/combine_tracking.csv", "data/players.csv")
    print(f"Extracted hoop kinematics for {len(df)} players across {df['draft_year'].nunique()} draft classes.")
    df.to_csv("data/dl_hoop_kinematics.csv", index=False)
