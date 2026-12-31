import pandas as pd
import numpy as np

players = pd.read_csv("data/players.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")

pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "display_name", "draft_year", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="left")

dl_positions = ["DE", "DT", "NT", "OLB"]
dl_pp = pp_games[pp_games["nfl_position"].isin(dl_positions)].copy()

dl_pp["position_group"] = dl_pp["nfl_position"].map({
    "DE": "EDGE",
    "OLB": "EDGE",
    "DT": "INTERIOR",
    "NT": "INTERIOR"
})

# Filter strictly to Rookie Regular Season
rookie_reg = dl_pp[(dl_pp["season"] == dl_pp["draft_year"]) & (dl_pp["season_type"] == "REG")].copy()

cols = [
    "pass_result",
    "quick_pressure",
    "time_to_pressure",
    "time_to_qb_hurry",
    "player_get_off",
    "blitzing",
    "coverage_assignment",
    "sack",
    "unblocked_pressure"
]

print("=== OVERALL ROOKIE REGULAR SEASON COUNTS BY POSITION GROUP ===")
for pgroup in ["EDGE", "INTERIOR"]:
    sub = rookie_reg[rookie_reg["position_group"] == pgroup]
    print(f"\n{'='*30} {pgroup} (Total Rows: {len(sub):,}) {'='*30}")
    for col in cols:
        s = sub[col]
        missing = s.isna().sum()
        non_missing = s.notna().sum()
        
        # Breakdown of values
        if col == "pass_result":
            val_dist = s.value_counts(dropna=False).to_dict()
            print(f"  {col:25s}: Non-null={non_missing:,}, Null={missing:,} | Values: {val_dist}")
        elif col in ["quick_pressure", "unblocked_pressure", "blitzing"]:
            t_count = (s == True).sum()
            f_count = (s == False).sum()
            print(f"  {col:25s}: True={t_count:,}, False={f_count:,}, Null={missing:,}")
        elif col in ["time_to_pressure", "time_to_qb_hurry", "player_get_off"]:
            pos_count = (s > 0).sum()
            zero_count = (s == 0).sum()
            print(f"  {col:25s}: Positive={pos_count:,}, Zero={zero_count:,}, Null={missing:,} (mean={s.mean():.3f})")
        elif col == "sack":
            zero_count = (s == 0).sum()
            half_count = (s == 0.5).sum()
            one_count = (s == 1.0).sum()
            other_pos = ((s > 0) & (s != 0.5) & (s != 1.0)).sum()
            print(f"  {col:25s}: 0.0={zero_count:,}, 0.5={half_count:,}, 1.0={one_count:,}, other={other_pos:,}, Null={missing:,}")
        elif col == "coverage_assignment":
            no_assign = (s == "NO_ASSIGNMENT").sum()
            assigned = ((s.notna()) & (s != "NO_ASSIGNMENT")).sum()
            print(f"  {col:25s}: NO_ASSIGNMENT={no_assign:,}, Coverage Drop={assigned:,}, Null={missing:,}")

print("\n\n=== ROOKIE REGULAR SEASON EDGE COUNTS BY DRAFT YEAR ===")
edge_sub = rookie_reg[rookie_reg["position_group"] == "EDGE"]
for year in [2023, 2024, 2025]:
    sub = edge_sub[edge_sub["draft_year"] == year]
    print(f"\n{'='*30} EDGE DRAFT YEAR {year} (Total Rows: {len(sub):,}) {'='*30}")
    for col in cols:
        s = sub[col]
        missing = s.isna().sum()
        if col == "pass_result":
            print(f"  {col:25s}: Pass={s.notna().sum():,}, Run={missing:,}")
        elif col == "quick_pressure":
            print(f"  {col:25s}: True={(s==True).sum():,}, False={(s==False).sum():,}, Null={missing:,}")
        elif col == "time_to_pressure":
            print(f"  {col:25s}: Recorded={(s.notna()).sum():,}, Null={missing:,}")
        elif col == "time_to_qb_hurry":
            print(f"  {col:25s}: Recorded={(s.notna()).sum():,}, Null={missing:,}")
        elif col == "player_get_off":
            print(f"  {col:25s}: Recorded={(s.notna()).sum():,}, Null={missing:,}")
        elif col == "blitzing":
            print(f"  {col:25s}: True={(s==True).sum():,}, False={(s==False).sum():,}, Null={missing:,}")
        elif col == "coverage_assignment":
            print(f"  {col:25s}: NO_ASSIGNMENT={(s=='NO_ASSIGNMENT').sum():,}, Drop={((s.notna())&(s!='NO_ASSIGNMENT')).sum():,}, Null={missing:,}")
        elif col == "sack":
            print(f"  {col:25s}: Sacks={(s>0).sum():,}, 0.0={(s==0).sum():,}, Null={missing:,}")
        elif col == "unblocked_pressure":
            print(f"  {col:25s}: True={(s==True).sum():,}, False={(s==False).sum():,}, Null={missing:,}")
