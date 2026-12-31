"""
scratch/opportunity_threshold_sensitivity.py
Sensitivity Analysis Across Alternative Minimum Pass-Rush-Opportunity Thresholds
NFL Big Data Bowl 2027: Quantifying the Arc
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.metrics import mean_squared_error

# Load master dataset
df = pd.read_csv("data/pass_rusher_full_dataset.csv")

thresholds = [10, 15, 20, 25, 30, 40, 50]
results = []

print("="*100)
print("PREDECLARED SENSITIVITY ANALYSIS: MINIMUM PASS-RUSH OPPORTUNITY THRESHOLDS (CANDIDATE 2A)")
print("="*100)

for thresh in thresholds:
    cohort = df[
        (df["position_group"] == "EDGE") &
        (df["pass_rush_opps"] >= thresh) &
        df["ten_yd_split"].notna() &
        df["hoop_max_centripetal_accel"].notna()
    ].copy()
    
    n_athletes = len(cohort)
    if n_athletes < 10:
        continue
        
    tot_opps = cohort["pass_rush_opps"].sum()
    tot_qp = cohort["quick_pressures"].sum()
    dy_counts = cohort["draft_year"].value_counts().to_dict()
    
    # Within-sample standardization
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        cohort[col + "_z"] = (cohort[col] - cohort[col].mean()) / cohort[col].std()
        
    # Baseline & Augmented OLS
    m_base = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=cohort).fit()
    m_aug = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=cohort).fit()
    f_comp = m_aug.compare_f_test(m_base)
    
    # HC3 Robust Standard Errors
    X_aug = sm.add_constant(cohort[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
    y = cohort["quick_pressure_rate"]
    raw_aug = sm.OLS(y, X_aug).fit()
    hc3 = raw_aug.get_robustcov_results(cov_type="HC3")
    
    beta = float(m_aug.params["hoop_max_centripetal_accel_z"])
    se_ols = float(m_aug.bse["hoop_max_centripetal_accel_z"])
    t_ols = float(m_aug.tvalues["hoop_max_centripetal_accel_z"])
    p_ols = float(m_aug.pvalues["hoop_max_centripetal_accel_z"])
    
    se_hc3 = float(hc3.bse[4])
    t_hc3 = float(hc3.tvalues[4])
    p_hc3 = float(hc3.pvalues[4])
    ci_low = float(hc3.conf_int()[4, 0])
    ci_high = float(hc3.conf_int()[4, 1])
    
    # Leave-One-Draft-Year-Out (LODYO) Cross-Validation
    lodyo_res = {}
    preds_b, preds_a, actuals = [], [], []
    for dy in [2023, 2024, 2025]:
        train = cohort[cohort["draft_year"] != dy]
        test = cohort[cohort["draft_year"] == dy]
        if len(test) == 0 or len(train) < 6:
            continue
        mb = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=train).fit()
        ma = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=train).fit()
        
        y_test = test["quick_pressure_rate"]
        pb = mb.predict(test)
        pa = ma.predict(test)
        
        rmse_b = np.sqrt(mean_squared_error(y_test, pb))
        rmse_a = np.sqrt(mean_squared_error(y_test, pa))
        preds_b.extend(pb)
        preds_a.extend(pa)
        actuals.extend(y_test)
        lodyo_res[dy] = (rmse_b, rmse_a, (rmse_b - rmse_a) / rmse_b * 100.0)
        
    agg_rmse_b = np.sqrt(mean_squared_error(actuals, preds_b))
    agg_rmse_a = np.sqrt(mean_squared_error(actuals, preds_a))
    agg_imp = (agg_rmse_b - agg_rmse_a) / agg_rmse_b * 100.0
    
    results.append({
        "threshold": thresh,
        "n_athletes": n_athletes,
        "total_opps": tot_opps,
        "total_qp": tot_qp,
        "base_r2": m_base.rsquared,
        "aug_r2": m_aug.rsquared,
        "delta_r2": m_aug.rsquared - m_base.rsquared,
        "f_stat": f_comp[0],
        "p_f": f_comp[1],
        "beta": beta,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "p_ols": p_ols,
        "se_hc3": se_hc3,
        "p_hc3": p_hc3,
        "lodyo_2023_imp": lodyo_res.get(2023, (0, 0, np.nan))[2],
        "lodyo_2024_imp": lodyo_res.get(2024, (0, 0, np.nan))[2],
        "lodyo_2025_imp": lodyo_res.get(2025, (0, 0, np.nan))[2],
        "lodyo_agg_imp": agg_imp
    })

res_df = pd.DataFrame(results)

print("\n" + res_df[[
    "threshold", "n_athletes", "total_opps", "total_qp",
    "aug_r2", "delta_r2", "beta", "ci_low", "ci_high", "p_ols", "p_hc3", "lodyo_agg_imp"
]].to_string(index=False))

print("\n\nLODYO BY DRAFT YEAR ACROSS THRESHOLDS:")
print(res_df[[
    "threshold", "n_athletes", "lodyo_2023_imp", "lodyo_2024_imp", "lodyo_2025_imp", "lodyo_agg_imp"
]].to_string(index=False))
