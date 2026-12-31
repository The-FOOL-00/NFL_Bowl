import pandas as pd
import numpy as np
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

pp_games = pp.merge(games[['game_id', 'season', 'season_type']], on='game_id', how='left')
pp_cohort = pp_games[pp_games['nfl_id'].isin(target_ids)].merge(
    players[['nfl_id', 'display_name', 'draft_year', 'nfl_position', 'draft_overall_pick']],
    on='nfl_id',
    how='left'
)

rookie_reg = pp_cohort[(pp_cohort['season'] == pp_cohort['draft_year']) & (pp_cohort['season_type'] == 'REG')].copy()
pass_base = rookie_reg[rookie_reg['pass_result'].notna() & (rookie_reg['play_nullified_by_penalty'] != 'Y')].copy()

# Denominator masks
masks = {
    "Cand 1: All Pass Plays (N=5144)": pd.Series(True, index=pass_base.index),
    "Cand 2A: Excl Explicit Cov Drops (N=4723)": ~(pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT')),
    "Cand 2B: Logged Cov Drops | Blitz=F (N=4718)": ~((pass_base['coverage_assignment'].notna() & (pass_base['coverage_assignment'] != 'NO_ASSIGNMENT')) | (pass_base['blitzing'] == False)),
    "Cand 3: Strict Blitzing == True (N=4758)": pass_base['blitzing'] == True,
    "Cand 4: Tracked Get-Off (N=4529)": pass_base['player_get_off'].notna()
}

# Combine and kinematics metadata for the 29 athletes
# Impute UDFA pick as 260
prospects = players[players['nfl_id'].isin(target_ids)][['nfl_id', 'display_name', 'draft_year', 'draft_overall_pick']].copy()
prospects['draft_overall_pick_imputed'] = prospects['draft_overall_pick'].fillna(260.0)

prospects = prospects.merge(combine[['nfl_id', 'ten_yd_split', 'combine_weight']], on='nfl_id', how='left')
prospects = prospects.merge(hoop[['nfl_id', 'hoop_max_centripetal_accel']], on='nfl_id', how='left')

results = {}

for name, mask in masks.items():
    df_opps = pass_base[mask].copy()
    agg = df_opps.groupby('nfl_id').agg(
        opps=('play_id', 'count'),
        qp=('quick_pressure', lambda x: (x == 1.0).sum())
    ).reset_index()
    agg['qp_rate'] = agg['qp'] / agg['opps']
    
    df_model = prospects.merge(agg, on='nfl_id', how='inner')
    
    # Within-sample standardization
    for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
        df_model[col + '_z'] = (df_model[col] - df_model[col].mean()) / df_model[col].std()
        
    # Baseline OLS
    m_base = smf.ols('qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z', data=df_model).fit()
    # Augmented OLS
    m_aug = smf.ols('qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=df_model).fit()
    m_aug_hc3 = smf.ols('qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=df_model).fit(cov_type='HC3')
    
    # Nested F-test
    ssr_base = m_base.ssr
    ssr_aug = m_aug.ssr
    df_diff = 1
    df_resid_aug = m_aug.df_resid
    f_stat = ((ssr_base - ssr_aug) / df_diff) / (ssr_aug / df_resid_aug)
    f_pval = stats.f.sf(f_stat, df_diff, df_resid_aug)
    
    # Grouped Binomial GLM
    glm_df = df_model.copy()
    glm_df['failures'] = glm_df['opps'] - glm_df['qp']
    glm_res = smf.glm(
        'qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z',
        data=glm_df,
        family=sm.families.Binomial(),
        var_weights=glm_df['opps']
    ).fit()
    
    # Overdispersion phi
    phi = glm_res.pearson_chi2 / glm_res.df_resid
    se_quasi = glm_res.bse['hoop_max_centripetal_accel_z'] * np.sqrt(phi)
    t_quasi = glm_res.params['hoop_max_centripetal_accel_z'] / se_quasi
    p_quasi = 2 * stats.t.sf(np.abs(t_quasi), df=glm_res.df_resid)
    
    # Solomon sensitivity
    df_no_sol = df_model[df_model['nfl_id'] != 57289].copy()
    for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
        df_no_sol[col + '_z'] = (df_no_sol[col] - df_no_sol[col].mean()) / df_no_sol[col].std()
    m_aug_no_sol = smf.ols('qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=df_no_sol).fit()
    
    # Leave-one-draft-year-out CV
    lodyo = {}
    total_ae_base = []
    total_ae_aug = []
    total_se_base = []
    total_se_aug = []
    
    for held_out_year in [2023, 2024, 2025]:
        train_df = df_model[df_model['draft_year'] != held_out_year].copy()
        test_df = df_model[df_model['draft_year'] == held_out_year].copy()
        
        # Standardize train
        means = train_df[['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']].mean()
        stds = train_df[['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']].std()
        
        for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
            train_df[col + '_z'] = (train_df[col] - means[col]) / stds[col]
            test_df[col + '_z'] = (test_df[col] - means[col]) / stds[col]
            
        mb = smf.ols('qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z', data=train_df).fit()
        ma = smf.ols('qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=train_df).fit()
        
        pred_base = mb.predict(test_df)
        pred_aug = ma.predict(test_df)
        
        err_b = test_df['qp_rate'] - pred_base
        err_a = test_df['qp_rate'] - pred_aug
        
        mae_b = np.abs(err_b).mean()
        mae_a = np.abs(err_a).mean()
        rmse_b = np.sqrt((err_b**2).mean())
        rmse_a = np.sqrt((err_a**2).mean())
        
        lodyo[held_out_year] = {
            'n_test': len(test_df),
            'mae_base': mae_b,
            'mae_aug': mae_a,
            'rmse_base': rmse_b,
            'rmse_aug': rmse_a
        }
        
        total_ae_base.extend(np.abs(err_b).tolist())
        total_ae_aug.extend(np.abs(err_a).tolist())
        total_se_base.extend((err_b**2).tolist())
        total_se_aug.extend((err_a**2).tolist())
        
    agg_mae_b = np.mean(total_ae_base)
    agg_mae_a = np.mean(total_ae_aug)
    agg_rmse_b = np.sqrt(np.mean(total_se_base))
    agg_rmse_a = np.sqrt(np.mean(total_se_aug))
    
    results[name] = {
        'total_opps': df_opps['play_id'].count(),
        'total_qp': (df_opps['quick_pressure'] == 1.0).sum(),
        'base_r2': m_base.rsquared,
        'aug_r2': m_aug.rsquared,
        'delta_r2': m_aug.rsquared - m_base.rsquared,
        'f_stat': f_stat,
        'f_pval': f_pval,
        'beta_bend': m_aug.params['hoop_max_centripetal_accel_z'],
        'se_bend': m_aug.bse['hoop_max_centripetal_accel_z'],
        'p_bend_ols': m_aug.pvalues['hoop_max_centripetal_accel_z'],
        'se_bend_hc3': m_aug_hc3.bse['hoop_max_centripetal_accel_z'],
        'p_bend_hc3': m_aug_hc3.pvalues['hoop_max_centripetal_accel_z'],
        'glm_or': np.exp(glm_res.params['hoop_max_centripetal_accel_z']),
        'glm_p': glm_res.pvalues['hoop_max_centripetal_accel_z'],
        'quasi_p': p_quasi,
        'no_sol_beta': m_aug_no_sol.params['hoop_max_centripetal_accel_z'],
        'no_sol_p': m_aug_no_sol.pvalues['hoop_max_centripetal_accel_z'],
        'lodyo': lodyo,
        'agg_mae_b': agg_mae_b,
        'agg_mae_a': agg_mae_a,
        'agg_rmse_b': agg_rmse_b,
        'agg_rmse_a': agg_rmse_a
    }

print("=========================================================================================")
print("COMPARATIVE ECONOMETRIC RESULTS ACROSS DENOMINATOR CANDIDATES:")
print("=========================================================================================")
for k, v in results.items():
    print(f"\n--- {k} ---")
    print(f"Opps: {v['total_opps']} | QP: {v['total_qp']}")
    print(f"OLS: Base R2={v['base_r2']:.4f} -> Aug R2={v['aug_r2']:.4f} (d_R2=+{v['delta_r2']:.4f}) | F={v['f_stat']:.2f} (p={v['f_pval']:.4f})")
    print(f"Peak Bend Coef: beta={v['beta_bend']:+.4f} (SE={v['se_bend']:.4f}, p={v['p_bend_ols']:.4f}) | HC3: SE={v['se_bend_hc3']:.4f}, p={v['p_bend_hc3']:.4f}")
    print(f"Binomial GLM: OR={v['glm_or']:.3f} (p={v['glm_p']:.4f}) | Quasi-Binomial p={v['quasi_p']:.4f}")
    print(f"Solomon-Exclusion (N=28): beta={v['no_sol_beta']:+.4f} (p={v['no_sol_p']:.4f})")
    print(f"LODYO Aggregate: Baseline MAE={v['agg_mae_b']:.4f}, RMSE={v['agg_rmse_b']:.4f} | Augmented MAE={v['agg_mae_a']:.4f}, RMSE={v['agg_rmse_a']:.4f}")
    for y, dy_res in v['lodyo'].items():
        print(f"  Holdout {y} (N={dy_res['n_test']}): Base MAE={dy_res['mae_base']:.4f}, RMSE={dy_res['rmse_base']:.4f} | Aug MAE={dy_res['mae_aug']:.4f}, RMSE={dy_res['rmse_aug']:.4f}")
