"""
process_all_game_tracking.py
Iterates through all downloaded in-game tracking files (2023, 2024, 2025),
extracts in-game rush kinematics for our cohort, and links them to Combine data.
"""

from pathlib import Path
import pandas as pd
import numpy as np
from src.extract_game_rush_kinematics import extract_rush_kinematics_from_year

def main():
    players = pd.read_csv("data/players.csv")
    pp = pd.read_csv("data/player_play.csv", low_memory=False)
    hoop = pd.read_csv("data/dl_hoop_kinematics.csv")
    
    dl_positions = ["DE", "DT", "NT", "OLB"]
    dl_players = set(players[players["nfl_position"].isin(dl_positions)]["nfl_id"])
    
    # Identify pass rush play keys (game_id, play_id, nfl_id)
    pr_mask = (
        pp["player_get_off"].notna() |
        pp["time_to_pressure"].notna() |
        pp["time_to_qb_hurry"].notna() |
        (pp["sack"] > 0) |
        (pp["quick_pressure"] == 1.0)
    )
    pr_plays = pp[pp["nfl_id"].isin(dl_players) & pr_mask]
    pass_rush_keys = set(zip(pr_plays["game_id"], pr_plays["play_id"], pr_plays["nfl_id"]))
    print(f"Total target pass-rush play keys across cohort: {len(pass_rush_keys):,}")
    
    dfs = []
    for year in [2023, 2024, 2025]:
        tracking_path = Path(f"data/game_tracking_{year}.csv")
        if tracking_path.exists() and tracking_path.stat().st_size > 100_000_000:
            df_year = extract_rush_kinematics_from_year(str(tracking_path), dl_players, pass_rush_keys)
            if not df_year.empty:
                dfs.append(df_year)
        else:
            print(f"File {tracking_path} not ready yet, skipping.")
            
    if not dfs:
        print("No in-game tracking data ready.")
        return
        
    all_rushes = pd.concat(dfs, ignore_index=True)
    print(f"\n==========================================")
    print(f"Total analyzed in-game pass-rush trajectories: {len(all_rushes):,}")
    print(f"Unique players tracked in games: {all_rushes['nfl_id'].nunique()}")
    
    # Save play-level rush kinematics
    all_rushes.to_csv("data/in_game_rush_trajectories.csv", index=False)
    
    # Aggregate to player level
    player_game_kin = all_rushes.groupby("nfl_id").agg(
        tracked_rush_plays=("play_id", "count"),
        game_mean_centripetal_accel=("in_game_max_centripetal_accel", "mean"),
        game_p90_centripetal_accel=("in_game_max_centripetal_accel", lambda x: np.nanquantile(x, 0.90)),
        game_path_efficiency=("path_efficiency", "mean"),
        game_mean_speed=("in_game_mean_speed", "mean"),
        game_max_speed=("in_game_max_speed", "mean"),
        game_mean_curvature=("in_game_peak_curvature", "mean")
    ).reset_index()
    
    print("\nPlayer-level In-Game Kinematics Summary:")
    print(player_game_kin.describe().round(3))
    
    # Merge with full dataset
    full_df = pd.read_csv("data/pass_rusher_full_dataset.csv")
    merged = full_df.merge(player_game_kin, on="nfl_id", how="left")
    merged.to_csv("data/pass_rusher_with_game_tracking.csv", index=False)
    print("\nSaved updated dataset with in-game tracking to data/pass_rusher_with_game_tracking.csv")

if __name__ == "__main__":
    main()
