import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

players = pd.read_csv("data/players.csv")
cr = pd.read_csv("data/combine_results.csv")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

# Harmonize Combine results
p_cr = players.merge(cr, on=["nfl_id", "draft_year"], how="left")

# Harmonize player_play with games for rookie regular season
pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
pp_games = pp_games.merge(players[["nfl_id", "nfl_position", "draft_year"]], on="nfl_id", how="left")
pp_reg = pp_games[(pp_games["season_type"] == "REG") & (pp_games["season"] == pp_games["draft_year"])].copy()

print("="*60)
print("AUDITING CANDIDATE COHORTS & LINKAGES")
print("="*60)

# -------------------------------------------------------------
# CANDIDATE 1: EDGE RUN-THE-HOOP BEND -> QUICK PRESSURE RATE (<2.5s)
# -------------------------------------------------------------
print("\n--- CANDIDATE 1: EDGE RUN THE HOOP BEND ---")
# EDGE definition: DE or OLB (or DE/DT based on combine_position == DL & edge roles)
edge_nfl_ids = p_cr[p_cr["nfl_position"].isin(["DE", "OLB"])]["nfl_id"].unique()
# Hoop drill tracking
hoop_ct = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(edge_nfl_ids))]
hoop_ids = hoop_ct["nfl_id"].unique()

# Regular season rush plays
edge_pp = pp_reg[pp_reg["nfl_id"].isin(edge_nfl_ids) & pp_reg["unblocked_pressure"].notna()].copy()
edge_rush_counts = edge_pp.groupby("nfl_id").agg(
    rushes=("unblocked_pressure", "count"),
    quick_pressures=("quick_pressure", "sum"),
    sacks=("sack", "sum")
).reset_index()

cand1_df = p_cr[p_cr["nfl_id"].isin(edge_nfl_ids)].merge(edge_rush_counts, on="nfl_id", how="inner")
cand1_df["in_hoop"] = cand1_df["nfl_id"].isin(hoop_ids)
cand1_df["has_10yd"] = cand1_df["ten_yd_split"].notna() & (cand1_df["ten_yd_split"] != "NA")

print(f"Total EDGE prospects: {len(edge_nfl_ids)}")
print(f"EDGE prospects in Run the Hoop: {len(hoop_ids)}")
print(f"EDGE prospects with rookie reg-season rush snaps: {len(edge_rush_counts)}")
print(f"EDGE with Hoop + Rushes >= 20: {len(cand1_df[cand1_df['in_hoop'] & (cand1_df['rushes'] >= 20)])}")
print(f"EDGE with Hoop + Rushes >= 20 + 10yd split (Complete Case): {len(cand1_df[cand1_df['in_hoop'] & (cand1_df['rushes'] >= 20) & cand1_df['has_10yd']])}")
print(f"Complete case sample by draft year: {cand1_df[cand1_df['in_hoop'] & (cand1_df['rushes'] >= 20) & cand1_df['has_10yd']]['draft_year'].value_counts().to_dict()}")

# -------------------------------------------------------------
# CANDIDATE 2: DL/EDGE PASS RUSH DRILL GET-OFF & BURST -> NFL GET-OFF & PRESSURE
# -------------------------------------------------------------
print("\n--- CANDIDATE 2: DL/EDGE PASS RUSH DRILL & GET-OFF ---")
pr_drill_ct = ct[(ct["drill_name"] == "PASS_RUSH_DRILL") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(edge_nfl_ids))]
pr_drill_ids = pr_drill_ct["nfl_id"].unique()
# Also check player_get_off in NFL
edge_getoff = edge_pp[edge_pp["player_get_off"].notna()].groupby("nfl_id")["player_get_off"].agg(["count", "mean"]).reset_index()

cand2_df = p_cr[p_cr["nfl_id"].isin(edge_nfl_ids)].merge(edge_getoff, on="nfl_id", how="inner")
cand2_df["in_pr_drill"] = cand2_df["nfl_id"].isin(pr_drill_ids)
print(f"EDGE in PASS_RUSH_DRILL: {len(pr_drill_ids)}")
print(f"EDGE with >= 2 attempts in PASS_RUSH_DRILL: {(pr_drill_ct.groupby('nfl_id')['attempt'].nunique() >= 2).sum()}")
print(f"EDGE with NFL get-off (>= 20 snaps): {len(cand2_df[cand2_df['count'] >= 20])}")
print(f"Overlap: PASS_RUSH_DRILL + NFL get-off >= 20 snaps: {len(cand2_df[cand2_df['in_pr_drill'] & (cand2_df['count'] >= 20)])}")

# -------------------------------------------------------------
# CANDIDATE 3: OFFENSIVE LINE PASS PROTECTION MECHANICS -> PRESSURE ALLOWED
# -------------------------------------------------------------
print("\n--- CANDIDATE 3: OL PASS PROTECTION KICK-SLIDE / MIRROR -> PRESSURE ALLOWED ---")
ol_nfl_ids = p_cr[p_cr["nfl_position"].isin(["T", "G", "C"])]["nfl_id"].unique()
# Drills: PASS_RUSH_DROP (kick slide rep) and PASS_PRO_MIRROR_DRILL
drop_ct = ct[(ct["drill_name"] == "PASS_RUSH_DROP") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(ol_nfl_ids))]
mirror_ct = ct[(ct["drill_name"].str.contains("PASS_PRO", na=False)) & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(ol_nfl_ids))]
drop_ids = drop_ct["nfl_id"].unique()
mirror_ids = mirror_ct["nfl_id"].unique()

# NFL pass protection snaps
ol_pp = pp_reg[pp_reg["nfl_id"].isin(ol_nfl_ids) & pp_reg["pressure_allowed"].notna()].copy()
ol_pass_counts = ol_pp.groupby("nfl_id").agg(
    pass_snaps=("pressure_allowed", "count"),
    pressures_allowed=("pressure_allowed", "sum"),
    sacks_allowed=("sack_allowed", "sum"),
    mean_peak_pressure_prob=("peak_pressure_probability_allowed", "mean")
).reset_index()

cand3_df = p_cr[p_cr["nfl_id"].isin(ol_nfl_ids)].merge(ol_pass_counts, on="nfl_id", how="inner")
cand3_df["in_drop"] = cand3_df["nfl_id"].isin(drop_ids)
cand3_df["in_mirror"] = cand3_df["nfl_id"].isin(mirror_ids)
cand3_df["has_10yd"] = cand3_df["ten_yd_split"].notna() & (cand3_df["ten_yd_split"] != "NA")

print(f"Total OL prospects: {len(ol_nfl_ids)}")
print(f"OL in PASS_RUSH_DROP: {len(drop_ids)} (retest 2+ reps: {(drop_ct.groupby('nfl_id')['attempt'].nunique() >= 2).sum()})")
print(f"OL in PASS_PRO_MIRROR: {len(mirror_ids)}")
print(f"OL with rookie pass snaps >= 50: {len(cand3_df[cand3_df['pass_snaps'] >= 50])} (Tackles: {len(cand3_df[(cand3_df['pass_snaps'] >= 50) & (cand3_df['nfl_position']=='T')])})")
print(f"OL Overlap: PASS_RUSH_DROP + pass snaps >= 50: {len(cand3_df[cand3_df['in_drop'] & (cand3_df['pass_snaps'] >= 50)])}")
print(f"OL Overlap: PASS_RUSH_DROP + pass snaps >= 50 + 10yd split: {len(cand3_df[cand3_df['in_drop'] & (cand3_df['pass_snaps'] >= 50) & cand3_df['has_10yd']])}")

# -------------------------------------------------------------
# CANDIDATE 4: DEFENSIVE BACK BREAK & TRANSITION -> NFL COVERAGE OUTCOMES
# -------------------------------------------------------------
print("\n--- CANDIDATE 4: DB BACKPEDAL & TRANSITION MECHANICS ---")
db_nfl_ids = p_cr[p_cr["nfl_position"].isin(["CB", "FS", "SS", "DB"])]["nfl_id"].unique()
trans_ct = ct[(ct["drill_name"] == "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(db_nfl_ids))]
trans_ids = trans_ct["nfl_id"].unique()

# NFL coverage snaps (coverage_assignment not null)
db_pp = pp_reg[pp_reg["nfl_id"].isin(db_nfl_ids) & pp_reg["coverage_assignment"].notna()].copy()
db_cov_counts = db_pp.groupby("nfl_id").agg(
    cov_snaps=("coverage_assignment", "count"),
    cushion_snaps=("cushion", "count"),
    mean_cushion=("cushion", "mean")
).reset_index()

cand4_df = p_cr[p_cr["nfl_id"].isin(db_nfl_ids)].merge(db_cov_counts, on="nfl_id", how="inner")
cand4_df["in_trans"] = cand4_df["nfl_id"].isin(trans_ids)

print(f"Total DB prospects: {len(db_nfl_ids)}")
print(f"DB in BACK_PEDAL_TRANSITION: {len(trans_ids)} (retest 2+ reps: {(trans_ct.groupby('nfl_id')['attempt'].nunique() >= 2).sum()})")
print(f"DB with coverage snaps >= 50: {len(cand4_df[cand4_df['cov_snaps'] >= 50])}")
print(f"DB Overlap: Drill + Coverage Snaps >= 50: {len(cand4_df[cand4_df['in_trans'] & (cand4_df['cov_snaps'] >= 50)])}")
print(f"CRITICAL CONSTRAINT: DB target=True count is 0 in player_play.csv. Separation_at_pass_forward is 0 in player_play.csv.")

# -------------------------------------------------------------
# CANDIDATE 5: WR ROUTE BRAKING & SHARPNESS -> NFL SEPARATION ON CUTTING ROUTES
# -------------------------------------------------------------
print("\n--- CANDIDATE 5: WR ROUTE BRAKING / BURST -> NFL SEPARATION ---")
wr_nfl_ids = p_cr[p_cr["nfl_position"] == "WR"]["nfl_id"].unique()
gauntlet_ct = ct[(ct["drill_name"] == "GAUNTLET_DRILL") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(wr_nfl_ids))]
routes_ct = ct[(ct["drill_name"].isin(["SLANT_ROUTE_LEFT", "CURL_ROUTE_RIGHT", "DAGGER_ROUTE_LEFT", "COMEBACK_ROUTE_RIGHT"])) & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(wr_nfl_ids))]

wr_pp = pp_reg[pp_reg["nfl_id"].isin(wr_nfl_ids) & pp_reg["route_ran"].notna()].copy()
wr_sep = wr_pp[wr_pp["separation_at_pass_forward"].notna()].groupby("nfl_id").agg(
    routes=("route_ran", "count"),
    mean_sep=("separation_at_pass_forward", "mean"),
    cutting_routes=("route_ran", lambda x: x.isin(["SLANT", "OUT", "IN", "CORNER", "HITCH"]).sum())
).reset_index()

cand5_df = p_cr[p_cr["nfl_id"].isin(wr_nfl_ids)].merge(wr_sep, on="nfl_id", how="inner")
cand5_df["has_10yd"] = cand5_df["ten_yd_split"].notna() & (cand5_df["ten_yd_split"] != "NA")

print(f"Total WR prospects: {len(wr_nfl_ids)}")
print(f"WR in Gauntlet: {gauntlet_ct['nfl_id'].nunique()}")
print(f"WR with separation >= 50 routes: {len(cand5_df[cand5_df['routes'] >= 50])}")
print(f"WR with separation >= 50 routes + 10yd split: {len(cand5_df[(cand5_df['routes'] >= 50) & cand5_df['has_10yd']])}")

# -------------------------------------------------------------
# CANDIDATE 6: UNIVERSAL CHANGE-OF-DIRECTION DEFICIT (STOPWATCH VS SENSOR)
# -------------------------------------------------------------
print("\n--- CANDIDATE 6: SENSOR-DERIVED ACCELERATION PROFILE & COD DEFICIT ---")
# 40-yd dash tracking vs stopwatch
dash_ct = ct[(ct["drill_name"] == "FORTY_YARD_DASH") & (ct["entity_type"] == "PLAYER")]
dash_ids = dash_ct["nfl_id"].unique()
print(f"Total prospects with 40-yard dash tracking: {len(dash_ids)}")
# How many have 2 attempts?
reps_40 = dash_ct.groupby("nfl_id")["attempt"].nunique()
print(f"Prospects with 2 attempts in 40 tracking: {(reps_40 >= 2).sum()}")
# Rookie reg snaps across ALL positions >= 50:
all_snaps = pp_reg.groupby("nfl_id").size().reset_index(name="snaps")
cand6_df = p_cr[p_cr["nfl_id"].isin(dash_ids)].merge(all_snaps, on="nfl_id", how="inner")
print(f"Total prospects with 40 tracking + >= 50 NFL rookie snaps: {len(cand6_df[cand6_df['snaps'] >= 50])}")
print(f"Breakdown by position: {cand6_df[cand6_df['snaps'] >= 50]['nfl_position'].value_counts().to_dict()}")

