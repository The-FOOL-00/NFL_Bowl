import pandas as pd
import numpy as np

pp = pd.read_csv("data/player_play.csv", low_memory=False)

print("Checking pass vs run plays in player_play:")
print("pass_result distribution:")
print(pp["pass_result"].value_counts(dropna=False))

print("\nCross-tabulation of player_get_off.notna() vs pass_result.notna():")
print(pd.crosstab(pp["player_get_off"].notna(), pp["pass_result"].notna()))

print("\nWhat about plays where pass_result is null (Run plays) but player_get_off is not null?")
run_plays_with_get_off = pp[pp["pass_result"].isna() & pp["player_get_off"].notna()]
print(f"Count: {len(run_plays_with_get_off)}")
print("Sample descriptions of plays with player_get_off but pass_result is NaN:")
print(run_plays_with_get_off["play_description"].head(5).tolist())
