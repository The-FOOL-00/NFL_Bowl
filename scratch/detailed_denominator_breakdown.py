import pandas as pd
import numpy as np

# Load datasets
players = pd.read_csv('data/players.csv')
combine = pd.read_csv('data/combine_results.csv')
pp = pd.read_csv('data/player_play.csv', low_memory=False)
games = pd.read_csv('data/games.csv')
hoop = pd.read_csv('data/dl_hoop_kinematics.csv')

target_ids = [
    55942, 57140, 57160, 57136, 57142, 58362, 55947, 56078, 58283, 55877,
    55989, 57265, 57177, 58282, 57215, 58329, 57436, 57342, 57289, 55995,
    58344, 55991, 57356, 57334, 55905, 58381, 58330, 56026, 56038
]

# Merge metadata
pp_games = pp.merge(games[['game_id', 'season', 'season_type', 'week']], on='game_id', how='left')
pp_cohort = pp_games[pp_games['nfl_id'].isin(target_ids)].merge(
    players[['nfl_id', 'display_name', 'draft_year', 'nfl_position', 'draft_overall_pick']],
    on='nfl_id',
    how='left'
)

# Rookie regular season filter
rookie_reg = pp_cohort[(pp_cohort['season'] == pp_cohort['draft_year']) & (pp_cohort['season_type'] == 'REG')].copy()

# Base pass plays (not nullified by penalty)
pass_base = rookie_reg[rookie_reg['pass_result'].notna() & (rookie_reg['play_nullified_by_penalty'] != 'Y')].copy()

# Filter definitions
# 1. Candidate 1: Unfiltered pass plays
cand1_mask = pd.Series(True, index=pass_base.index)

# 2. Candidate 2A: Exclude explicit coverage drops only
# Explicit coverage drop: coverage_assignment is not null AND != 'NO_ASSIGNMENT'
cand2a_drop_mask = pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT')
cand2a_mask = ~cand2a_drop_mask

# 3. Candidate 2B (Logged code): Exclude explicit coverage drops OR blitzing == False
cand2b_drop_mask = (pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT')) | (pass_base['blitzing'] == False)
cand2b_mask = ~cand2b_drop_mask

# Solely blitzing == False drop mask:
solely_blitz_false_mask = (pass_base['blitzing'] == False) & ~(pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT'))

# 4. Candidate 3: Strict blitzing == True
cand3_mask = pass_base['blitzing'] == True

# 5. Candidate 4: Tracked get-off
cand4_mask = pass_base['player_get_off'].notna()

print("================================================================================")
print("TOTAL COUNTS ACROSS ENTIRE 29-PLAYER COHORT:")
print("================================================================================")
print(f"Total pass plays: {len(pass_base)}")
print(f"Cand 1 (All Pass Plays):            Opps = {cand1_mask.sum():4d} | QP = {(pass_base.loc[cand1_mask, 'quick_pressure'] == 1.0).sum():3d}")
print(f"Cand 2A (Excl. Explicit Cov Drops): Opps = {cand2a_mask.sum():4d} | QP = {(pass_base.loc[cand2a_mask, 'quick_pressure'] == 1.0).sum():3d} | Excluded = {(~cand2a_mask).sum():3d} (QP Excl = {(pass_base.loc[~cand2a_mask, 'quick_pressure'] == 1.0).sum():2d})")
print(f"Cand 2B (Logged Cov Drops | Blitz=F): Opps = {cand2b_mask.sum():4d} | QP = {(pass_base.loc[cand2b_mask, 'quick_pressure'] == 1.0).sum():3d} | Excluded = {(~cand2b_mask).sum():3d} (QP Excl = {(pass_base.loc[~cand2b_mask, 'quick_pressure'] == 1.0).sum():2d})")
print(f"Cand 3 (Strict Blitzing == True):   Opps = {cand3_mask.sum():4d} | QP = {(pass_base.loc[cand3_mask, 'quick_pressure'] == 1.0).sum():3d} | Excluded = {(~cand3_mask).sum():3d} (QP Excl = {(pass_base.loc[~cand3_mask, 'quick_pressure'] == 1.0).sum():2d})")
print(f"Cand 4 (player_get_off.notna()):    Opps = {cand4_mask.sum():4d} | QP = {(pass_base.loc[cand4_mask, 'quick_pressure'] == 1.0).sum():3d} | Excluded = {(~cand4_mask).sum():3d} (QP Excl = {(pass_base.loc[~cand4_mask, 'quick_pressure'] == 1.0).sum():2d})")
print(f"Rows excluded SOLELY by blitzing==False: {solely_blitz_false_mask.sum()} | QP on these rows = {(pass_base.loc[solely_blitz_false_mask, 'quick_pressure'] == 1.0).sum()}")

print("\n================================================================================")
print("BREAKDOWN BY DRAFT YEAR:")
print("================================================================================")
for dy in [2023, 2024, 2025]:
    sub = pass_base[pass_base['draft_year'] == dy]
    sub_c1 = sub
    sub_c2a = sub[cand2a_mask.loc[sub.index]]
    sub_c2b = sub[cand2b_mask.loc[sub.index]]
    sub_sole_bf = sub[solely_blitz_false_mask.loc[sub.index]]
    print(f"Draft Year {dy}:")
    print(f"  Total Pass Plays: {len(sub)}")
    print(f"  Cand 2A Opps: {len(sub_c2a)} (Excl {len(sub) - len(sub_c2a)}, QP={ (sub_c2a['quick_pressure']==1.0).sum() })")
    print(f"  Cand 2B Opps: {len(sub_c2b)} (Excl {len(sub) - len(sub_c2b)}, QP={ (sub_c2b['quick_pressure']==1.0).sum() })")
    print(f"  Solely blitz==False excl: {len(sub_sole_bf)} (QP = {(sub_sole_bf['quick_pressure']==1.0).sum()})")

print("\n================================================================================")
print("PLAYER-BY-PLAYER DETAILED BREAKDOWN (29 Athletes):")
print("================================================================================")
player_rows = []
for nid in target_ids:
    sub = pass_base[pass_base['nfl_id'] == nid]
    name = sub['display_name'].iloc[0]
    dy = sub['draft_year'].iloc[0]
    pos = sub['nfl_position'].iloc[0]
    
    tot_pass = len(sub)
    c2a_opps = cand2a_mask.loc[sub.index].sum()
    c2b_opps = cand2b_mask.loc[sub.index].sum()
    sole_bf = solely_blitz_false_mask.loc[sub.index].sum()
    cov_drops = cand2a_drop_mask.loc[sub.index].sum()
    
    qp_tot = (sub['quick_pressure'] == 1.0).sum()
    qp_c2a = (sub.loc[cand2a_mask.loc[sub.index], 'quick_pressure'] == 1.0).sum()
    qp_c2b = (sub.loc[cand2b_mask.loc[sub.index], 'quick_pressure'] == 1.0).sum()
    
    player_rows.append({
        'nfl_id': nid,
        'name': name,
        'draft_year': dy,
        'pos': pos,
        'pass_plays': tot_pass,
        'cov_drops': cov_drops,
        'sole_blitz_false': sole_bf,
        'cand2a_opps': c2a_opps,
        'cand2b_opps': c2b_opps,
        'qp_tot': qp_tot,
        'qp_c2a': qp_c2a,
        'qp_c2b': qp_c2b
    })

df_players = pd.DataFrame(player_rows)
print(df_players.to_string(index=False))
