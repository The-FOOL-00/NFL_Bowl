import pandas as pd
import numpy as np

pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
pp = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")

print("Checking pass play definitions:")
# What defines a pass play at the play level?
# pass_result is notna: C (Complete), I (Incomplete), S (Sack), R (Run/Scramble), IN (Interception)
print(pp["pass_result"].value_counts(dropna=False))

# What defensive metrics exist on pass plays vs all plays?
print("\nMetrics on pass plays (pass_result.notna()):")
pass_plays = pp[pp["pass_result"].notna()]
for col in ["player_get_off", "time_to_pressure", "time_to_qb_hurry", "sack", "quick_pressure", "unblocked_pressure", "blitzing", "pressure_allowed"]:
    non_null = pass_plays[col].notna().sum()
    print(f"  {col:30s}: {non_null:,} ({non_null / len(pass_plays)*100:.1f}%)")

print("\nWhat about quick_pressure values on pass plays?")
print(pass_plays["quick_pressure"].value_counts(dropna=False))

print("\nWhat about quick_pressure values on non-pass plays (pass_result.isna())?")
non_pass = pp[pp["pass_result"].isna()]
print(non_pass["quick_pressure"].value_counts(dropna=False))

print("\nCheck lined_up_position on pass plays:")
print(pass_plays["lined_up_position"].value_counts().head(10))

print("\nFor DL/EDGE players on pass plays:")
dl_pass = pass_plays[pass_plays["lined_up_position"].isin(["DE", "DT", "NT", "OLB", "EDGE", "INTERIOR_LINE"])]
print(f"Total DL/EDGE appearances on pass plays: {len(dl_pass):,}")
print("quick_pressure distribution for DL/EDGE on pass plays:")
print(dl_pass["quick_pressure"].value_counts(dropna=False))
print(f"quick_pressure == 1: {(dl_pass['quick_pressure'] == 1.0).sum():,}")
print(f"quick_pressure == 0: {(dl_pass['quick_pressure'] == 0.0).sum():,}")
print(f"quick_pressure is NaN: {dl_pass['quick_pressure'].isna().sum():,}")
