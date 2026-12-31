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

# Merge with player_play
df = pp.merge(prospect_metrics, on="nfl_id", how="inner")

# Check cutting routes only
cutting_routes = ["SLANT", "OUT", "CORNER", "IN"]
cutting_df = df[
    df["route_ran"].isin(cutting_routes) &
    df["separation_at_pass_forward"].notna() &
    df["cushion"].notna() &
    df["forty"].notna() &
    df["team_coverage_man_zone"].notna()
].copy()

print(f"Total snaps with clean cutting routes: {len(cutting_df):,}")

# Standardize
for col in ["mean_burst", "mean_retention", "mean_decel", "forty", "cushion"]:
    cutting_df[f"{col}_z"] = (cutting_df[col] - cutting_df[col].mean()) / cutting_df[col].std()

m_cut = smf.ols(
    "separation_at_pass_forward ~ cushion_z + forty_z + mean_burst_z + mean_retention_z + C(route_ran) + C(team_coverage_man_zone)",
    data=cutting_df
).fit(cov_type="cluster", cov_kwds={"groups": cutting_df["nfl_id"]})

print("\n--- CUTTING ROUTES ONLY (SLANT, OUT, CORNER, IN) ---")
print(m_cut.summary().tables[1])

# Check MAN COVERAGE on CUTTING ROUTES (the purest test of WR vs DB 1-on-1 cut winning)
man_cut = cutting_df[cutting_df["team_coverage_man_zone"] == "MAN_COVERAGE"].copy()
print(f"\n--- MAN COVERAGE ON CUTTING ROUTES (N = {len(man_cut):,} routes, {man_cut['nfl_id'].nunique()} receivers) ---")
m_man_cut = smf.ols(
    "separation_at_pass_forward ~ cushion_z + forty_z + mean_burst_z + mean_retention_z + C(route_ran)",
    data=man_cut
).fit(cov_type="cluster", cov_kwds={"groups": man_cut["nfl_id"]})
print(m_man_cut.summary().tables[1])

# Check TARGETED PLAYS and YAC
targeted_catches = df[
    (df["target"] == True) &
    df["yards_after_catch"].notna() &
    df["expected_yards_after_catch"].notna() &
    df["forty"].notna() &
    df["mean_burst"].notna()
].copy()
targeted_catches["yac_over_expected"] = targeted_catches["yards_after_catch"] - targeted_catches["expected_yards_after_catch"]
print(f"\n--- YAC OVER EXPECTED ON TARGETS (N = {len(targeted_catches):,} catches, {targeted_catches['nfl_id'].nunique()} receivers) ---")
for col in ["mean_burst", "mean_retention", "forty"]:
    targeted_catches[f"{col}_z"] = (targeted_catches[col] - targeted_catches[col].mean()) / targeted_catches[col].std()

m_yac = smf.ols(
    "yac_over_expected ~ forty_z + mean_burst_z + mean_retention_z",
    data=targeted_catches
).fit(cov_type="cluster", cov_kwds={"groups": targeted_catches["nfl_id"]})
print(m_yac.summary().tables[1])
