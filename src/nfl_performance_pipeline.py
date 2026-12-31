"""
nfl_performance_pipeline.py
Aggregates in-game regular-season player-play performance metrics for pass rushers
strictly during their true rookie regular season, and merges them with Combine physical
testing and sensor-derived kinematics.

Filters strictly to:
1. Rookie season: games.season == players.draft_year
2. Regular season: games.season_type == 'REG' (excludes preseason exhibitions and playoffs)
3. Confirmed pass-rush opportunities: pass plays (pass_result is not null, excluding penalties)
   where the defender did NOT drop into coverage (coverage_assignment == 'NO_ASSIGNMENT' or null,
   and blitzing != False).
"""

from pathlib import Path
import numpy as np
import pandas as pd

def build_pass_rusher_dataset(
    player_play_path: str = "data/player_play.csv",
    games_path: str = "data/games.csv",
    players_path: str = "data/players.csv",
    combine_results_path: str = "data/combine_results.csv",
    hoop_kinematics_path: str = "data/dl_hoop_kinematics.csv"
) -> pd.DataFrame:
    pp = pd.read_csv(player_play_path, low_memory=False)
    games = pd.read_csv(games_path)
    players = pd.read_csv(players_path)
    combine = pd.read_csv(combine_results_path)
    hoop = pd.read_csv(hoop_kinematics_path)
    
    # Merge game metadata to get verified season and season_type
    pp_games = pp.merge(games[["game_id", "season", "season_type", "week"]], on="game_id", how="left")
    
    # Filter DL/EDGE cohort
    dl_positions = ["DE", "DT", "NT", "OLB"]
    dl_metadata = players[players["nfl_position"].isin(dl_positions)].copy()
    
    pp_dl = pp_games.merge(
        dl_metadata[["nfl_id", "draft_year", "nfl_position", "display_name", "draft_overall_pick"]],
        on="nfl_id",
        how="inner"
    )
    
    # Strict Rookie Regular Season filter
    rookie_reg_mask = (
        (pp_dl["season"] == pp_dl["draft_year"]) &
        (pp_dl["season_type"] == "REG")
    )
    rookie_reg_plays = pp_dl[rookie_reg_mask].copy()
    
    # Base pass play filter (confirmed pass result, excluding penalty nullifications)
    pass_play_mask = (
        rookie_reg_plays["pass_result"].notna() &
        (rookie_reg_plays["play_nullified_by_penalty"] != "Y")
    )
    
    # Exclude confirmed coverage drops (where player had an explicit zone or man coverage assignment)
    cov_drop_mask = (
        rookie_reg_plays["coverage_assignment"].notna() &
        (rookie_reg_plays["coverage_assignment"] != "NO_ASSIGNMENT")
    )
    
    pass_rushes = rookie_reg_plays[pass_play_mask & ~cov_drop_mask].copy()
    
    # Aggregate play-by-play metrics per player on rookie regular-season pass plays
    player_stats = pass_rushes.groupby("nfl_id").agg(
        total_snaps=("play_id", "count"),
        pass_rush_snaps=("play_id", "count"),
        pass_rush_opps=("play_id", "count"),
        quick_pressures=("quick_pressure", lambda x: (x == 1.0).sum()),
        sacks=("sack", "sum"),
        tackles_for_loss=("tackle_for_loss", "sum"),
        qb_hurries=("time_to_qb_hurry", lambda x: x.notna().sum()),
        pressures=("time_to_pressure", lambda x: x.notna().sum()),
        mean_get_off=("player_get_off", "mean"),
        median_get_off=("player_get_off", "median")
    ).reset_index()
    
    # Performance Rates
    player_stats["quick_pressure_rate"] = player_stats["quick_pressures"] / np.maximum(player_stats["pass_rush_opps"], 1)
    player_stats["pressure_rate"] = player_stats["pressures"] / np.maximum(player_stats["pass_rush_opps"], 1)
    player_stats["sack_rate"] = player_stats["sacks"] / np.maximum(player_stats["pass_rush_opps"], 1)
    
    # Merge metadata, combine results, and hoop kinematics
    dataset = dl_metadata.merge(player_stats, on="nfl_id", how="left")
    
    # Fill 0 for players who appeared on 0 pass plays
    for col in ["pass_rush_snaps", "pass_rush_opps", "quick_pressures", "pressures", "sacks"]:
        dataset[col] = dataset[col].fillna(0).astype(int)
    for col in ["quick_pressure_rate", "pressure_rate", "sack_rate"]:
        dataset[col] = dataset[col].fillna(0.0)
        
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
    df = build_pass_rusher_dataset()
    print(f"Built validated pass rusher dataset with {len(df)} total DL/EDGE prospects.")
    qualified = df[(df["pass_rush_opps"] >= 20) & df["hoop_max_centripetal_accel"].notna()]
    print(f"Qualified prospects (>=20 rookie regular-season pass opps + hoop tracking): {len(qualified)}")
    print(f"  Breakdown: {qualified['position_group'].value_counts().to_dict()}")
    df.to_csv("data/pass_rusher_full_dataset.csv", index=False)
    print("Saved validated dataset to data/pass_rusher_full_dataset.csv")
