import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

from test_edge_rusher_signal import merged_dl

# Differentiate Edge Rushers vs Interior Defensive Linemen
merged_dl["position_group"] = merged_dl["nfl_position"].map({
    "DE": "EDGE",
    "OLB": "EDGE",
    "DT": "INTERIOR",
    "NT": "INTERIOR"
})

print("=== EDGE RUSHERS ONLY (DE / OLB) ===")
edge_df = merged_dl[merged_dl["position_group"] == "EDGE"].copy()
print(f"Edge rushers count: {len(edge_df)}")

# Correlation for Edge rushers
for col in ["ten_yd_split", "forty", "mean_centripetal_accel", "combine_weight"]:
    valid = edge_df.dropna(subset=[col, "quick_pressure_rate"])
    corr = np.corrcoef(valid[col], valid["quick_pressure_rate"])[0, 1]
    print(f"  EDGE correlation {col} with quick_pressure_rate: r = {corr:.3f} (N={len(valid)})")

# Regression for EDGE rushers
m_edge_base = smf.ols("quick_pressure_rate ~ ten_yd_split + combine_weight + draft_overall_pick", data=edge_df).fit()
m_edge_aug = smf.ols("quick_pressure_rate ~ ten_yd_split + combine_weight + draft_overall_pick + mean_centripetal_accel", data=edge_df).fit()

print("\n--- Edge Rushers Baseline Model ---")
print(m_edge_base.summary().tables[1])
print(f"R-squared: {m_edge_base.rsquared:.4f}, Adj R2: {m_edge_base.rsquared_adj:.4f}")

print("\n--- Edge Rushers Augmented Model (Adding Hoop Bend) ---")
print(m_edge_aug.summary().tables[1])
print(f"R-squared: {m_edge_aug.rsquared:.4f}, Adj R2: {m_edge_aug.rsquared_adj:.4f}")

print("\n=== INTERIOR DEFENSIVE LINEMEN (DT / NT) ===")
int_df = merged_dl[merged_dl["position_group"] == "INTERIOR"].copy()
print(f"Interior linemen count: {len(int_df)}")
for col in ["ten_yd_split", "forty", "mean_centripetal_accel", "combine_weight"]:
    valid = int_df.dropna(subset=[col, "quick_pressure_rate"])
    corr = np.corrcoef(valid[col], valid["quick_pressure_rate"])[0, 1]
    print(f"  INTERIOR correlation {col} with quick_pressure_rate: r = {corr:.3f} (N={len(valid)})")
