import pandas as pd
import numpy as np

# Load raw source datasets
pp = pd.read_csv('data/player_play.csv', low_memory=False)
games = pd.read_csv('data/games.csv')
players = pd.read_csv('data/players.csv')
combine = pd.read_csv('data/combine_results.csv')
hoop = pd.read_csv('data/dl_hoop_kinematics.csv')
full_df = pd.read_csv('data/pass_rusher_full_dataset.csv')

# 1. Authoritative modeling cohort
edge_clean = full_df[
    (full_df['position_group'] == 'EDGE') &
    (full_df['pass_rush_opps'] >= 20) &
    full_df['ten_yd_split'].notna() &
    full_df['hoop_max_centripetal_accel'].notna()
].sort_values(['draft_year', 'pass_rush_opps'], ascending=[True, False]).copy()

target_ids = list(edge_clean['nfl_id'])
print(f"=== AUTHORITATIVE COHORT: {len(target_ids)} ATHLETES ===")

# 2. Trace play-by-play from raw data
pp_games = pp.merge(games[['game_id', 'season', 'season_type']], on='game_id', how='left')
pp_cohort = pp_games[pp_games['nfl_id'].isin(target_ids)].merge(
    players[['nfl_id', 'display_name', 'draft_year', 'nfl_position', 'draft_overall_pick']],
    on='nfl_id',
    how='left'
)

rookie_reg = pp_cohort[(pp_cohort['season'] == pp_cohort['draft_year']) & (pp_cohort['season_type'] == 'REG')].copy()
pass_base = rookie_reg[rookie_reg['pass_result'].notna() & (rookie_reg['play_nullified_by_penalty'] != 'Y')].copy()

cov_drop_mask = pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT')
solely_blitz_f_mask = (pass_base['blitzing'] == False) & ~cov_drop_mask
cand2a_opps_mask = ~cov_drop_mask
cand2b_opps_mask = ~(cov_drop_mask | (pass_base['blitzing'] == False))

# Aggregate player rows
player_rows = []
for nid in target_ids:
    sub = pass_base[pass_base['nfl_id'] == nid]
    name = sub['display_name'].iloc[0]
    dy = sub['draft_year'].iloc[0]
    pos = sub['nfl_position'].iloc[0]
    pick = sub['draft_overall_pick'].iloc[0]
    
    tot_pass = len(sub)
    c_drops = cov_drop_mask.loc[sub.index].sum()
    s_blitz_f = solely_blitz_f_mask.loc[sub.index].sum()
    c2a = cand2a_opps_mask.loc[sub.index].sum()
    c2b = cand2b_opps_mask.loc[sub.index].sum()
    
    qp_tot = (sub['quick_pressure'] == 1.0).sum()
    qp_c2a = (sub.loc[cand2a_opps_mask.loc[sub.index], 'quick_pressure'] == 1.0).sum()
    qp_c2b = (sub.loc[cand2b_opps_mask.loc[sub.index], 'quick_pressure'] == 1.0).sum()
    
    player_rows.append({
        'nfl_id': nid,
        'name': name,
        'draft_year': dy,
        'pos': pos,
        'pick': pick,
        'pass_plays': tot_pass,
        'cov_drops': c_drops,
        'sole_blitz_f': s_blitz_f,
        'cand2a_opps': c2a,
        'cand2b_opps': c2b,
        'qp_pass': qp_tot,
        'qp_c2a': qp_c2a,
        'qp_c2b': qp_c2b
    })

census = pd.DataFrame(player_rows)

print("\n--- PLAYER LEVEL CENSUS ---")
print(census.to_string(index=False))

print("\n--- AGGREGATE TOTALS ---")
tot_pass = census['pass_plays'].sum()
tot_drops = census['cov_drops'].sum()
tot_sole_bf = census['sole_blitz_f'].sum()
tot_c2a = census['cand2a_opps'].sum()
tot_c2b = census['cand2b_opps'].sum()
tot_qp = census['qp_c2a'].sum()

print(f"Total pass plays: {tot_pass}")
print(f"Total coverage drops: {tot_drops}")
print(f"Total solely blitz=False: {tot_sole_bf}")
print(f"Total Cand 2A opportunities: {tot_c2a}")
print(f"Total Cand 2B opportunities: {tot_c2b}")
print(f"Total quick pressures: {tot_qp}")

print("\n--- DRAFT YEAR TOTALS ---")
dy_summary = census.groupby('draft_year').agg({
    'nfl_id': 'count',
    'pass_plays': 'sum',
    'cov_drops': 'sum',
    'sole_blitz_f': 'sum',
    'cand2a_opps': 'sum',
    'cand2b_opps': 'sum',
    'qp_c2a': 'sum'
}).rename(columns={'nfl_id': 'n_athletes'})
print(dy_summary.to_string())

# ==============================================================================
# EXECUTABLE ASSERTIONS ENFORCING INTEGRITY
# ==============================================================================
print("\n--- RUNNING EXECUTABLE INTEGRITY ASSERTIONS ---")
# 1. Athlete count equals declared sample size
assert len(census) == 29, f"Assertion Failed: N={len(census)} != 29"
assert census['nfl_id'].nunique() == 29, "Assertion Failed: Duplicate NFL IDs found"

# 2. Player-level sums match aggregate totals exactly
assert census['pass_plays'].sum() == 5144, f"Assertion Failed: pass_plays sum {census['pass_plays'].sum()} != 5144"
assert census['cov_drops'].sum() == 421, f"Assertion Failed: cov_drops sum {census['cov_drops'].sum()} != 421"
assert census['sole_blitz_f'].sum() == 5, f"Assertion Failed: sole_blitz_f sum {census['sole_blitz_f'].sum()} != 5"
assert census['cand2a_opps'].sum() == 4723, f"Assertion Failed: cand2a_opps sum {census['cand2a_opps'].sum()} != 4723"
assert census['cand2b_opps'].sum() == 4718, f"Assertion Failed: cand2b_opps sum {census['cand2b_opps'].sum()} != 4718"
assert census['qp_c2a'].sum() == 158, f"Assertion Failed: qp_c2a sum {census['qp_c2a'].sum()} != 158"
assert census['qp_c2b'].sum() == 158, f"Assertion Failed: qp_c2b sum {census['qp_c2b'].sum()} != 158"

# 3. Draft-year subtotals match the exact sum of player rows
for dy in [2023, 2024, 2025]:
    sub_c = census[census['draft_year'] == dy]
    assert len(sub_c) == dy_summary.loc[dy, 'n_athletes']
    assert sub_c['pass_plays'].sum() == dy_summary.loc[dy, 'pass_plays']
    assert sub_c['cov_drops'].sum() == dy_summary.loc[dy, 'cov_drops']
    assert sub_c['cand2a_opps'].sum() == dy_summary.loc[dy, 'cand2a_opps']
    assert sub_c['qp_c2a'].sum() == dy_summary.loc[dy, 'qp_c2a']

# 4. Specific Draft-Year values verified
# 2023: 10 athletes, 1,740 pass plays, 200 drops, 1,540 Cand 2A opps, 39 QP
assert dy_summary.loc[2023, 'n_athletes'] == 10
assert dy_summary.loc[2023, 'pass_plays'] == 1740
assert dy_summary.loc[2023, 'cov_drops'] == 200
assert dy_summary.loc[2023, 'cand2a_opps'] == 1540
assert dy_summary.loc[2023, 'qp_c2a'] == 39

# 2024: 12 athletes, 2,440 pass plays, 145 drops, 2,295 Cand 2A opps, 102 QP
assert dy_summary.loc[2024, 'n_athletes'] == 12
assert dy_summary.loc[2024, 'pass_plays'] == 2440
assert dy_summary.loc[2024, 'cov_drops'] == 145
assert dy_summary.loc[2024, 'cand2a_opps'] == 2295
assert dy_summary.loc[2024, 'qp_c2a'] == 102

# 2025: 7 athletes, 964 pass plays, 76 drops, 888 Cand 2A opps, 17 QP
assert dy_summary.loc[2025, 'n_athletes'] == 7
assert dy_summary.loc[2025, 'pass_plays'] == 964
assert dy_summary.loc[2025, 'cov_drops'] == 76
assert dy_summary.loc[2025, 'cand2a_opps'] == 888
assert dy_summary.loc[2025, 'qp_c2a'] == 17

# 5. Every reported quick pressure is inside Cand 2A opps and Cand 2B opps
assert (census['qp_pass'] == census['qp_c2a']).all(), "Assertion Failed: QP occurred outside Cand 2A opps!"
assert (census['qp_pass'] == census['qp_c2b']).all(), "Assertion Failed: QP occurred outside Cand 2B opps!"

print("ALL EXECUTABLE ASSERTIONS PASSED WITH ZERO ERRORS!")
