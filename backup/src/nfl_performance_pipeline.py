"""
nfl_performance_pipeline.py
Aggregates in-game regular-season player-play performance metrics for pass rushers
and merges them with Combine physical testing and sensor-derived kinematics.
"""

from pathlib import Path
import numpy as np
import pandas as pd

def build_pass_rusher_dataset(
    player_play_path: str,
    players_path: str,
    combine_results_path: str,
    hoop_kinematics_path: str
) -> pd.DataFrame:
    pp = pd.read_csv(player_play_path, low_memory=False)
    players = pd.read_csv(players_path)
    combine = pd.read_csv(combine_results_path)
    hoop = pd.read_csv(hoop_kinematics_path)
    
    # DL/EDGE cohort
    dl_positions = ["DE", "DT", "NT", "OLB"]
    dl_metadata = players[players["nfl_position"].isin(dl_positions)].copy()
    dl_ids = set(dl_metadata["nfl_id"])
    
    # Filter player_play records for these players
    dl_plays = pp[pp["nfl_id"].isin(dl_ids)].copy()
    
    # Identify pass rush snaps: where player has get_off, or blitzing, or pressure/sack/hurry recorded
    pass_rush_mask = (
        dl_plays["player_get_off"].notna() |
        dl_plays["time_to_pressure"].notna() |
        dl_plays["time_to_qb_hurry"].notna() |
        (dl_plays["sack"] > 0) |
        (dl_plays["quick_pressure"] == 1.0)
    )
    dl_pass_rushes = dl_plays[pass_rush_mask].copy()
    
    # Aggregate play-by-play metrics per player
    agg_dict = {
        "total_snaps": ("play_id", "count"),
        "pass_rush_snaps": ("player_get_off", lambda x: x.notna().sum()),
        "mean_get_off": ("player_get_off", "mean"),
        "median_get_off": ("player_get_off", "median"),
        "p10_get_off": ("player_get_off", lambda x: np.nanquantile(x, 0.10) if x.notna().sum() > 5 else np.nan),
        "quick_pressures": ("quick_pressure", lambda x: (x == 1.0).sum()),
        "sacks": ("sack", "sum"),
        "tackles_for_loss": ("tackle_for_loss", "sum"),
        "qb_hurries": ("time_to_qb_hurry", lambda x: x.notna().sum()),
        "pressures": ("time_to_pressure", lambda x: x.notna().sum())
    }
    
    player_stats = dl_pass_rushes.groupby("nfl_id").agg(**agg_dict).reset_index()
    
    # Rates
    player_stats["quick_pressure_rate"] = player_stats["quick_pressures"] / np.maximum(player_stats["pass_rush_snaps"], 1)
    player_stats["pressure_rate"] = player_stats["pressures"] / np.maximum(player_stats["pass_rush_snaps"], 1)
    player_stats["sack_rate"] = player_stats["sacks"] / np.maximum(player_stats["pass_rush_snaps"], 1)
    
    # Merge metadata, combine results, and hoop kinematics
    dataset = player_stats.merge(dl_metadata, on="nfl_id", how="inner")
    dataset = dataset.merge(
        combine[[
            "nfl_id", "forty", "ten_yd_split", "three_cone", "short_shuttle",
            "vertical", "broad_jump", "combine_weight", "combine_height",
            "arm_length", "wing_span"
        ]],
        on="nfl_id",
        how="left"
    )
    dataset = dataset.merge(hoop, on=["nfl_id", "draft_year"], how="left")
    
    # Map Edge vs Interior
    dataset["position_group"] = dataset["nfl_position"].map({
        "DE": "EDGE",
        "OLB": "EDGE",
        "DT": "INTERIOR",
        "NT": "INTERIOR"
    })
    
    # Impute draft overall pick for UDFAs (assign 260)
    dataset["draft_overall_pick_imputed"] = dataset["draft_overall_pick"].fillna(260)
    
    return dataset

if __name__ == "__main__":
    df = build_pass_rusher_dataset(
        "data/player_play.csv",
        "data/players.csv",
        "data/combine_results.csv",
        "data/dl_hoop_kinematics.csv"
    )
    print(f"Built full dataset with {len(df)} players.")
    print(f"Players with measured hoop kinematics and NFL pass rush snaps: {df['hoop_mean_centripetal_accel'].notna().sum()}")
    df.to_csv("data/pass_rusher_full_dataset.csv", index=False)
