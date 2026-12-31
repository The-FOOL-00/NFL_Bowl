import pandas as pd
import numpy as np

players = pd.read_csv('data/players.csv')
cr = pd.read_csv('data/combine_results.csv')
ct = pd.read_csv('data/combine_tracking.csv', low_memory=False)
games = pd.read_csv('data/games.csv')
pp = pd.read_csv('data/player_play.csv', low_memory=False)

pp_games = pp.merge(games[['game_id', 'season', 'season_type']], on='game_id', how='left')
pp_games = pp_games.merge(players[['nfl_id', 'draft_year']], on='nfl_id', how='left')
pp_reg = pp_games[(pp_games['season_type'] == 'REG') & (pp_games['season'] == pp_games['draft_year'])].copy()

print('=== CANDIDATE FEASIBILITY CENSUS ===')

# Cand 1: EDGE Hoop -> Quick Pressure Rate (<2.5s)
edge_ids = cr[cr['combine_position'] == 'DL'].merge(players[players['nfl_position'].isin(['DE', 'OLB'])], on='nfl_id')['nfl_id'].unique()
hoop_ct = ct[(ct['drill_name'] == 'RUN_THE_HOOP_DRILL') & (ct['entity_type'] == 'PLAYER') & (ct['nfl_id'].isin(edge_ids))]
edge_pp = pp_reg[pp_reg['nfl_id'].isin(edge_ids) & pp_reg['pass_result'].notna() & (pp_reg['play_nullified_by_penalty'] != 'Y')]
edge_opps = edge_pp[edge_pp['coverage_assignment'].isna() | (edge_pp['coverage_assignment'] == 'NO_ASSIGNMENT')]
p_opps = edge_opps.groupby('nfl_id').size()
c1_prospects = p_opps[p_opps >= 20].index
c1_in_hoop = [p for p in c1_prospects if p in hoop_ct['nfl_id'].unique()]
c1_comp = cr[cr['nfl_id'].isin(c1_in_hoop) & cr['ten_yd_split'].notna()]['nfl_id'].unique()
print(f"Cand 1 (EDGE Hoop): Total={len(edge_ids)}, In Hoop={hoop_ct['nfl_id'].nunique()}, Opps>=20={len(c1_in_hoop)}, Complete={len(c1_comp)}")

# Cand 2: Shuttle / 40 Burst -> Game Movement Transfer
shuttle_ct = ct[(ct['drill_name'] == 'SHORT_SHUTTLE') & (ct['entity_type'] == 'PLAYER')]
shuttle_ids = shuttle_ct['nfl_id'].unique()
all_p_reg = pp_reg.groupby('nfl_id').size()
shuttle_qual = [p for p in shuttle_ids if all_p_reg.get(p, 0) >= 50]
print(f"Cand 2 (Shuttle Movement Transfer): In Shuttle={len(shuttle_ids)}, Qualifiers >=50 snaps={len(shuttle_qual)}")

# Cand 3: DL First-Step / Pass Rush Drill -> Get-Off & Pressure
dl_ids = cr[cr['combine_position'] == 'DL']['nfl_id'].unique()
pr_ct = ct[(ct['drill_name'] == 'PASS_RUSH_DRILL') & (ct['entity_type'] == 'PLAYER') & (ct['nfl_id'].isin(dl_ids))]
dl_getoff = pp_reg[pp_reg['nfl_id'].isin(dl_ids) & pp_reg['player_get_off'].notna()].groupby('nfl_id').size()
c3_qual = [p for p in pr_ct['nfl_id'].unique() if dl_getoff.get(p, 0) >= 20]
print(f"Cand 3 (DL First-Step): In PR Drill={pr_ct['nfl_id'].nunique()}, Qualifiers >=20 get-offs={len(c3_qual)}")

# Cand 4: WR Route Break Acceleration -> Separation on Cutting Routes
wr_ids = cr[cr['combine_position'] == 'WR']['nfl_id'].unique()
route_ct = ct[ct['drill_name'].isin(['DAGGER_ROUTE_LEFT', 'CURL_ROUTE_RIGHT', 'SLANT_ROUTE_LEFT']) & (ct['entity_type'] == 'PLAYER') & (ct['nfl_id'].isin(wr_ids))]
wr_sep = pp_reg[pp_reg['nfl_id'].isin(wr_ids) & pp_reg['separation_at_pass_forward'].notna()].groupby('nfl_id').size()
c4_qual = [p for p in route_ct['nfl_id'].unique() if wr_sep.get(p, 0) >= 20]
print(f"Cand 4 (WR Route Break): In Route Drills={route_ct['nfl_id'].nunique()}, Qualifiers >=20 sep={len(c4_qual)}")

# Cand 5: DB Transition Latency -> Coverage EPA / Targets Allowed
db_ids = cr[cr['combine_position'] == 'DB']['nfl_id'].unique()
db_ct = ct[(ct['drill_name'] == 'BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION') & (ct['entity_type'] == 'PLAYER') & (ct['nfl_id'].isin(db_ids))]
db_cov = pp_reg[pp_reg['nfl_id'].isin(db_ids) & pp_reg['coverage_assignment'].notna()].groupby('nfl_id').size()
c5_qual = [p for p in db_ct['nfl_id'].unique() if db_cov.get(p, 0) >= 50]
print(f"Cand 5 (DB Transition): In Drill={db_ct['nfl_id'].nunique()}, Qualifiers >=50 cov snaps={len(c5_qual)}")

# Cand 6: OL Kick-Slide -> Pressure Allowed
ol_ids = cr[cr['combine_position'] == 'OL']['nfl_id'].unique()
ol_ct = ct[(ct['drill_name'] == 'PASS_RUSH_DROP') & (ct['entity_type'] == 'PLAYER') & (ct['nfl_id'].isin(ol_ids))]
ol_pass = pp_reg[pp_reg['nfl_id'].isin(ol_ids) & pp_reg['pressure_allowed'].notna()].groupby('nfl_id').size()
c6_qual = [p for p in ol_ct['nfl_id'].unique() if ol_pass.get(p, 0) >= 50]
print(f"Cand 6 (OL Kick-Slide): In Pass Rush Drop={ol_ct['nfl_id'].nunique()}, Qualifiers >=50 pass snaps={len(c6_qual)}")

# Cand 7: RB Cuts / Burst -> Rushing Performance
rb_ids = players[players['nfl_position'] == 'RB']['nfl_id'].unique()
print(f"Cand 7 (RB Cuts/Burst): Total RB prospects={len(rb_ids)}")

# Cand 8: TE Route Braking / Seam Acceleration -> Contested Catch / Separation
te_ids = cr[cr['combine_position'] == 'TE']['nfl_id'].unique()
te_ct = ct[ct['drill_name'].isin(['FLAT_ROUTE_LEFT', 'HOOK_ROUTE_RIGHT', 'WHEEL_ROUTE_LEFT', 'IN_ROUTE_LEFT']) & (ct['entity_type'] == 'PLAYER') & (ct['nfl_id'].isin(te_ids))]
te_targets = pp_reg[pp_reg['nfl_id'].isin(te_ids) & (pp_reg['target'] == True)].groupby('nfl_id').size()
c8_qual = [p for p in te_ct['nfl_id'].unique() if te_targets.get(p, 0) >= 15]
print(f"Cand 8 (TE Route Acceleration): In TE Routes={te_ct['nfl_id'].nunique()}, Qualifiers >=15 targets={len(c8_qual)}")
