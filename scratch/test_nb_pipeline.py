import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf

# 1. Load data
players = pd.read_csv("data/players.csv")
combine = pd.read_csv("data/combine_results.csv")
games = pd.read_csv("data/games.csv")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
pp = pd.read_csv("data/player_play.csv", low_memory=False)

dl_positions = ['DE', 'DT', 'NT', 'OLB']
dl_players = set(players[players['nfl_position'].isin(dl_positions)]['nfl_id'])

hoop = ct[
    (ct['drill_name'] == 'RUN_THE_HOOP_DRILL') &
    (ct['entity_type'] == 'PLAYER') &
    (ct['nfl_id'].isin(dl_players))
].copy()
hoop['time'] = pd.to_datetime(hoop['time'])
hoop = hoop.sort_values(['event_id', 'time']).reset_index(drop=True)

hoop_records = []
for event_id, g in hoop.groupby('event_id'):
    if len(g) < 20:
        continue
    t = (g['time'] - g['time'].iloc[0]).dt.total_seconds().to_numpy()
    x, y, s = g['x'].to_numpy(), g['y'].to_numpy(), g['s'].to_numpy()
    
    # Frozen Primary Specification: w=7 frames (0.60s elapsed span)
    actual_w = min(7, len(x) if len(x) % 2 != 0 else len(x) - 1)
    if actual_w < 5:
        continue
    dx = savgol_filter(x, actual_w, 2, deriv=1, delta=0.1)
    dy = savgol_filter(y, actual_w, 2, deriv=1, delta=0.1)
    d2x = savgol_filter(x, actual_w, 2, deriv=2, delta=0.1)
    d2y = savgol_filter(y, actual_w, 2, deriv=2, delta=0.1)
    
    v_sq = dx**2 + dy**2
    speed_denom = np.maximum(v_sq, 0.25)**1.5
    curvature = np.abs(dx * d2y - dy * d2x) / speed_denom
    a_c = v_sq * curvature
    
    # Minimum valid speed threshold v >= 1.5 yd/s
    v_mag = np.sqrt(v_sq)
    mask = v_mag >= 1.5
    if np.any(mask):
        max_ac = float(np.max(a_c[mask]))
        p90_ac = float(np.quantile(a_c[mask], 0.90))
        mean_ac = float(np.mean(a_c[mask]))
    else:
        max_ac = float(np.max(a_c))
        p90_ac = float(np.quantile(a_c, 0.90))
        mean_ac = float(np.mean(a_c))
        
    hoop_records.append({
        'event_id': event_id,
        'nfl_id': int(g['nfl_id'].iloc[0]),
        'draft_year': int(g['draft_year'].iloc[0]),
        'max_centripetal_accel': max_ac,
        'p90_centripetal_accel': p90_ac,
        'mean_centripetal_accel': mean_ac,
        'peak_curvature': float(np.max(curvature)),
        'max_speed': float(np.max(s))
    })

df_hoop_reps = pd.DataFrame(hoop_records)
player_hoop = df_hoop_reps.groupby(['draft_year', 'nfl_id']).agg(
    hoop_max_centripetal_accel=('max_centripetal_accel', 'mean'),
    hoop_p90_centripetal_accel=('p90_centripetal_accel', 'mean'),
    hoop_mean_centripetal_accel=('mean_centripetal_accel', 'mean'),
    hoop_peak_curvature=('peak_curvature', 'mean'),
    hoop_max_speed=('max_speed', 'mean')
).reset_index()

pp_games = pp.merge(games[['game_id', 'season', 'season_type']], on='game_id', how='left')
pp_dl = pp_games.merge(
    players[['nfl_id', 'draft_year', 'nfl_position', 'display_name', 'draft_overall_pick']],
    on='nfl_id',
    how='inner'
)

rookie_reg_mask = (
    (pp_dl['season'] == pp_dl['draft_year']) &
    (pp_dl['season_type'] == 'REG')
)
rookie_reg_plays = pp_dl[rookie_reg_mask].copy()

pass_play_mask = (
    rookie_reg_plays['pass_result'].notna() &
    (rookie_reg_plays['play_nullified_by_penalty'] != 'Y')
)

cov_drop_mask = (
    rookie_reg_plays['coverage_assignment'].notna() &
    (rookie_reg_plays['coverage_assignment'] != 'NO_ASSIGNMENT')
)
pass_rushes = rookie_reg_plays[pass_play_mask & ~cov_drop_mask].copy()

player_stats = pass_rushes.groupby('nfl_id').agg(
    pass_rush_opps=('play_id', 'count'),
    quick_pressures=('quick_pressure', lambda x: (x == 1.0).sum()),
    pressures=('time_to_pressure', lambda x: x.notna().sum()),
    sacks=('sack', 'sum')
).reset_index()

player_stats['quick_pressure_rate'] = player_stats['quick_pressures'] / np.maximum(player_stats['pass_rush_opps'], 1)

full_df = players[players['nfl_position'].isin(dl_positions)].merge(player_stats, on='nfl_id', how='left')
full_df['pass_rush_opps'] = full_df['pass_rush_opps'].fillna(0).astype(int)
full_df['quick_pressures'] = full_df['quick_pressures'].fillna(0).astype(int)
full_df['quick_pressure_rate'] = full_df['quick_pressure_rate'].fillna(0.0)

full_df = full_df.merge(
    combine[['nfl_id', 'ten_yd_split', 'combine_weight', 'three_cone']],
    on='nfl_id',
    how='left'
)
full_df = full_df.merge(player_hoop, on=['nfl_id', 'draft_year'], how='inner')

full_df['position_group'] = full_df['nfl_position'].map({
    'DE': 'EDGE', 'OLB': 'EDGE', 'DT': 'INTERIOR', 'NT': 'INTERIOR'
})
full_df['draft_overall_pick_imputed'] = full_df['draft_overall_pick'].fillna(260)

edge_clean = full_df[
    (full_df['position_group'] == 'EDGE') &
    (full_df['pass_rush_opps'] >= 20) &
    (full_df['ten_yd_split'].notna())
].copy()

for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
    edge_clean[f'{col}_z'] = (edge_clean[col] - edge_clean[col].mean()) / edge_clean[col].std()

m_base = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z', data=edge_clean).fit()
m_aug = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=edge_clean).fit()
m_aug_hc3 = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=edge_clean).fit(cov_type='HC3', cov_kwds={'use_t': True})

f_test = m_aug.compare_f_test(m_base)
delta_r2 = m_aug.rsquared - m_base.rsquared
print(f"N: {len(edge_clean)}, Opps: {edge_clean['pass_rush_opps'].sum()}, QP: {edge_clean['quick_pressures'].sum()}")
print(f"Base R2: {m_base.rsquared:.4f}, Aug R2: {m_aug.rsquared:.4f}, Delta R2: +{delta_r2:.4f}")
print(f"F-stat: {f_test[0]:.2f}, p: {f_test[1]:.4f}")
print(f"Beta: {m_aug.params['hoop_max_centripetal_accel_z']:+.4f}, OLS p: {m_aug.pvalues['hoop_max_centripetal_accel_z']:.4f}, HC3 p: {m_aug_hc3.pvalues['hoop_max_centripetal_accel_z']:.4f}")
