import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

with open("validation/validated_results.json", "r") as f:
    res = json.load(f)

df = pd.read_csv("data/pass_rusher_full_dataset.csv")
edge = df[(df["position_group"] == "EDGE") & 
          (df["pass_rush_opps"] >= 20) & 
          (df["ten_yd_split"].notna()) & 
          (df["hoop_max_centripetal_accel"].notna())].copy()

for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
    edge[col + "_z"] = (edge[col] - edge[col].mean()) / edge[col].std()

X_base = sm.add_constant(edge[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z"]])
X_aug = sm.add_constant(edge[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
y = edge["quick_pressure_rate"]

ols_aug = sm.OLS(y, X_aug).fit()
idx_pos = list(X_aug.columns).index("hoop_max_centripetal_accel_z")

# Robust HC Covariances
hc_dict = {}
for cov_type in ["HC0", "HC1", "HC2", "HC3"]:
    rob = ols_aug.get_robustcov_results(cov_type=cov_type)
    ci = rob.conf_int()[idx_pos]
    hc_dict[cov_type] = {
        "se": float(rob.bse[idx_pos]),
        "t": float(rob.tvalues[idx_pos]),
        "p": float(rob.pvalues[idx_pos]),
        "ci_95": [float(ci[0]), float(ci[1])]
    }
res["edge_rushers"]["ols_robust_hc"] = hc_dict

# WLS
wls = sm.WLS(y, X_aug, weights=edge["pass_rush_opps"]).fit()
ci_wls = wls.conf_int().iloc[idx_pos].values
res["edge_rushers"]["wls_opps"] = {
    "coef": float(wls.params.iloc[idx_pos]),
    "se": float(wls.bse.iloc[idx_pos]),
    "t": float(wls.tvalues.iloc[idx_pos]),
    "p": float(wls.pvalues.iloc[idx_pos]),
    "ci_95": [float(ci_wls[0]), float(ci_wls[1])]
}

# Grouped Binomial and Quasi-Binomial
successes = edge["quick_pressures"].values
failures = (edge["pass_rush_opps"] - edge["quick_pressures"]).values
endog = np.column_stack([successes, failures])
glm_aug = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit()

b_glm = float(glm_aug.params.iloc[idx_pos])
se_glm = float(glm_aug.bse.iloc[idx_pos])
phi = float(glm_aug.pearson_chi2 / glm_aug.df_resid)
se_quasi = float(np.sqrt(phi) * se_glm)
t_quasi = b_glm / se_quasi
p_quasi_norm = float(2 * (1 - stats.norm.cdf(abs(t_quasi))))
p_quasi_t = float(2 * (1 - stats.t.cdf(abs(t_quasi), df=glm_aug.df_resid)))
t_crit = stats.t.ppf(0.975, df=glm_aug.df_resid)
ci_quasi_t = [float(np.exp(b_glm - t_crit * se_quasi)), float(np.exp(b_glm + t_crit * se_quasi))]

res["edge_rushers"]["quasi_binomial"] = {
    "pearson_chi2": float(glm_aug.pearson_chi2),
    "df_resid": int(glm_aug.df_resid),
    "dispersion_phi": phi,
    "coef": b_glm,
    "se_quasi": se_quasi,
    "t_stat": t_quasi,
    "p_norm": p_quasi_norm,
    "p_t24": p_quasi_t,
    "odds_ratio": float(np.exp(b_glm)),
    "ci_95_t24": ci_quasi_t
}

# GLM Robust sandwich
glm_hc_dict = {}
for cov_type in ["HC0", "HC1", "HC2", "HC3"]:
    glm_rob = sm.GLM(endog, X_aug, family=sm.families.Binomial()).fit(cov_type=cov_type)
    ci = np.exp(glm_rob.conf_int().iloc[idx_pos].values)
    glm_hc_dict[cov_type] = {
        "se": float(glm_rob.bse.iloc[idx_pos]),
        "z": float(glm_rob.tvalues.iloc[idx_pos]),
        "p": float(glm_rob.pvalues.iloc[idx_pos]),
        "or_ci_95": [float(ci[0]), float(ci[1])]
    }
res["edge_rushers"]["glm_robust_hc"] = glm_hc_dict

# Bootstrap 2000
np.random.seed(42)
n_boot = 2000
boot_betas = []
boot_delta_r2 = []
boot_failures = 0
N = len(edge)
for _ in range(n_boot):
    b_idx = np.random.choice(N, size=N, replace=True)
    b_df = edge.iloc[b_idx].copy()
    if b_df["hoop_max_centripetal_accel"].std() == 0 or b_df["ten_yd_split"].std() == 0:
        boot_failures += 1
        continue
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        b_df[col + "_z"] = (b_df[col] - b_df[col].mean()) / b_df[col].std()
    X_b_base = sm.add_constant(b_df[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z"]])
    X_b_aug = sm.add_constant(b_df[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
    y_b = b_df["quick_pressure_rate"]
    try:
        mb = sm.OLS(y_b, X_b_base).fit()
        ma = sm.OLS(y_b, X_b_aug).fit()
        if np.linalg.matrix_rank(X_b_aug) < 5:
            boot_failures += 1
            continue
        boot_betas.append(ma.params["hoop_max_centripetal_accel_z"])
        boot_delta_r2.append(ma.rsquared - mb.rsquared)
    except Exception:
        boot_failures += 1

boot_betas = np.array(boot_betas)
boot_delta_r2 = np.array(boot_delta_r2)
res["edge_rushers"]["bootstrap_2000"] = {
    "n_boot": n_boot,
    "successful_resamples": len(boot_betas),
    "failures": boot_failures,
    "failure_rate_pct": float(boot_failures / n_boot * 100),
    "beta_mean": float(np.mean(boot_betas)),
    "beta_se": float(np.std(boot_betas)),
    "beta_ci_95": [float(np.percentile(boot_betas, 2.5)), float(np.percentile(boot_betas, 97.5))],
    "beta_bootstrap_pvalue": float(2 * min(np.mean(boot_betas <= 0), np.mean(boot_betas > 0))),
    "delta_r2_mean": float(np.mean(boot_delta_r2)),
    "delta_r2_ci_95": [float(np.percentile(boot_delta_r2, 2.5)), float(np.percentile(boot_delta_r2, 97.5))]
}

with open("validation/validated_results.json", "w") as f:
    json.dump(res, f, indent=2)

print("Successfully enriched validation/validated_results.json with robust statistics!")
