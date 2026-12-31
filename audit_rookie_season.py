import pandas as pd
import numpy as np

players = pd.read_csv("data/players.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")

# Merge pp with games
pp_games = pp.merge(games[["game_id", "season", "season_type", "week"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "display_name", "draft_year", "nfl_position"]], on="nfl_id", how="left")

dl_positions = ["DE", "DT", "NT", "OLB"]
dl_pp = pp_games[pp_games["nfl_position"].isin(dl_positions)].copy()

print("Total DL plays in pp_games:", len(dl_pp))
print("\nPlays by season and draft_year:")
print(pd.crosstab(dl_pp["draft_year"], dl_pp["season"]))

print("\nPlays by season_type and draft_year:")
print(pd.crosstab(dl_pp["draft_year"], dl_pp["season_type"]))

print("\nCheck rookie season definition (season == draft_year):")
rookie_mask = (dl_pp["season"] == dl_pp["draft_year"])
print("Rookie plays count:", rookie_mask.sum())
print("Non-rookie plays count:", (~rookie_mask).sum())
print("Non-rookie breakdown by season vs draft_year:")
print(pd.crosstab(dl_pp.loc[~rookie_mask, "draft_year"], dl_pp.loc[~rookie_mask, "season"]))

print("\nRookie REGULAR season plays (season == draft_year & season_type == 'REG'):")
rookie_reg_mask = (dl_pp["season"] == dl_pp["draft_year"]) & (dl_pp["season_type"] == "REG")
print("Rookie REG plays count:", rookie_reg_mask.sum())
