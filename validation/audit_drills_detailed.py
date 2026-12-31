import pandas as pd

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
cr = pd.read_csv("data/combine_results.csv")
players = pd.read_csv("data/players.csv")
merged = players.merge(cr, on=["nfl_id", "draft_year"], how="left")

ct_players = ct[ct["entity_type"] == "PLAYER"].drop_duplicates(subset=["nfl_id", "drill_name", "attempt"]).merge(
    merged[["nfl_id", "combine_position", "nfl_position", "draft_year"]], on="nfl_id", how="left"
)

drill_summary = ct_players.groupby(["combine_position", "drill_name"]).agg(
    n_players=("nfl_id", "nunique"),
    total_attempts=("attempt", "count"),
    retest_players=("nfl_id", lambda x: (x.value_counts() >= 2).sum())
).reset_index()

for pos in ["DL", "OL", "DB", "WR", "TE"]:
    print(f"\n=================== POSITION: {pos} ===================")
    sub = drill_summary[drill_summary["combine_position"] == pos].sort_values("n_players", ascending=False)
    print(sub.to_string(index=False))
