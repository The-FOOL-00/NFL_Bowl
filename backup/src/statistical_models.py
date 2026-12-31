"""
statistical_models.py
Executes econometric and statistical models testing the incremental predictive power
of sensor-derived pass-rush peak bend (max centripetal acceleration) over traditional
scouting stopwatches, weight, and draft pedigree.
"""

import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
from sklearn.model_selection import KFold
from sklearn.metrics import mean_squared_error, r2_score

def run_models(dataset_path: str = "data/pass_rusher_full_dataset.csv"):
    df = pd.read_csv(dataset_path)
    
    # Restrict to players with valid hoop kinematics and pass-rush snaps
    df_valid = df[
        (df["pass_rush_snaps"] >= 20) &
        df["hoop_max_centripetal_accel"].notna()
    ].copy()
    
    print(f"Total qualified pass-rushers (>=20 snaps + tracked hoop): {len(df_valid)}")
    print(f"Breakdown by group: {df_valid['position_group'].value_counts().to_dict()}")
    
    results = {}
    
    # -----------------------------------------------------------------
    # MODEL 1: EDGE RUSHERS QUICK PRESSURE RATE (<2.5s)
    # -----------------------------------------------------------------
    edge_df = df_valid[df_valid["position_group"] == "EDGE"].copy()
    
    # Scale variables for standardized effect sizes
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        edge_df[f"{col}_z"] = (edge_df[col] - edge_df[col].mean()) / edge_df[col].std()
        
    edge_clean = edge_df.dropna(subset=["ten_yd_split_z", "hoop_max_centripetal_accel_z", "quick_pressure_rate"]).copy()
    
    m1_base = smf.ols(
        "quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z",
        data=edge_clean
    ).fit()
    
    m1_aug = smf.ols(
        "quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z",
        data=edge_clean
    ).fit()
    
    results["edge_baseline"] = m1_base
    results["edge_augmented"] = m1_aug
    
    print("\n" + "="*70)
    print("MODEL 1: EDGE RUSHERS QUICK PRESSURE RATE (<2.5s)")
    print("="*70)
    print(f"Sample size: N = {len(edge_clean)} EDGE rushers")
    print(f"Baseline R2: {m1_base.rsquared:.4f} (Adj R2: {m1_base.rsquared_adj:.4f})")
    print(f"Augmented R2: {m1_aug.rsquared:.4f} (Adj R2: {m1_aug.rsquared_adj:.4f})")
    f_test = m1_aug.compare_f_test(m1_base)
    print(f"F-statistic for Peak Bend addition: F = {f_test[0]:.2f}, p-value = {f_test[1]:.4f}")
    print("\nBaseline Model Coefficients:")
    print(m1_base.summary().tables[1])
    print("\nAugmented Model Coefficients (Peak Bend Added):")
    print(m1_aug.summary().tables[1])
    
    # -----------------------------------------------------------------
    # MODEL 2: INTERIOR DEFENSIVE LINEMEN (CONTRASTIVE GROUP)
    # -----------------------------------------------------------------
    int_df = df_valid[df_valid["position_group"] == "INTERIOR"].copy()
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        int_df[f"{col}_z"] = (int_df[col] - int_df[col].mean()) / int_df[col].std()
        
    int_clean = int_df.dropna(subset=["ten_yd_split_z", "hoop_max_centripetal_accel_z", "quick_pressure_rate"]).copy()
    
    m2_base = smf.ols(
        "quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z",
        data=int_clean
    ).fit()
    
    m2_aug = smf.ols(
        "quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z",
        data=int_clean
    ).fit()
    
    results["interior_baseline"] = m2_base
    results["interior_augmented"] = m2_aug
    
    print("\n" + "="*70)
    print("MODEL 2: INTERIOR DEFENSIVE LINEMEN (CONTRASTIVE GROUP)")
    print("="*70)
    print(f"Sample size: N = {len(int_clean)} Interior DL")
    print(f"Baseline R2: {m2_base.rsquared:.4f} (Adj R2: {m2_base.rsquared_adj:.4f})")
    print(f"Augmented R2: {m2_aug.rsquared:.4f} (Adj R2: {m2_aug.rsquared_adj:.4f})")
    print("\nInterior Augmented Model Coefficients:")
    print(m2_aug.summary().tables[1])
    
    # -----------------------------------------------------------------
    # MODEL 3: 5-FOLD CROSS-VALIDATION
    # -----------------------------------------------------------------
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    base_preds, aug_preds, actuals = [], [], []
    
    for train_idx, test_idx in kf.split(edge_clean):
        train = edge_clean.iloc[train_idx]
        test = edge_clean.iloc[test_idx]
        
        m_b = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=train).fit()
        m_a = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=train).fit()
        
        base_preds.extend(m_b.predict(test))
        aug_preds.extend(m_a.predict(test))
        actuals.extend(test["quick_pressure_rate"])
        
    mse_base = mean_squared_error(actuals, base_preds)
    mse_aug = mean_squared_error(actuals, aug_preds)
    
    print("\n" + "="*70)
    print("5-FOLD CROSS VALIDATION (OUT-OF-SAMPLE TEST ON EDGE RUSHERS)")
    print("="*70)
    print(f"Baseline Out-of-Sample RMSE: {np.sqrt(mse_base):.5f}")
    print(f"Augmented (Peak Bend) Out-of-Sample RMSE: {np.sqrt(mse_aug):.5f}")
    improvement = (1 - np.sqrt(mse_aug) / np.sqrt(mse_base)) * 100
    print(f"Out-of-sample RMSE improvement: {improvement:+.2f}%")
    
    return results

if __name__ == "__main__":
    run_models()
