import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

kin = pd.read_csv("data/player_route_kinematics.csv")
combine = pd.read_csv("data/combine_results.csv")
pp = pd.read_csv("data/player_play.csv", low_memory=False)

prospect_metrics = kin.merge(
    combine[["nfl_id", "forty", "ten_yd_split", "three_cone", "short_shuttle", "combine_weight", "combine_height"]],
    on="nfl_id",
    how="left"
)

df = pp.merge(prospect_metrics, on="nfl_id", how="inner")

cutting_routes = ["SLANT", "OUT", "CORNER", "IN"]
cutting_df = df[
    df["route_ran"].isin(cutting_routes) &
    df["separation_at_pass_forward"].notna() &
    df["cushion"].notna() &
    df["forty"].notna() &
    df["team_coverage_man_zone"].notna()
].copy()

# Add apex speed and entry speed to player kinematics
# Let's see correlation between metrics
for col in ["mean_apex_speed", "mean_entry_speed", "mean_retention", "mean_burst", "mean_decel", "forty", "cushion"]:
    if col in cutting_df.columns:
        cutting_df[f"{col}_z"] = (cutting_df[col] - cutting_df[col].mean()) / cutting_df[col].std()

man_cut = cutting_df[cutting_df["team_coverage_man_zone"] == "MAN_COVERAGE"].copy()

print("--- MAN COVERAGE: TESTING MULTIPLE KINEMATIC COMPONENTS ---")
m1 = smf.ols("separation_at_pass_forward ~ cushion_z + forty_z + mean_apex_speed_z + C(route_ran)", data=man_cut).fit(cov_type="cluster", cov_kwds={"groups": man_cut["nfl_id"]})
print("\nApex Speed Model:")
print(m1.summary().tables[1])

m2 = smf.ols("separation_at_pass_forward ~ cushion_z + forty_z + mean_entry_speed_z + C(route_ran)", data=man_cut).fit(cov_type="cluster", cov_kwds={"groups": man_cut["nfl_id"]})
print("\nEntry Speed Model:")
print(m2.summary().tables[1])

m3 = smf.ols("separation_at_pass_forward ~ cushion_z + forty_z + mean_decel_z + C(route_ran)", data=man_cut).fit(cov_type="cluster", cov_kwds={"groups": man_cut["nfl_id"]})
print("\nDeceleration Rate Model:")
print(m3.summary().tables[1])
