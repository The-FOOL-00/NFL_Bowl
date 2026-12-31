import sys
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from pathlib import Path

# Load dataset
df = pd.read_csv("data/pass_rusher_full_dataset.csv")

# Filter Candidate 2 cohort: EDGE, pass_rush_opps >= 20, ten_yd_split notna, hoop_max_centripetal_accel notna
edge = df[(df["position_group"] == "EDGE") & 
          (df["pass_rush_opps"] >= 20) & 
          (df["ten_yd_split"].notna()) & 
          (df["hoop_max_centripetal_accel"].notna())].copy()

print(f"Candidate 2 Qualified EDGE sample size: {len(edge)}")

# List the 29 players
print("\n--- 29 QUALIFIED PLAYERS ---")
cols_show = ["display_name", "draft_year", "draft_overall_pick", "combine_weight", "ten_yd_split", 
             "hoop_max_centripetal_accel", "pass_rush_opps", "quick_pressures", "quick_pressure_rate"]
print(edge[cols_show].sort_values("quick_pressure_rate", ascending=False).to_string(index=False))

# Standardize predictors (within this N=29 cohort)
for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
    edge[col + "_z"] = (edge[col] - edge[col].mean()) / edge[col].std()

X_base = sm.add_constant(edge[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z"]])
X_aug = sm.add_constant(edge[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
y = edge["quick_pressure_rate"]

# 1. OLS Standard & HC Robust
ols_base = sm.OLS(y, X_base).fit()
ols_aug = sm.OLS(y, X_aug).fit()

print("\n--- OLS AUGMENTED (STANDARD SE) ---")
print(ols_aug.summary().tables[1])
print(f"R2: {ols_aug.rsquared:.4f}, Adj R2: {ols_aug.rsquared_adj:.4f}")

f_stat = ((ols_base.ssr - ols_aug.ssr) / 1) / (ols_aug.ssr / ols_aug.df_resid)
from scipy import stats
f_pval = 1 - stats.f.cdf(f_stat, 1, ols_aug.df_resid)
print(f"Partial F-test: F = {f_stat:.4f}, p = {f_pval:.4f}")

# HC0, HC1, HC2, HC3
print("\n--- OLS AUGMENTED (ROBUST SEs) ---")
exog_names = list(X_aug.columns)
idx_pos = exog_names.index("hoop_max_centripetal_accel_z")

for cov_type in ["HC0", "HC1", "HC2", "HC3"]:
    rob = ols_aug.get_robustcov_results(cov_type=cov_type)
    b = rob.params[idx_pos]
    se = rob.bse[idx_pos]
    t = rob.tvalues[idx_pos]
    p = rob.pvalues[idx_pos]
    ci_low, ci_high = rob.conf_int()[idx_pos]
    print(f"OLS {cov_type:4s}: beta = {b:+.4f}, SE = {se:.4f}, t = {t:+.3f}, p = {p:.4f}, 95% CI = [{ci_low:.4f}, {ci_high:.4f}]")

# Also check Weighted Least Squares (WLS)
wls_aug = sm.WLS(y, X_aug, weights=edge["pass_rush_opps"]).fit()
print(f"\nWLS (weighted by opps): beta = {wls_aug.params[idx_pos]:+.4f}, SE = {wls_aug.bse[idx_pos]:.4f}, t = {wls_aug.tvalues[idx_pos]:+.3f}, p = {wls_aug.pvalues[idx_pos]:.4f}")

# 2. Grouped-Binomial GLM
successes = edge["quick_pressures"].values
failures = (edge["pass_rush_opps"] - edge["quick_pressures"]).values
endog = np.column_stack([successes, failures])

glm_base = sm.GLM(endog, X_aug.iloc[:, :-1], family=sm.families.Binomial()).fit()
glm_aug = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit()

print("\n--- GROUPED-BINOMIAL GLM (STANDARD SE) ---")
print(glm_aug.summary().tables[1])
b_glm = glm_aug.params.iloc[idx_pos] if hasattr(glm_aug.params, 'iloc') else glm_aug.params[idx_pos]
se_glm = glm_aug.bse.iloc[idx_pos] if hasattr(glm_aug.bse, 'iloc') else glm_aug.bse[idx_pos]
z_glm = glm_aug.tvalues.iloc[idx_pos] if hasattr(glm_aug.tvalues, 'iloc') else glm_aug.tvalues[idx_pos]
p_glm = glm_aug.pvalues.iloc[idx_pos] if hasattr(glm_aug.pvalues, 'iloc') else glm_aug.pvalues[idx_pos]
or_glm = np.exp(b_glm)
ci_glm_low, ci_glm_high = np.exp(glm_aug.conf_int().iloc[idx_pos].values if hasattr(glm_aug.conf_int(), 'iloc') else glm_aug.conf_int()[idx_pos])
print(f"Standard Binomial: beta = {b_glm:.4f}, SE = {se_glm:.4f}, z = {z_glm:.3f}, p = {p_glm:.4f}, OR = {or_glm:.3f}, 95% CI = [{ci_glm_low:.3f}, {ci_glm_high:.3f}]")

pearson_chi2 = glm_aug.pearson_chi2
dispersion = pearson_chi2 / glm_aug.df_resid
print(f"Pearson Chi2: {pearson_chi2:.3f}, df_resid: {glm_aug.df_resid}, Dispersion parameter: {dispersion:.4f}")

# Quasi-binomial (Pearson Chi2 scale adjustment)
glm_quasi = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit(scale="X2")
se_quasi = glm_quasi.bse.iloc[idx_pos] if hasattr(glm_quasi.bse, 'iloc') else glm_quasi.bse[idx_pos]
z_quasi = glm_quasi.tvalues.iloc[idx_pos] if hasattr(glm_quasi.tvalues, 'iloc') else glm_quasi.tvalues[idx_pos]
p_quasi_norm = 2 * (1 - stats.norm.cdf(abs(z_quasi)))
p_quasi_t = 2 * (1 - stats.t.cdf(abs(z_quasi), df=glm_aug.df_resid))
ci_quasi = np.exp([b_glm - 1.96 * se_quasi, b_glm + 1.96 * se_quasi])
print(f"Quasi-Binomial (scale='X2'): beta = {b_glm:.4f}, SE = {se_quasi:.4f}, z/t = {z_quasi:.3f}, p(norm) = {p_quasi_norm:.4f}, p(t-24) = {p_quasi_t:.4f}, OR = {or_glm:.3f}, 95% CI = [{ci_quasi[0]:.3f}, {ci_quasi[1]:.3f}]")

# Robust sandwich covariance for GLM
print("\n--- GLM ROBUST SANDWICH ESTIMATORS ---")
for cov_type in ["HC0", "HC1", "HC2", "HC3"]:
    try:
        glm_rob = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit(cov_type=cov_type)
        se_r = glm_rob.bse.iloc[idx_pos] if hasattr(glm_rob.bse, 'iloc') else glm_rob.bse[idx_pos]
        z_r = glm_rob.tvalues.iloc[idx_pos] if hasattr(glm_rob.tvalues, 'iloc') else glm_rob.tvalues[idx_pos]
        p_r = glm_rob.pvalues.iloc[idx_pos] if hasattr(glm_rob.pvalues, 'iloc') else glm_rob.pvalues[idx_pos]
        ci_r = np.exp(glm_rob.conf_int().iloc[idx_pos].values if hasattr(glm_rob.conf_int(), 'iloc') else glm_rob.conf_int()[idx_pos])
        print(f"GLM {cov_type:4s}: beta = {b_glm:.4f}, SE = {se_r:.4f}, z = {z_r:.3f}, p = {p_r:.4f}, OR = {or_glm:.3f}, 95% CI = [{ci_r[0]:.3f}, {ci_r[1]:.3f}]")
    except Exception as e:
        print(f"GLM {cov_type:4s} failed: {e}")

# 3. Athlete-level Bootstrap
print("\n--- ATHLETE-LEVEL BOOTSTRAP (2,000 RESAMPLES) ---")
np.random.seed(42)
n_boot = 2000
boot_betas = []
boot_delta_r2 = []
boot_failures = 0

N = len(edge)
for b_i in range(n_boot):
    boot_idx = np.random.choice(N, size=N, replace=True)
    boot_df = edge.iloc[boot_idx].copy()
    
    # Check if any predictor has 0 variance in sample
    if boot_df["hoop_max_centripetal_accel"].std() == 0 or boot_df["ten_yd_split"].std() == 0:
        boot_failures += 1
        continue
        
    # Re-standardize within bootstrap sample
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        boot_df[col + "_z"] = (boot_df[col] - boot_df[col].mean()) / boot_df[col].std()
        
    X_b_base = sm.add_constant(boot_df[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z"]])
    X_b_aug = sm.add_constant(boot_df[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
    y_b = boot_df["quick_pressure_rate"]
    
    try:
        m_b_base = sm.OLS(y_b, X_b_base).fit()
        m_b_aug = sm.OLS(y_b, X_b_aug).fit()
        
        # Check condition number or rank
        if np.linalg.matrix_rank(X_b_aug) < 5:
            boot_failures += 1
            continue
            
        beta_val = m_b_aug.params["hoop_max_centripetal_accel_z"]
        delta_r2_val = m_b_aug.rsquared - m_b_base.rsquared
        
        boot_betas.append(beta_val)
        boot_delta_r2.append(delta_r2_val)
    except Exception:
        boot_failures += 1

boot_betas = np.array(boot_betas)
boot_delta_r2 = np.array(boot_delta_r2)

print(f"Completed {len(boot_betas)} successful resamples out of {n_boot} (Failures: {boot_failures}, {boot_failures/n_boot*100:.2f}%)")
print(f"Peak Bend beta mean: {np.mean(boot_betas):.4f}, SE: {np.std(boot_betas):.4f}")
print(f"95% Percentile CI for beta: [{np.percentile(boot_betas, 2.5):.4f}, {np.percentile(boot_betas, 97.5):.4f}]")
p_boot_one_sided = np.mean(boot_betas <= 0)
p_boot_two_sided = 2 * min(p_boot_one_sided, 1 - p_boot_one_sided)
print(f"Bootstrap p-value (proportion <= 0): {p_boot_two_sided:.4f}")

print(f"Delta R2 mean: {np.mean(boot_delta_r2):.4f}, 95% Percentile CI: [{np.percentile(boot_delta_r2, 2.5):.4f}, {np.percentile(boot_delta_r2, 97.5):.4f}]")

# 4. Leave-one-draft-year-out breakdown
print("\n--- LEAVE-ONE-DRAFT-YEAR-OUT CROSS-VALIDATION FOLDS ---")
for dy in [2023, 2024, 2025]:
    train = edge[edge["draft_year"] != dy].copy()
    test = edge[edge["draft_year"] == dy].copy()
    
    # Standardize using training set parameters
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        m_val = train[col].mean()
        s_val = train[col].std()
        train[col + "_z"] = (train[col] - m_val) / s_val
        test[col + "_z"] = (test[col] - m_val) / s_val
        
    X_tr_base = sm.add_constant(train[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z"]])
    X_tr_aug = sm.add_constant(train[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
    y_tr = train["quick_pressure_rate"]
    
    m_base = sm.OLS(y_tr, X_tr_base).fit()
    m_aug = sm.OLS(y_tr, X_tr_aug).fit()
    
    X_te_base = sm.add_constant(test[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z"]])
    X_te_aug = sm.add_constant(test[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
    y_te = test["quick_pressure_rate"]
    
    pred_base = m_base.predict(X_te_base)
    pred_aug = m_aug.predict(X_te_aug)
    
    rmse_base = np.sqrt(np.mean((y_te - pred_base)**2))
    rmse_aug = np.sqrt(np.mean((y_te - pred_aug)**2))
    pct_imp = (rmse_base - rmse_aug) / rmse_base * 100
    
    print(f"Draft Class {dy} (N_test = {len(test)}): Baseline RMSE = {rmse_base:.5f}, Augmented RMSE = {rmse_aug:.5f}, Change = {pct_imp:+.2f}%")
