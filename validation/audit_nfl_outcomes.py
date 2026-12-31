import pandas as pd
import numpy as np

pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
players = pd.read_csv("data/players.csv")

pp_merged = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_merged = pp_merged.merge(players[["nfl_id", "nfl_position", "draft_year"]], on="nfl_id", how="left")

# Rookie regular season
rookie_reg = pp_merged[(pp_merged["season_type"] == "REG") & (pp_merged["season"] == pp_merged["draft_year"])].copy()

print("=== 1. OFFENSIVE LINE (T, G, C) OUTCOMES ===")
ol = rookie_reg[rookie_reg["nfl_position"].isin(["T", "G", "C"])].copy()
print(f"Total rookie regular-season OL snaps: {len(ol):,}, unique players: {ol['nfl_id'].nunique()}")

ol_cols = [
    "pressure_allowed", "sack_allowed", "extended_sack_allowed",
    "time_to_pressure_allowed", "peak_pressure_probability_allowed",
    "pass_rushers_encountered"
]
for col in ol_cols:
    non_null = ol[col].notna().sum()
    pct = non_null / len(ol) * 100
    print(f"  {col}: {non_null:,} non-null ({pct:.1f}%)")
    if non_null > 0 and ol[col].dtype in [bool, int, float]:
        print(f"    mean={ol[col].mean():.4f}, sum={ol[col].sum()}")

# OL pass-block snaps definition: plays where pressure_allowed is not null or pass_rushers_encountered is not null
ol_pass = ol[ol["pressure_allowed"].notna()].copy()
print(f"\nOL confirmed pass protection snaps (pressure_allowed notna): {len(ol_pass):,}")
ol_player_snaps = ol_pass.groupby(["nfl_position", "nfl_id"]).agg(
    pass_snaps=("pressure_allowed", "count"),
    pressures=("pressure_allowed", "sum"),
    sacks=("sack_allowed", "sum")
).reset_index()
ol_player_snaps["pressure_rate"] = ol_player_snaps["pressures"] / ol_player_snaps["pass_snaps"]

print("OL pass protection players by minimum snap thresholds:")
for t in [20, 50, 100, 200, 300]:
    qual = ol_player_snaps[ol_player_snaps["pass_snaps"] >= t]
    print(f"  Threshold >= {t:3d} pass snaps: N = {len(qual)} players (T={len(qual[qual['nfl_position']=='T'])}, G={len(qual[qual['nfl_position']=='G'])}, C={len(qual[qual['nfl_position']=='C'])})")

print("\n=== 2. DEFENSIVE BACK (CB, FS, SS) OUTCOMES ===")
db = rookie_reg[rookie_reg["nfl_position"].isin(["CB", "FS", "SS", "DB"])].copy()
print(f"Total rookie regular-season DB snaps: {len(db):,}, unique players: {db['nfl_id'].nunique()}")

db_cols = [
    "coverage_assignment", "coverage_assignment_at_snap", "team_coverage_man_zone",
    "team_coverage_type", "separation_at_pass_forward", "cushion", "target"
]
for col in db_cols:
    non_null = db[col].notna().sum()
    pct = non_null / len(db) * 100
    print(f"  {col}: {non_null:,} non-null ({pct:.1f}%)")

# How many DBs have coverage_assignment or targets?
db_cov = db[db["coverage_assignment"].notna()].copy()
print(f"DB snaps with coverage_assignment: {len(db_cov):,}, unique DBs: {db_cov['nfl_id'].nunique()}")
db_cov_snap_counts = db_cov.groupby(["nfl_position", "nfl_id"]).size().reset_index(name="cov_snaps")
for t in [20, 50, 100, 200]:
    qual = db_cov_snap_counts[db_cov_snap_counts["cov_snaps"] >= t]
    print(f"  Threshold >= {t:3d} coverage snaps: N = {len(qual)} players (CB={len(qual[qual['nfl_position']=='CB'])}, S={len(qual[qual['nfl_position'].isin(['FS', 'SS'])])})")

# Look at separation_at_pass_forward for DBs
print(f"DB snaps with separation_at_pass_forward not null: {db['separation_at_pass_forward'].notna().sum()}")

print("\n=== 3. WIDE RECEIVER OUTCOMES ===")
wr = rookie_reg[rookie_reg["nfl_position"] == "WR"].copy()
print(f"Total rookie regular-season WR snaps: {len(wr):,}, unique players: {wr['nfl_id'].nunique()}")
wr_cols = [
    "route_ran", "separation_at_pass_forward", "cushion", "target", "rec_yards",
    "yards_after_catch", "expected_yards_after_catch"
]
for col in wr_cols:
    non_null = wr[col].notna().sum()
    pct = non_null / len(wr) * 100
    print(f"  {col}: {non_null:,} non-null ({pct:.1f}%)")

wr_routes = wr[wr["route_ran"].notna()].copy()
wr_route_counts = wr_routes.groupby("nfl_id").size().reset_index(name="routes")
for t in [20, 50, 100, 200]:
    print(f"  WRs with >= {t:3d} routes ran: N = {(wr_route_counts['routes'] >= t).sum()}")

wr_targets = wr[wr["target"] == True].copy()
wr_target_counts = wr_targets.groupby("nfl_id").size().reset_index(name="targets")
for t in [10, 20, 30, 50]:
    print(f"  WRs with >= {t:3d} targets: N = {(wr_target_counts['targets'] >= t).sum()}")

print("\n=== 4. DEFENSIVE LINE / EDGE OUTCOMES ===")
dl = rookie_reg[rookie_reg["nfl_position"].isin(["DE", "OLB", "DT", "NT"])].copy()
print(f"Total rookie regular-season DL/EDGE snaps: {len(dl):,}, unique players: {dl['nfl_id'].nunique()}")
dl_cols = [
    "pressure_allowed", "unblocked_pressure", "player_get_off", "time_to_pressure",
    "sack", "quick_pressure", "time_to_qb_hurry", "caused_forced_fumble"
]
for col in dl_cols:
    non_null = dl[col].notna().sum()
    pct = non_null / len(dl) * 100
    print(f"  {col}: {non_null:,} non-null ({pct:.1f}%)")

# Pass rush snaps (unblocked_pressure not null)
dl_rush = dl[dl["unblocked_pressure"].notna()].copy()
print(f"\nDL confirmed pass rush snaps: {len(dl_rush):,}")
dl_player_snaps = dl_rush.groupby(["nfl_position", "nfl_id"]).agg(
    rush_snaps=("unblocked_pressure", "count"),
    quick_pressures=("quick_pressure", "sum"),
    sacks=("sack", "sum"),
    get_off_count=("player_get_off", "count")
).reset_index()

for t in [20, 50, 100, 200]:
    qual = dl_player_snaps[dl_player_snaps["rush_snaps"] >= t]
    print(f"  Threshold >= {t:3d} rush snaps: N = {len(qual)} (DE/OLB={len(qual[qual['nfl_position'].isin(['DE', 'OLB'])])}, DT/NT={len(qual[qual['nfl_position'].isin(['DT', 'NT'])])})")
