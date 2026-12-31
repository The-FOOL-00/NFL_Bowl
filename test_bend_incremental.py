import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

# Re-run combined test on DL quick pressure rate
from test_edge_rusher_signal import merged_dl

print("=== MULTIPLE REGRESSION: PREDICTING QUICK PRESSURE RATE (<2.5s) ===")
# Model 1: Baseline Scouting (Weight + 10-yard split + draft pick)
m_base = smf.ols("quick_pressure_rate ~ ten_yd_split + combine_weight + draft_overall_pick", data=merged_dl).fit()
print("\n--- Model 1: Baseline Scouting ---")
print(m_base.summary().tables[1])
print(f"R-squared: {m_base.rsquared:.4f}, Adj R2: {m_base.rsquared_adj:.4f}")

# Model 2: Adding Hoop Centripetal Acceleration (The "Bend" Metric)
m_aug = smf.ols("quick_pressure_rate ~ ten_yd_split + combine_weight + draft_overall_pick + mean_centripetal_accel", data=merged_dl).fit()
print("\n--- Model 2: Augmented with Hoop Centripetal Accel (Bend) ---")
print(m_aug.summary().tables[1])
print(f"R-squared: {m_aug.rsquared:.4f}, Adj R2: {m_aug.rsquared_adj:.4f}")

# Check correlation between centripetal accel and 10-yd split
corr = np.corrcoef(merged_dl.dropna(subset=["mean_centripetal_accel", "ten_yd_split"])["mean_centripetal_accel"], merged_dl.dropna(subset=["mean_centripetal_accel", "ten_yd_split"])["ten_yd_split"])[0, 1]
print(f"\nCorrelation between Hoop Bend (Centripetal Accel) and 10-yd split: r = {corr:.3f}")
