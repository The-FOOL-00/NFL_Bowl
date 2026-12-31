import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

df = pd.read_csv("data/pass_rusher_with_game_tracking.csv")

print("=== PASS RUSHER WITH GAME TRACKING DATASET AUDIT ===")
print(f"Total rows: {len(df)}")
print(f"Columns: {df.columns.tolist()}")

edge_df = df[df["position_group"] == "EDGE"].dropna(subset=["hoop_max_centripetal_accel", "game_mean_centripetal_accel"]).copy()
print(f"\nQualified EDGE rushers with both Combine Hoop tracking and In-Game tracking: {len(edge_df)}")

# Correlation analysis
print("\n--- CORRELATION: COMBINE TRACKING vs IN-GAME TRACKING (EDGE RUSHERS) ---")
metrics = [
    "game_mean_centripetal_accel",
    "game_p90_centripetal_accel",
    "game_mean_curvature",
    "game_path_efficiency",
    "game_mean_speed",
    "quick_pressure_rate",
    "mean_get_off"
]

for m in metrics:
    corr_hoop = np.corrcoef(edge_df["hoop_max_centripetal_accel"], edge_df[m])[0, 1]
    corr_split = np.corrcoef(edge_df.dropna(subset=["ten_yd_split", m])["ten_yd_split"], edge_df.dropna(subset=["ten_yd_split", m])[m])[0, 1] if edge_df["ten_yd_split"].notna().sum() > 10 else np.nan
    print(f"  {m:30s} | Combine Hoop Bend: r = {corr_hoop:+.3f} | 10-Yd Split: r = {corr_split:+.3f}")

# Multiple regression: Predicting in-game centripetal acceleration from combine hoop bend
m_transfer = smf.ols(
    "game_mean_centripetal_accel ~ hoop_max_centripetal_accel + ten_yd_split + combine_weight",
    data=edge_df
).fit()

print("\n--- DIRECT KINEMATIC TRANSFER REGRESSION ---")
print("Dependent Variable: In-Game Mean Centripetal Acceleration")
print(m_transfer.summary().tables[1])
print(f"R-squared: {m_transfer.rsquared:.4f}, p-value: {m_transfer.pvalues['hoop_max_centripetal_accel']:.4f}")

# Top players in Combine Bend vs In-Game Bend
print("\nTop 10 EDGE Rushers by In-Game Centripetal Acceleration:")
print(edge_df.sort_values("game_mean_centripetal_accel", ascending=False)[[
    "display_name", "draft_year", "hoop_max_centripetal_accel", "game_mean_centripetal_accel", "game_path_efficiency", "quick_pressure_rate"
]].head(10).to_string(index=False))
