import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

# Load datasets
kin = pd.read_csv("data/player_route_kinematics.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

# Merge Combine testing data with route kinematics
prospect_metrics = kin.merge(
    combine[["nfl_id", "forty", "ten_yd_split", "three_cone", "short_shuttle", "vertical", "broad_jump", "combine_weight", "combine_height"]],
    on="nfl_id",
    how="left"
)

# Impute draft_overall_pick for UDFAs (assign 260)
prospect_metrics["draft_overall_pick_imputed"] = prospect_metrics["draft_overall_pick"].fillna(260)

# Merge onto plays
merged = pp.merge(prospect_metrics, on="nfl_id", how="inner")

# Filter complete cases for the core columns
required_cols = [
    "separation_at_pass_forward", "cushion", "forty", "draft_overall_pick_imputed",
    "mean_burst", "mean_retention", "mean_decel", "route_ran", "team_coverage_man_zone", "nfl_id"
]
df = merged.dropna(subset=required_cols).copy()

# Standardize features
features_to_scale = ["mean_burst", "mean_retention", "mean_decel", "forty", "cushion", "draft_overall_pick_imputed"]
for f in features_to_scale:
    df[f"{f}_z"] = (df[f] - df[f].mean()) / df[f].std()

print(f"Total analyzed NFL routes: {len(df):,}")
print(f"Unique receivers analyzed: {df['nfl_id'].nunique()}")

print("\n--- MODEL 1: Conventional Scouting Baseline ---")
base_formula = "separation_at_pass_forward ~ cushion_z + forty_z + draft_overall_pick_imputed_z + C(route_ran) + C(team_coverage_man_zone)"
model_base = smf.ols(base_formula, data=df).fit(cov_type="cluster", cov_kwds={"groups": df["nfl_id"]})
print(model_base.summary().tables[1])
print(f"R-squared: {model_base.rsquared:.4f}, AIC: {model_base.aic:,.1f}")

print("\n--- MODEL 2: Augmented with Combine Route Kinematics ---")
aug_formula = "separation_at_pass_forward ~ cushion_z + forty_z + draft_overall_pick_imputed_z + mean_burst_z + mean_retention_z + C(route_ran) + C(team_coverage_man_zone)"
model_aug = smf.ols(aug_formula, data=df).fit(cov_type="cluster", cov_kwds={"groups": df["nfl_id"]})
print(model_aug.summary().tables[1])
print(f"R-squared: {model_aug.rsquared:.4f}, AIC: {model_aug.aic:,.1f}")

print("\n--- MODEL 3: Stratified by Coverage Scheme ---")
df_man = df[df["team_coverage_man_zone"] == "MAN_COVERAGE"].copy()
df_zone = df[df["team_coverage_man_zone"] == "ZONE_COVERAGE"].copy()

m_man = smf.ols("separation_at_pass_forward ~ cushion_z + forty_z + mean_burst_z + mean_retention_z + C(route_ran)", data=df_man).fit(cov_type="cluster", cov_kwds={"groups": df_man["nfl_id"]})
m_zone = smf.ols("separation_at_pass_forward ~ cushion_z + forty_z + mean_burst_z + mean_retention_z + C(route_ran)", data=df_zone).fit(cov_type="cluster", cov_kwds={"groups": df_zone["nfl_id"]})

print("MAN COVERAGE (N = {:d} routes, {:d} players):".format(len(df_man), df_man["nfl_id"].nunique()))
print(f"  Exit Burst: coeff = {m_man.params['mean_burst_z']:.4f}, t = {m_man.tvalues['mean_burst_z']:.2f}, p = {m_man.pvalues['mean_burst_z']:.4f}")
print(f"  Apex Retention: coeff = {m_man.params['mean_retention_z']:.4f}, t = {m_man.tvalues['mean_retention_z']:.2f}, p = {m_man.pvalues['mean_retention_z']:.4f}")
print(f"  40-yd Dash: coeff = {m_man.params['forty_z']:.4f}, t = {m_man.tvalues['forty_z']:.2f}, p = {m_man.pvalues['forty_z']:.4f}")

print("\nZONE COVERAGE (N = {:d} routes, {:d} players):".format(len(df_zone), df_zone["nfl_id"].nunique()))
print(f"  Exit Burst: coeff = {m_zone.params['mean_burst_z']:.4f}, t = {m_zone.tvalues['mean_burst_z']:.2f}, p = {m_zone.pvalues['mean_burst_z']:.4f}")
print(f"  Apex Retention: coeff = {m_zone.params['mean_retention_z']:.4f}, t = {m_zone.tvalues['mean_retention_z']:.2f}, p = {m_zone.pvalues['mean_retention_z']:.4f}")
print(f"  40-yd Dash: coeff = {m_zone.params['forty_z']:.4f}, t = {m_zone.tvalues['forty_z']:.2f}, p = {m_zone.pvalues['forty_z']:.4f}")

# 3-cone test
df_cone = df.dropna(subset=["three_cone"]).copy()
df_cone["three_cone_z"] = (df_cone["three_cone"] - df_cone["three_cone"].mean()) / df_cone["three_cone"].std()
print("\n--- 3-CONE HEAD-TO-HEAD SUBSAMPLE (N = {:d} routes, {:d} players) ---".format(len(df_cone), df_cone["nfl_id"].nunique()))
m_cone_test = smf.ols("separation_at_pass_forward ~ cushion_z + forty_z + three_cone_z + mean_burst_z + C(route_ran) + C(team_coverage_man_zone)", data=df_cone).fit(cov_type="cluster", cov_kwds={"groups": df_cone["nfl_id"]})
print(f"  Three-Cone: coeff = {m_cone_test.params['three_cone_z']:.4f}, p = {m_cone_test.pvalues['three_cone_z']:.4f}")
print(f"  Sensor Exit Burst: coeff = {m_cone_test.params['mean_burst_z']:.4f}, p = {m_cone_test.pvalues['mean_burst_z']:.4f}")
