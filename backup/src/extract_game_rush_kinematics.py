"""
extract_game_rush_kinematics.py
Extracts 10 Hz in-game pass-rush trajectory kinematics from game_tracking_2023.csv,
game_tracking_2024.csv, and game_tracking_2025.csv for our rookie pass-rusher cohort.
Computes in-game rush curvature, centripetal acceleration, and path efficiency.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

def extract_rush_kinematics_from_year(tracking_path: str, target_players: set, pass_rush_play_keys: set) -> pd.DataFrame:
    print(f"\nProcessing {tracking_path}...")
    
    usecols = ["game_id", "play_id", "nfl_id", "time", "x", "y", "s", "a", "dir", "event"]
    
    # Process in chunks to be memory-efficient
    chunk_size = 500_000
    records = []
    
    # Store relevant plays in memory
    filtered_frames = []
    for chunk in pd.read_csv(tracking_path, usecols=usecols, chunksize=chunk_size, low_memory=False):
        matched = chunk[
            chunk["nfl_id"].isin(target_players)
        ].copy()
        if not matched.empty:
            filtered_frames.append(matched)
            
    if not filtered_frames:
        return pd.DataFrame()
        
    df_all = pd.concat(filtered_frames, ignore_index=True)
    print(f"  Extracted {len(df_all):,} player-frames for target pass rushers.")
    
    df_all["time"] = pd.to_datetime(df_all["time"])
    
    # Group by play
    grouped = df_all.groupby(["game_id", "play_id", "nfl_id"])
    print(f"  Analyzing {len(grouped):,} unique player-plays...")
    
    terminal_events = {"pass_forward", "sack", "qb_strip_sack", "tackle", "first_contact", "fumble", "out_of_bounds"}
    
    for (game_id, play_id, nfl_id), g in grouped:
        # Check if play key is in pass_rush_play_keys if provided
        if pass_rush_play_keys and (game_id, play_id, nfl_id) not in pass_rush_play_keys:
            continue
            
        g = g.sort_values("time").reset_index(drop=True)
        if len(g) < 10:
            continue
            
        # Determine start index: ball_snap
        snap_idx = 0
        snap_matches = g.index[g["event"] == "ball_snap"].tolist()
        if snap_matches:
            snap_idx = snap_matches[0]
            
        # Determine end index: first terminal event after snap
        end_idx = len(g) - 1
        term_matches = g.index[(g.index > snap_idx) & (g["event"].isin(terminal_events))].tolist()
        if term_matches:
            end_idx = term_matches[0]
            
        rush_frames = g.iloc[snap_idx : end_idx + 1]
        if len(rush_frames) < 8:
            continue
            
        t = (rush_frames["time"] - rush_frames["time"].iloc[0]).dt.total_seconds().to_numpy()
        x = rush_frames["x"].to_numpy()
        y = rush_frames["y"].to_numpy()
        s = rush_frames["s"].to_numpy()
        
        # Check delta time
        dt = np.diff(t)
        if len(dt) == 0 or np.median(dt) < 0.05 or np.median(dt) > 0.2:
            continue
            
        # Compute trajectory length and linear displacement
        dx = np.diff(x)
        dy = np.diff(y)
        step_distances = np.hypot(dx, dy)
        path_length = float(np.sum(step_distances))
        linear_disp = float(np.hypot(x[-1] - x[0], y[-1] - y[0]))
        
        if linear_disp < 1.0 or path_length < 1.0:
            continue
            
        path_efficiency = linear_disp / path_length
        
        # Smooth and calculate in-game curvature and centripetal accel
        window = min(9, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if window < 5:
            continue
            
        x_s = savgol_filter(x, window, 2)
        y_s = savgol_filter(y, window, 2)
        
        vx = np.gradient(x_s, t)
        vy = np.gradient(y_s, t)
        ax = np.gradient(vx, t)
        ay = np.gradient(vy, t)
        
        v_sq = vx**2 + vy**2
        speed_denom = np.maximum(v_sq, 0.25)**1.5
        curvature = np.abs(vx * ay - vy * ax) / speed_denom
        ac = v_sq * curvature
        
        records.append({
            "game_id": game_id,
            "play_id": play_id,
            "nfl_id": nfl_id,
            "rush_duration_s": float(t[-1] - t[0]),
            "path_length_yards": path_length,
            "linear_displacement": linear_disp,
            "path_efficiency": path_efficiency,
            "in_game_max_centripetal_accel": float(np.max(ac)),
            "in_game_mean_centripetal_accel": float(np.mean(ac)),
            "in_game_peak_curvature": float(np.max(curvature)),
            "in_game_mean_speed": float(np.mean(s)),
            "in_game_max_speed": float(np.max(s))
        })
        
    print(f"  Extracted valid rush trajectories from {len(records):,} plays.")
    return pd.DataFrame(records)

if __name__ == "__main__":
    pass
