import pandas as pd
import numpy as np

players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
hoop_kin = pd.read_csv("data/dl_hoop_kinematics.csv")
full_dataset = pd.read_csv("data/pass_rusher_full_dataset.csv")

print("=== 1. PLAYERS & COMBINE POPULATION ===")
print(f"Total players in players.csv: {len(players)}")
dl_positions = ["DE", "DT", "NT", "OLB"]
dl_players = players[players["nfl_position"].isin(dl_positions)].copy()
print(f"Total DL/EDGE players in players.csv: {len(dl_players)}")
print(f"  EDGE (DE, OLB): {dl_players['nfl_position'].isin(['DE', 'OLB']).sum()}")
print(f"  INTERIOR (DT, NT): {dl_players['nfl_position'].isin(['DT', 'NT']).sum()}")

print("\n=== 2. HOOP DRILL POPULATION ===")
hoop = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["entity_type"] == "PLAYER")].copy()
hoop_nfl_ids = set(hoop["nfl_id"])
print(f"Unique players in hoop drill: {len(hoop_nfl_ids)}")
hoop_dl = dl_players[dl_players["nfl_id"].isin(hoop_nfl_ids)].copy()
print(f"DL/EDGE players with hoop drill: {len(hoop_dl)}")
print(f"  EDGE with hoop: {hoop_dl['nfl_position'].isin(['DE', 'OLB']).sum()} (DE: {(hoop_dl['nfl_position']=='DE').sum()}, OLB: {(hoop_dl['nfl_position']=='OLB').sum()})")
print(f"  INTERIOR with hoop: {hoop_dl['nfl_position'].isin(['DT', 'NT']).sum()} (DT: {(hoop_dl['nfl_position']=='DT').sum()}, NT: {(hoop_dl['nfl_position']=='NT').sum()})")

print("\n=== 3. PHYSICAL TESTING AVAILABILITY (COMBINE RESULTS) ===")
hoop_dl_cr = hoop_dl.merge(combine, on="nfl_id", how="left")
print(f"With combine_weight: {hoop_dl_cr['combine_weight'].notna().sum()}")
print(f"With ten_yd_split: {hoop_dl_cr['ten_yd_split'].notna().sum()}")
print(f"With forty: {hoop_dl_cr['forty'].notna().sum()}")
print(f"With three_cone: {hoop_dl_cr['three_cone'].notna().sum()}")
print(f"With short_shuttle: {hoop_dl_cr['short_shuttle'].notna().sum()}")
print(f"With draft_overall_pick (drafted): {hoop_dl_cr['draft_overall_pick'].notna().sum()}")
print(f"Undrafted (UDFA): {hoop_dl_cr['draft_overall_pick'].isna().sum()}")

print("\n=== 4. NFL PERFORMANCE LINKAGE IN EXISTING PIPELINE ===")
print(f"Rows in pass_rusher_full_dataset.csv: {len(full_dataset)}")
print(f"Players with hoop kinematics in full_dataset: {full_dataset['hoop_mean_centripetal_accel'].notna().sum()}")
print("Position group in full_dataset:")
print(full_dataset["position_group"].value_counts(dropna=False))

print("\nFull dataset pass_rush_snaps >= 20 breakdown:")
q = full_dataset[full_dataset["pass_rush_snaps"] >= 20]
print(f"Total >= 20 snaps: {len(q)}")
print(f"  EDGE >= 20 snaps: {(q['position_group'] == 'EDGE').sum()}")
print(f"  INTERIOR >= 20 snaps: {(q['position_group'] == 'INTERIOR').sum()}")

q_valid = full_dataset[
    (full_dataset["pass_rush_snaps"] >= 20) &
    full_dataset["hoop_max_centripetal_accel"].notna()
]
print(f"\nTotal >= 20 snaps AND hoop kinematics: {len(q_valid)}")
print(f"  EDGE: {(q_valid['position_group'] == 'EDGE').sum()}")
print(f"  INTERIOR: {(q_valid['position_group'] == 'INTERIOR').sum()}")

print("\nNow checking players dropped for ten_yd_split_z missingness in Model 1:")
edge_m1 = q_valid[q_valid["position_group"] == "EDGE"].dropna(subset=["ten_yd_split", "hoop_max_centripetal_accel", "quick_pressure_rate"])
int_m2 = q_valid[q_valid["position_group"] == "INTERIOR"].dropna(subset=["ten_yd_split", "hoop_max_centripetal_accel", "quick_pressure_rate"])
print(f"  EDGE in Model 1 regression: {len(edge_m1)}")
print(f"  INTERIOR in Model 2 regression: {len(int_m2)}")

missing_ten_yd_edge = q_valid[(q_valid["position_group"] == "EDGE") & q_valid["ten_yd_split"].isna()]
print(f"EDGE dropped due to missing ten_yd_split: {len(missing_ten_yd_edge)}")
if not missing_ten_yd_edge.empty:
    print(missing_ten_yd_edge[["display_name", "draft_year", "pass_rush_snaps"]])
