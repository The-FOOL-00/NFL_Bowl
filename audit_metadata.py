import pandas as pd

players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
career = pd.read_csv("data/player_career_successes.csv")

print(f"Total players in cohort: {len(players)}")
print(players.groupby("draft_year")["nfl_id"].count())
print("\nPosition distribution:")
print(players.groupby(["draft_year", "nfl_position"])["nfl_id"].count().unstack(fill_value=0))

print("\nCombine results test availability:")
testing_cols = ["forty", "ten_yd_split", "vertical", "broad_jump", "three_cone", "short_shuttle", "bench_reps"]
for col in testing_cols:
    avail = combine[col].notna().sum()
    print(f"  {col}: {avail}/{len(combine)} ({avail/len(combine)*100:.1f}%)")

print("\nCareer games started & active:")
print(career[["career_games_active", "career_games_started", "career_offensive_snaps", "career_defensive_snaps"]].describe().round(1))
