import pandas as pd
import numpy as np

players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
pp = pd.read_csv("data/player_play.csv", low_memory=False)

# Filter players: WR and TE
wr_te_players = players[players["nfl_position"].isin(["WR", "TE"])].copy()
print(f"Total WR/TE prospects in cohort: {len(wr_te_players)}")
print(wr_te_players.groupby(["draft_year", "nfl_position"])["nfl_id"].count())

# Combine results 3-cone opt-out for WR/TE
wr_te_combine = combine[combine["nfl_id"].isin(wr_te_players["nfl_id"])]
print("\nWR/TE 3-Cone & Shuttle Participation:")
print(f"  Ran 40-yard dash: {wr_te_combine['forty'].notna().sum()} / {len(wr_te_combine)} ({wr_te_combine['forty'].notna().mean()*100:.1f}%)")
print(f"  Ran 3-cone drill: {wr_te_combine['three_cone'].notna().sum()} / {len(wr_te_combine)} ({wr_te_combine['three_cone'].notna().mean()*100:.1f}%)")
print(f"  Ran Short Shuttle: {wr_te_combine['short_shuttle'].notna().sum()} / {len(wr_te_combine)} ({wr_te_combine['short_shuttle'].notna().mean()*100:.1f}%)")

# Combine tracking drills for WR/TE
player_ct = ct[(ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(wr_te_players["nfl_id"]))].copy()
print("\nUnique WR/TE tracked in Combine:", player_ct["nfl_id"].nunique())

wr_drills = player_ct.groupby(["drill_name", "draft_year"])["nfl_id"].nunique().unstack(fill_value=0)
print("\nWR/TE Drills by Year:")
print(wr_drills)

# In-game outcomes for these WR/TEs
wr_pp = pp[(pp["nfl_id"].isin(wr_te_players["nfl_id"])) & (pp["lined_up_position"].isin(["WR", "SLOT_WR", "TE"]))].copy()
print(f"\nWR/TE in-game snaps: {len(wr_pp):,}")
print(f"Unique WR/TE in player_play: {wr_pp['nfl_id'].nunique()}")

snaps_per_player = wr_pp.groupby("nfl_id").agg(
    total_snaps=("play_id", "count"),
    routes_ran=("route_ran", lambda x: x.notna().sum()),
    sep_records=("separation_at_pass_forward", lambda x: x.notna().sum()),
    targets=("target", "sum")
)
print("\nDistribution of snaps / routes per WR/TE:")
print(snaps_per_player.describe().round(1))
