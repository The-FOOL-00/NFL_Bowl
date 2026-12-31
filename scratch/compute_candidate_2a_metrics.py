import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

# Load data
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

# Candidate 2A: Exclude explicit coverage drops ONLY
# An explicit coverage drop is where coverage_assignment is NOT null and != 'NO_ASSIGNMENT'
cov_drop_mask_2a = pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT')
pass_rushes_2a = pass_base[~cov_drop_mask_2a].copy()

print(f"Candidate 2A: Total plays = {len(pass_rushes_2a)}, Total QP = {(pass_rushes_2a['quick_pressure'] == 1.0).sum()}")

# Aggregate by player
player_stats = pass_rushes_2a.groupby('nfl_id').agg(
    pass_rush_opps=('play_id', 'count'),
    quick_pressures=('quick_pressure', lambda x: (x == 1.0).sum()),
    sacks=('sack', 'sum'),
    pressures=('time_to_pressure', lambda x: x.notna().sum())
).reset_index()

player_stats['quick_pressure_rate'] = player_stats['quick_pressures'] / player_stats['pass_rush_opps']

# Merge metadata
df = players[players['nfl_id'].isin(target_ids)][['nfl_id', 'display_name', 'draft_year', 'nfl_position', 'draft_overall_pick']].copy()
df['draft_overall_pick_imputed'] = df['draft_overall_pick'].fillna(260.0)
df = df.merge(combine[['nfl_id', 'ten_yd_split', 'combine_weight']], on='nfl_id', how='left')
df = df.merge(hoop[['nfl_id', 'hoop_max_centripetal_accel']], on='nfl_id', how='left')
df = df.merge(player_stats, on='nfl_id', how='left')

# Standardize variables within sample
for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
    df[col + '_z'] = (df[col] - df[col].mean()) / df[col].std()

X_base = sm.add_constant(df[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z']])
X_aug = sm.add_constant(df[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z', 'hoop_max_centripetal_accel_z']])
y = df['quick_pressure_rate']

m_base = sm.OLS(y, X_base).fit()
m_aug = sm.OLS(y, X_aug).fit()

idx_pos = list(X_aug.columns).index('hoop_max_centripetal_accel_z')

# Nested F-test
ssr_base = m_base.ssr
ssr_aug = m_aug.ssr
f_stat = ((ssr_base - ssr_aug) / 1) / (ssr_aug / m_aug.df_resid)
f_pval = stats.f.sf(f_stat, 1, m_aug.df_resid)

# Robust HC Covariances
hc_dict = {}
for cov_type in ['HC0', 'HC1', 'HC2', 'HC3']:
    rob = m_aug.get_robustcov_results(cov_type=cov_type)
    ci = rob.conf_int()[idx_pos]
    hc_dict[cov_type] = {
        'se': float(rob.bse[idx_pos]),
        't': float(rob.tvalues[idx_pos]),
        'p': float(rob.pvalues[idx_pos]),
        'ci_95': [float(ci[0]), float(ci[1])]
    }

# WLS
wls = sm.WLS(y, X_aug, weights=df['pass_rush_opps']).fit()
ci_wls = wls.conf_int().iloc[idx_pos].values
wls_dict = {
    'coef': float(wls.params.iloc[idx_pos]),
    'se': float(wls.bse.iloc[idx_pos]),
    't': float(wls.tvalues.iloc[idx_pos]),
    'p': float(wls.pvalues.iloc[idx_pos]),
    'ci_95': [float(ci_wls[0]), float(ci_wls[1])]
}

# Grouped Binomial & Quasi-Binomial
successes = df['quick_pressures'].values
failures = (df['pass_rush_opps'] - df['quick_pressures']).values
endog = np.column_stack([successes, failures])
glm_aug = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit()
glm_base = sm.GLM(endog, X_base, family=sm.families.Binomial()).fit()

b_glm = float(glm_aug.params.iloc[idx_pos])
se_glm = float(glm_aug.bse.iloc[idx_pos])
phi = float(glm_aug.pearson_chi2 / glm_aug.df_resid)
se_quasi = float(np.sqrt(phi) * se_glm)
t_quasi = b_glm / se_quasi
p_quasi_norm = float(2 * (1 - stats.norm.cdf(abs(t_quasi))))
p_quasi_t = float(2 * (1 - stats.t.cdf(abs(t_quasi), df=glm_aug.df_resid)))
t_crit = stats.t.ppf(0.975, df=glm_aug.df_resid)
ci_quasi_t = [float(np.exp(b_glm - t_crit * se_quasi)), float(np.exp(b_glm + t_crit * se_quasi))]

quasi_dict = {
    'pearson_chi2': float(glm_aug.pearson_chi2),
    'df_resid': int(glm_aug.df_resid),
    'dispersion_phi': phi,
    'coef': b_glm,
    'se_quasi': se_quasi,
    't_stat': t_quasi,
    'p_norm': p_quasi_norm,
    'p_t24': p_quasi_t,
    'odds_ratio': float(np.exp(b_glm)),
    'ci_95_t24': ci_quasi_t
}

# GLM Sandwich HC
glm_hc_dict = {}
for cov_type in ['HC0', 'HC1', 'HC2', 'HC3']:
    glm_rob = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit(cov_type=cov_type)
    ci = np.exp(glm_rob.conf_int().iloc[idx_pos].values)
    glm_hc_dict[cov_type] = {
        'se': float(glm_rob.bse.iloc[idx_pos]),
        'z': float(glm_rob.tvalues.iloc[idx_pos]),
        'p': float(glm_rob.pvalues.iloc[idx_pos]),
        'or_ci_95': [float(ci[0]), float(ci[1])]
    }

# Bootstrap 2000
np.random.seed(42)
n_boot = 2000
boot_betas = []
boot_delta_r2 = []
boot_failures = 0
N = len(df)
for _ in range(n_boot):
    b_idx = np.random.choice(N, size=N, replace=True)
    b_df = df.iloc[b_idx].copy()
    if b_df['hoop_max_centripetal_accel'].std() == 0 or b_df['ten_yd_split'].std() == 0:
        boot_failures += 1
        continue
    for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
        b_df[col + '_z'] = (b_df[col] - b_df[col].mean()) / b_df[col].std()
    X_b_base = sm.add_constant(b_df[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z']])
    X_b_aug = sm.add_constant(b_df[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z', 'hoop_max_centripetal_accel_z']])
    y_b = b_df['quick_pressure_rate']
    try:
        mb = sm.OLS(y_b, X_b_base).fit()
        ma = sm.OLS(y_b, X_b_aug).fit()
        if np.linalg.matrix_rank(X_b_aug) < 5:
            boot_failures += 1
            continue
        boot_betas.append(ma.params['hoop_max_centripetal_accel_z'])
        boot_delta_r2.append(ma.rsquared - mb.rsquared)
    except Exception:
        boot_failures += 1

boot_betas = np.array(boot_betas)
boot_delta_r2 = np.array(boot_delta_r2)
boot_dict = {
    'n_boot': n_boot,
    'successful_resamples': len(boot_betas),
    'failures': boot_failures,
    'failure_rate_pct': float(boot_failures / n_boot * 100),
    'beta_mean': float(np.mean(boot_betas)),
    'beta_se': float(np.std(boot_betas)),
    'beta_ci_95': [float(np.percentile(boot_betas, 2.5)), float(np.percentile(boot_betas, 97.5))],
    'beta_bootstrap_pvalue': float(2 * min(np.mean(boot_betas <= 0), np.mean(boot_betas > 0))),
    'delta_r2_mean': float(np.mean(boot_delta_r2)),
    'delta_r2_ci_95': [float(np.percentile(boot_delta_r2, 2.5)), float(np.percentile(boot_delta_r2, 97.5))]
}

# Solomon sensitivity
df_no_sol = df[df['nfl_id'] != 57289].copy()
for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
    df_no_sol[col + '_z'] = (df_no_sol[col] - df_no_sol[col].mean()) / df_no_sol[col].std()
X_ns_base = sm.add_constant(df_no_sol[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z']])
X_ns_aug = sm.add_constant(df_no_sol[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z', 'hoop_max_centripetal_accel_z']])
y_ns = df_no_sol['quick_pressure_rate']
m_ns_base = sm.OLS(y_ns, X_ns_base).fit()
m_ns_aug = sm.OLS(y_ns, X_ns_aug).fit()
sol_dict = {
    'sample_size': len(df_no_sol),
    'baseline_r2': float(m_ns_base.rsquared),
    'augmented_r2': float(m_ns_aug.rsquared),
    'delta_r2': float(m_ns_aug.rsquared - m_ns_base.rsquared),
    'beta': float(m_ns_aug.params['hoop_max_centripetal_accel_z']),
    'se': float(m_ns_aug.bse['hoop_max_centripetal_accel_z']),
    't': float(m_ns_aug.tvalues['hoop_max_centripetal_accel_z']),
    'p': float(m_ns_aug.pvalues['hoop_max_centripetal_accel_z'])
}

# LODYO
lodyo = {}
total_ae_base = []
total_ae_aug = []
total_se_base = []
total_se_aug = []

for held_out_year in sorted(df['draft_year'].unique()):
    train_df = df[df['draft_year'] != held_out_year].copy()
    test_df = df[df['draft_year'] == held_out_year].copy()
    
    means = train_df[['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']].mean()
    stds = train_df[['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']].std()
    
    for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
        train_df[col + '_z'] = (train_df[col] - means[col]) / stds[col]
        test_df[col + '_z'] = (test_df[col] - means[col]) / stds[col]
        
    mb = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z', data=train_df).fit()
    ma = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=train_df).fit()
    
    pred_base = mb.predict(test_df)
    pred_aug = ma.predict(test_df)
    
    err_b = test_df['quick_pressure_rate'] - pred_base
    err_a = test_df['quick_pressure_rate'] - pred_aug
    
    mae_b = float(np.abs(err_b).mean())
    mae_a = float(np.abs(err_a).mean())
    rmse_b = float(np.sqrt((err_b**2).mean()))
    rmse_a = float(np.sqrt((err_a**2).mean()))
    
    lodyo[int(held_out_year)] = {
        'n_test': len(test_df),
        'mae_baseline': mae_b,
        'mae_augmented': mae_a,
        'rmse_baseline': rmse_b,
        'rmse_augmented': rmse_a,
        'rmse_improvement_pct': float((1 - rmse_a / rmse_b) * 100)
    }
    
    total_ae_base.extend(np.abs(err_b).tolist())
    total_ae_aug.extend(np.abs(err_a).tolist())
    total_se_base.extend((err_b**2).tolist())
    total_se_aug.extend((err_a**2).tolist())

lodyo_agg = {
    'aggregate_mae_baseline': float(np.mean(total_ae_base)),
    'aggregate_mae_augmented': float(np.mean(total_ae_aug)),
    'aggregate_rmse_baseline': float(np.sqrt(np.mean(total_se_base))),
    'aggregate_rmse_augmented': float(np.sqrt(np.mean(total_se_aug))),
    'aggregate_rmse_improvement_pct': float((1 - np.sqrt(np.mean(total_se_aug)) / np.sqrt(np.mean(total_se_base))) * 100)
}

print(f"Base R2: {m_base.rsquared:.4f}, Aug R2: {m_aug.rsquared:.4f}, d_R2: {m_aug.rsquared - m_base.rsquared:.4f}")
print(f"F-stat: {f_stat:.4f}, p: {f_pval:.4f}")
print(f"Peak Bend: beta={m_aug.params['hoop_max_centripetal_accel_z']:.4f}, se={m_aug.bse['hoop_max_centripetal_accel_z']:.4f}, t={m_aug.tvalues['hoop_max_centripetal_accel_z']:.4f}, p={m_aug.pvalues['hoop_max_centripetal_accel_z']:.4f}")
print("HC3:", hc_dict['HC3'])
print("Quasi-Binomial:", quasi_dict)
print("Solomon:", sol_dict)
print("LODYO:", lodyo)
print("LODYO Aggregate:", lodyo_agg)
