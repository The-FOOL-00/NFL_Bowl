import pandas as pd
import numpy as np

players = pd.read_csv("data/players.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")

pp_games = pp.merge(games[["game_id", "season", "season_type", "week"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "display_name", "draft_year", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="left")

# Restrict to DL/EDGE positions
dl_positions = ["DE", "DT", "NT", "OLB"]
dl_pp = pp_games[pp_games["nfl_position"].isin(dl_positions)].copy()

dl_pp["position_group"] = dl_pp["nfl_position"].map({
    "DE": "EDGE",
    "OLB": "EDGE",
    "DT": "INTERIOR",
    "NT": "INTERIOR"
})

# Filter: Rookie season & Regular season
rookie_reg = dl_pp[(dl_pp["season"] == dl_pp["draft_year"]) & (dl_pp["season_type"] == "REG")].copy()

print(f"Total Rookie Regular Season DL/EDGE plays: {len(rookie_reg):,}")
print(f"  EDGE (DE/OLB): {(rookie_reg['position_group'] == 'EDGE').sum():,}")
print(f"  INTERIOR (DT/NT): {(rookie_reg['position_group'] == 'INTERIOR').sum():,}")

edge_rookie = rookie_reg[rookie_reg["position_group"] == "EDGE"].copy()

print("\n" + "="*70)
print("FIELD DISTRIBUTIONS FOR ROOKIE REGULAR-SEASON EDGE PLAYS (N = {})".format(len(edge_rookie)))
print("="*70)

target_cols = [
    "pass_result",
    "quick_pressure",
    "time_to_pressure",
    "time_to_qb_hurry",
    "player_get_off",
    "blitzing",
    "coverage_assignment",
    "coverage_assignment_at_snap",
    "sack",
    "unblocked_pressure",
    "lined_up_position"
]

for col in target_cols:
    val_counts = edge_rookie[col].value_counts(dropna=False)
    missing = edge_rookie[col].isna().sum()
    print(f"\n--- {col} --- (Missing: {missing:,} / {len(edge_rookie):,}, {missing/len(edge_rookie)*100:.1f}%)")
    print(val_counts.head(10).to_dict())

print("\n" + "="*70)
print("CROSS-TABULATION: PASS PLAYS VS COVERAGE / RUSH ON ROOKIE EDGE")
print("="*70)
print("\nPass plays (pass_result.notna()):")
edge_pass = edge_rookie[edge_rookie["pass_result"].notna()].copy()
print(f"Total EDGE plays where pass_result is notna: {len(edge_pass):,}")
print(f"Total EDGE plays where pass_result is NaN (Run plays): {(edge_rookie['pass_result'].isna()).sum():,}")

print("\nOn pass plays, coverage_assignment distribution:")
print(edge_pass["coverage_assignment"].value_counts(dropna=False))

print("\nOn pass plays, coverage_assignment_at_snap distribution:")
print(edge_pass["coverage_assignment_at_snap"].value_counts(dropna=False))

print("\nOn pass plays, blitzing distribution:")
print(edge_pass["blitzing"].value_counts(dropna=False))

print("\nOn pass plays, player_get_off distribution:")
print(f"player_get_off not null: {edge_pass['player_get_off'].notna().sum():,}")
print(f"player_get_off null: {edge_pass['player_get_off'].isna().sum():,}")

print("\nOn pass plays, quick_pressure distribution:")
print(edge_pass["quick_pressure"].value_counts(dropna=False))

print("\nOn pass plays, sack distribution:")
print(edge_pass["sack"].value_counts(dropna=False))
