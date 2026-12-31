import pandas as pd
import numpy as np

print("--- AUDITING COMBINE TRACKING ---")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
print(f"Total rows: {len(ct):,}")
print("Entities:", ct["entity_type"].value_counts().to_dict())

# Check ball frames nfl_id issue
ball_frames = ct[ct["entity_type"] == "BALL"]
print(f"Ball frames with non-null nfl_id: {ball_frames['nfl_id'].notna().sum()} / {len(ball_frames)}")

# Player tracking only
player_ct = ct[ct["entity_type"] == "PLAYER"].copy()
print(f"Player frames: {len(player_ct):,}")
print(f"Unique players tracked: {player_ct['nfl_id'].nunique()}")

print("\nDrill Types:")
print(player_ct.groupby("drill_type")["nfl_id"].nunique().sort_values(ascending=False))

print("\nTop 25 Drill Names (by unique players):")
drill_summary = player_ct.groupby("drill_name").agg(
    players=("nfl_id", "nunique"),
    attempts=("event_id", "nunique"),
    years=("draft_year", "nunique")
).sort_values("players", ascending=False)
print(drill_summary.head(25))

print("\n--- AUDITING PLAYER PLAY ---")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
print(f"Total player-play rows: {len(pp):,}")
print(f"Unique players in player_play: {pp['nfl_id'].nunique()}")

print("\nPlayer-play records by lined_up_position (Top 15):")
print(pp["lined_up_position"].value_counts().head(15))

print("\nWR/TE route separation availability:")
wr_plays = pp[pp["lined_up_position"].isin(["WR", "TE"])].copy()
print(f"Total WR/TE plays: {len(wr_plays):,}")
print(f"WR/TE plays with separation_at_pass_forward: {wr_plays['separation_at_pass_forward'].notna().sum():,}")
print(f"WR/TE targeted plays: {wr_plays['target'].sum():,}")
print(f"WR/TE routes ran breakdown:")
print(wr_plays["route_ran"].value_counts().head(10))

print("\nOL pass protection metrics:")
ol_plays = pp[pp["lined_up_position"].isin(["T", "G", "C"])].copy()
print(f"Total OL plays: {len(ol_plays):,}")
print(f"OL plays with pressure_allowed: {ol_plays['pressure_allowed'].notna().sum():,}")
print(f"OL plays with peak_pressure_probability_allowed: {ol_plays['peak_pressure_probability_allowed'].notna().sum():,}")

print("\nDL pass rush metrics:")
dl_plays = pp[pp["lined_up_position"].isin(["DE", "DT", "NT", "OLB"])].copy()
print(f"Total DL plays: {len(dl_plays):,}")
print(f"DL plays with player_get_off: {dl_plays['player_get_off'].notna().sum():,}")
print(f"DL plays with time_to_pressure: {dl_plays['time_to_pressure'].notna().sum():,}")
print(f"DL plays with quick_pressure: {dl_plays['quick_pressure'].notna().sum():,}")
