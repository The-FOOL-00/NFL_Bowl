import pandas as pd
import numpy as np

pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
pp = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")

print("Checking quick_pressure non-null rows:")
qp_notnull = pp[pp["quick_pressure"].notna()].copy()
print(f"Total rows where quick_pressure is not null: {len(qp_notnull)}")
print("Distribution by season:", qp_notnull["season"].value_counts().to_dict())
print("Distribution by season_type:", qp_notnull["season_type"].value_counts().to_dict())
print("Distribution of quick_pressure values:", qp_notnull["quick_pressure"].value_counts().to_dict())

print("\nWhat else is non-null when quick_pressure is not null?")
for col in ["time_to_pressure", "time_to_qb_hurry", "sack", "unblocked_pressure", "player_get_off"]:
    print(f"  {col}: {qp_notnull[col].notna().sum()} / {len(qp_notnull)}")

print("\nWhat about plays where time_to_pressure is not null?")
ttp_notnull = pp[pp["time_to_pressure"].notna()].copy()
print(f"Total rows where time_to_pressure is not null: {len(ttp_notnull)}")
print("In ttp_notnull, how many have quick_pressure not null?", ttp_notnull["quick_pressure"].notna().sum())
print("In ttp_notnull, relationship between time_to_pressure and quick_pressure:")
print(ttp_notnull.groupby("quick_pressure")["time_to_pressure"].describe())
