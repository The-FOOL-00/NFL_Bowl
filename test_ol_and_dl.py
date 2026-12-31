import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

# 1. OL PULL DRILL & PASS PROTECTION
ol_players = players[players["nfl_position"].isin(["T", "G", "C"])]["nfl_id"].unique()
ol_ct = ct[(ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(ol_players))].copy()

print(f"Total OL prospects: {len(ol_players)}")
print(f"Tracked OL prospects in combine: {ol_ct['nfl_id'].nunique()}")

print("\nOL Drills in Combine:")
print(ol_ct.groupby("drill_name")["nfl_id"].nunique().sort_values(ascending=False).head(10))

# 2. DL / EDGE GET OFF & BURST
dl_players = players[players["nfl_position"].isin(["DE", "DT", "NT", "OLB"])]["nfl_id"].unique()
dl_ct = ct[(ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(dl_players))].copy()

print(f"\nTotal DL/EDGE prospects: {len(dl_players)}")
print(f"Tracked DL/EDGE prospects in combine: {dl_ct['nfl_id'].nunique()}")
print("\nDL/EDGE Drills in Combine:")
print(dl_ct.groupby("drill_name")["nfl_id"].nunique().sort_values(ascending=False).head(10))

# In-game DL stats
dl_pp = pp[(pp["nfl_id"].isin(dl_players)) & (pp["player_get_off"].notna())].copy()
print(f"\nDL in-game plays with player_get_off: {len(dl_pp):,}")
print(f"Unique DL with player_get_off: {dl_pp['nfl_id'].nunique()}")
print(dl_pp.groupby("nfl_id")["player_get_off"].agg(["count", "mean", "median", "std"]).head(10))
