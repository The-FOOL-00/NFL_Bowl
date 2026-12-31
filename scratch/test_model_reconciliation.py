import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

df = pd.read_csv('data/pass_rusher_full_dataset.csv')
edge = df[(df['position_group'] == 'EDGE') & (df['pass_rush_opps'] >= 20) & df['hoop_max_centripetal_accel'].notna() & df['ten_yd_split'].notna()].copy()

for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
    edge[f'{col}_z'] = (edge[col] - edge[col].mean()) / edge[col].std()

# 1. Baseline OLS
m_base = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z', data=edge).fit()
# 2. Augmented OLS
m_aug = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=edge).fit()
f_stat, p_f, _ = m_aug.compare_f_test(m_base)

# HC3 Robust
X = sm.add_constant(edge[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z', 'hoop_max_centripetal_accel_z']])
y = edge['quick_pressure_rate']
ols_raw = sm.OLS(y, X).fit()
hc3 = ols_raw.get_robustcov_results(cov_type='HC3')

# GLM Binomial
glm_aug = smf.glm('quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=edge, family=sm.families.Binomial()).fit()

# Quasi-binomial
phi = glm_aug.pearson_chi2 / glm_aug.df_resid
se_quasi = glm_aug.bse['hoop_max_centripetal_accel_z'] * np.sqrt(phi)
t_quasi = glm_aug.params['hoop_max_centripetal_accel_z'] / se_quasi
p_t24 = 2 * (1 - stats.t.cdf(abs(t_quasi), df=glm_aug.df_resid))

# Sandwich HC3 on GLM
glm_hc3 = smf.glm('quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=edge, family=sm.families.Binomial()).fit(cov_type='HC3')

print('--- FULL SAMPLE RESULTS (N=29) ---')
print(f'Augmented R2: {m_aug.rsquared:.4f}, Baseline R2: {m_base.rsquared:.4f}, Delta R2: {m_aug.rsquared - m_base.rsquared:.4f}, F: {f_stat:.2f}, p_F: {p_f:.4f}')
print(f'Peak Bend OLS: beta = {m_aug.params["hoop_max_centripetal_accel_z"]:+.4f}, SE = {m_aug.bse["hoop_max_centripetal_accel_z"]:.4f}, t = {m_aug.tvalues["hoop_max_centripetal_accel_z"]:+.3f}, p = {m_aug.pvalues["hoop_max_centripetal_accel_z"]:.4f}')
print(f'Peak Bend HC3: beta = {hc3.params[4]:+.4f}, SE = {hc3.bse[4]:.4f}, t = {hc3.tvalues[4]:+.3f}, p = {hc3.pvalues[4]:.4f}, 95% CI: [{hc3.conf_int()[4][0]:.4f}, {hc3.conf_int()[4][1]:.4f}]')
print(f'GLM Binomial: beta = {glm_aug.params["hoop_max_centripetal_accel_z"]:+.4f}, SE = {glm_aug.bse["hoop_max_centripetal_accel_z"]:.4f}, z = {glm_aug.tvalues["hoop_max_centripetal_accel_z"]:+.3f}, p = {glm_aug.pvalues["hoop_max_centripetal_accel_z"]:.4f}, OR = {np.exp(glm_aug.params["hoop_max_centripetal_accel_z"]):.3f}')
print(f'Quasi-Binomial: phi = {phi:.4f}, SE_quasi = {se_quasi:.4f}, t_stat = {t_quasi:.3f}, p_t24 = {p_t24:.4f}')
print(f'GLM HC3 Sandwich: SE = {glm_hc3.bse[4]:.4f}, z = {glm_hc3.tvalues[4]:.3f}, p = {glm_hc3.pvalues[4]:.4f}')

# Sensitivity: Dropping Javon Solomon
edge_no_solo = edge[edge['display_name'] != 'Javon Solomon'].copy()
for col in ['ten_yd_split', 'combine_weight', 'draft_overall_pick_imputed', 'hoop_max_centripetal_accel']:
    edge_no_solo[f'{col}_z'] = (edge_no_solo[col] - edge_no_solo[col].mean()) / edge_no_solo[col].std()

m_aug_no = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z', data=edge_no_solo).fit()
m_base_no = smf.ols('quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z', data=edge_no_solo).fit()
f_no, p_f_no, _ = m_aug_no.compare_f_test(m_base_no)

X_no = sm.add_constant(edge_no_solo[['ten_yd_split_z', 'combine_weight_z', 'draft_overall_pick_imputed_z', 'hoop_max_centripetal_accel_z']])
y_no = edge_no_solo['quick_pressure_rate']
ols_no_raw = sm.OLS(y_no, X_no).fit()
hc3_no = ols_no_raw.get_robustcov_results(cov_type='HC3')

print('\n--- EXCLUDING JAVON SOLOMON (N=28) ---')
print(f'R2: {m_aug_no.rsquared:.4f}, Base R2: {m_base_no.rsquared:.4f}, Delta R2: {m_aug_no.rsquared - m_base_no.rsquared:.4f}, F: {f_no:.2f}, p_F: {p_f_no:.4f}')
print(f'Peak Bend OLS: beta = {m_aug_no.params["hoop_max_centripetal_accel_z"]:+.4f}, SE = {m_aug_no.bse["hoop_max_centripetal_accel_z"]:.4f}, t = {m_aug_no.tvalues["hoop_max_centripetal_accel_z"]:+.3f}, p = {m_aug_no.pvalues["hoop_max_centripetal_accel_z"]:.4f}')
print(f'Peak Bend HC3: beta = {hc3_no.params[4]:+.4f}, SE = {hc3_no.bse[4]:.4f}, t = {hc3_no.tvalues[4]:+.3f}, p = {hc3_no.pvalues[4]:.4f}, 95% CI: [{hc3_no.conf_int()[4][0]:.4f}, {hc3_no.conf_int()[4][1]:.4f}]')
