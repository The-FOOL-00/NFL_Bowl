import pandas as pd
import numpy as np

print("=== 1. PLAYERS SUMMARY ===")
players = pd.read_csv("data/players.csv")
print(f"Total players: {len(players)}")
print("\nRoster / NFL Position distribution:")
print(players["nfl_position"].value_counts())

print("\nDraft year distribution:")
print(players["draft_year"].value_counts().sort_index())

print("\nDraft round distribution:")
print(players["draft_round"].value_counts(dropna=False).sort_index())

print("\n=== 2. COMBINE RESULTS COVERAGE ===")
cr = pd.read_csv("data/combine_results.csv")
merged_cr = players.merge(cr, on=["nfl_id", "draft_year"], how="left")
cols_to_check = ["forty", "ten_yd_split", "three_cone", "short_shuttle", "vertical", "broad_jump", "bench_reps"]
print("Missingness rate by test (% missing):")
for col in cols_to_check:
    if col in merged_cr.columns:
        valid = merged_cr[col].dropna()
        valid = valid[valid != "NA"]
        valid_count = len(valid)
        missing_pct = (len(merged_cr) - valid_count) / len(merged_cr) * 100
        print(f"  {col}: {valid_count} present ({missing_pct:.1f}% missing)")

print("\nMissingness by position group for 10-split, 3-cone, and short shuttle:")
for pos, df_pos in merged_cr.groupby("combine_position"):
    n = len(df_pos)
    v_10 = (df_pos["ten_yd_split"].notna() & (df_pos["ten_yd_split"] != "NA")).sum()
    v_3c = (df_pos["three_cone"].notna() & (df_pos["three_cone"] != "NA")).sum()
    v_ss = (df_pos["short_shuttle"].notna() & (df_pos["short_shuttle"] != "NA")).sum()
    print(f"  {pos} (N={n}): 10-yd={v_10/n*100:.1f}% ({v_10}/{n}), 3-cone={v_3c/n*100:.1f}% ({v_3c}/{n}), shuttle={v_ss/n*100:.1f}% ({v_ss}/{n})")

print("\n=== 3. COMBINE TRACKING DRILLS AND REPEAT ATTEMPTS ===")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
ct_players = ct[ct["entity_type"] == "PLAYER"].copy()
print(f"Total combine tracking frames: {len(ct):,}")
print(f"Unique players in combine tracking: {ct_players['nfl_id'].nunique()}")

# Merge with player position
ct_p = ct_players.drop_duplicates(subset=["nfl_id", "drill_name", "attempt"]).merge(
    merged_cr[["nfl_id", "combine_position", "nfl_position", "draft_year"]], on="nfl_id", how="left"
)

print("\nTop drills by player count and repeat attempt counts by Combine Position:")
drill_stats = ct_p.groupby(["combine_position", "drill_name"]).agg(
    unique_players=("nfl_id", "nunique"),
    total_reps=("attempt", "count"),
    max_attempt=("attempt", "max")
).reset_index()

for pos in sorted(ct_p["combine_position"].dropna().unique()):
    print(f"\n--- Position: {pos} ---")
    sub = drill_stats[drill_stats["combine_position"] == pos].sort_values("unique_players", ascending=False)
    print(sub.head(10).to_string(index=False))

# Check repeat attempts per player for key drills
print("\nRepeat attempts breakdown by drill (for drills with >= 20 players):")
reps_per_player = ct_p.groupby(["drill_name", "nfl_id"])["attempt"].count().reset_index()
rep_summary = reps_per_player.groupby("drill_name").agg(
    players_total=("nfl_id", "count"),
    players_with_1=("attempt", lambda x: (x == 1).sum()),
    players_with_2plus=("attempt", lambda x: (x >= 2).sum()),
    players_with_3plus=("attempt", lambda x: (x >= 3).sum())
).sort_values("players_total", ascending=False)
print(rep_summary[rep_summary["players_total"] >= 20].head(25).to_string())

print("\n=== 4. PLAYER_PLAY CSV SCHEMA & OUTCOMES ===")
pp_sample = pd.read_csv("data/player_play.csv", nrows=10)
print("Player-play columns:")
print(list(pp_sample.columns))

print("\n=== 5. IN-GAME ROOKIE REGULAR-SEASON SNAPS PER PLAYER ===")
games = pd.read_csv("data/games.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)
pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_games = pp_games.merge(merged_cr[["nfl_id", "combine_position", "nfl_position", "draft_year"]], on="nfl_id", how="left")

# Rookie regular season filter
rookie_reg = pp_games[(pp_games["season_type"] == "REG") & (pp_games["season"] == pp_games["draft_year"])].copy()

print(f"Total rookie reg-season player-play records: {len(rookie_reg):,}")
print(f"Unique rookie players with reg-season snaps: {rookie_reg['nfl_id'].nunique()} / {len(players)}")

print("\nRookie reg-season snap counts per player by combine_position:")
snap_counts = rookie_reg.groupby(["combine_position", "nfl_id"]).size().reset_index(name="snaps")
for pos, df_pos in snap_counts.groupby("combine_position"):
    print(f"  {pos}: Total={len(df_pos)}, >=20 snaps={(df_pos['snaps'] >= 20).sum()}, >=50 snaps={(df_pos['snaps'] >= 50).sum()}, >=100 snaps={(df_pos['snaps'] >= 100).sum()}, >=200 snaps={(df_pos['snaps'] >= 200).sum()}, median snaps={df_pos['snaps'].median():.0f}")

print("\nBy NFL Position (detailed):")
snap_counts_nfl = rookie_reg.groupby(["nfl_position", "nfl_id"]).size().reset_index(name="snaps")
for pos in sorted(snap_counts_nfl["nfl_position"].unique()):
    df_pos = snap_counts_nfl[snap_counts_nfl["nfl_position"] == pos]
    print(f"  {pos} (N={len(df_pos)}): >=20 snaps={(df_pos['snaps'] >= 20).sum()}, >=50 snaps={(df_pos['snaps'] >= 50).sum()}, >=100 snaps={(df_pos['snaps'] >= 100).sum()}, median snaps={df_pos['snaps'].median():.0f}")
