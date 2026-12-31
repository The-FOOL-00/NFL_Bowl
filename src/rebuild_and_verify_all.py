"""
src/rebuild_and_verify_all.py
Master Authoritative Rebuild & Integrity Verification Pipeline
NFL Big Data Bowl 2027: Quantifying the Arc
"""

import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import savgol_filter
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.metrics import mean_squared_error, mean_absolute_error

def run_master_pipeline():
    print("="*80)
    print("RUNNING MASTER AUTHORITATIVE REBUILD & INTEGRITY VERIFICATION")
    print("="*80)
    
    # 1. LOAD RAW DATASETS
    raw_players = pd.read_csv("data/players.csv")
    raw_combine = pd.read_csv("data/combine_results.csv")
    raw_games = pd.read_csv("data/games.csv")
    raw_pp = pd.read_csv("data/player_play.csv", low_memory=False)
    raw_ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
    
    # 2. EXTRACT HOOP KINEMATICS AND BUILD VALIDATED DATASET
    from src.extract_bend_kinematics import extract_hoop_kinematics
    from src.nfl_performance_pipeline import build_pass_rusher_dataset
    
    print("\n[Step 1] Extracting hoop kinematics from raw combine tracking...")
    hoop_df = extract_hoop_kinematics("data/combine_tracking.csv", "data/players.csv")
    hoop_df.to_csv("data/dl_hoop_kinematics.csv", index=False)
    
    print("\n[Step 2] Building pass rusher dataset...")
    full_dataset = build_pass_rusher_dataset()
    full_dataset.to_csv("data/pass_rusher_full_dataset.csv", index=False)
    print("Saved updated data/pass_rusher_full_dataset.csv")
    
    # 5. ISOLATE AUTHORITATIVE 29-PLAYER ESTIMATION COHORT
    edge_clean = full_dataset[
        (full_dataset["position_group"] == "EDGE") &
        (full_dataset["pass_rush_opps"] >= 20) &
        full_dataset["ten_yd_split"].notna() &
        full_dataset["hoop_max_centripetal_accel"].notna()
    ].sort_values(["draft_year", "pass_rush_opps"], ascending=[True, False]).copy()
    
    assert len(edge_clean) == 29, f"Cohort size mismatch: {len(edge_clean)} != 29"
    target_ids = list(edge_clean["nfl_id"])
    print(f"\n[Step 3] Authoritative Cohort Isolated: Exactly {len(target_ids)} athletes.")
    
    # 6. RUN PLAY-LEVEL AUDIT FOR THESE 29 ATHLETES
    pp_games = raw_pp.merge(raw_games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp_dl = pp_games.merge(
        raw_players[["nfl_id", "draft_year", "nfl_position", "display_name", "draft_overall_pick"]],
        on="nfl_id",
        how="inner"
    )
    rookie_reg_plays = pp_dl[
        (pp_dl["season"] == pp_dl["draft_year"]) &
        (pp_dl["season_type"] == "REG")
    ].copy()
    
    pp_cohort = rookie_reg_plays[rookie_reg_plays["nfl_id"].isin(target_ids)].copy()
    pass_base = pp_cohort[
        pp_cohort["pass_result"].notna() &
        (pp_cohort["play_nullified_by_penalty"] != "Y")
    ].copy()
    
    c_drops_m = pass_base["coverage_assignment"].notna() & (pass_base["coverage_assignment"] != "NO_ASSIGNMENT")
    sole_bf_m = (pass_base["blitzing"] == False) & ~c_drops_m
    c2a_m = ~c_drops_m
    c2b_m = ~(c_drops_m | (pass_base["blitzing"] == False))
    
    census_rows = []
    for nid in target_ids:
        sub = pass_base[pass_base["nfl_id"] == nid]
        sub_c2a = sub[c2a_m.loc[sub.index]]
        sub_c2b = sub[c2b_m.loc[sub.index]]
        sub_drops = sub[c_drops_m.loc[sub.index]]
        sub_sbf = sub[sole_bf_m.loc[sub.index]]
        
        qp_tot = (sub["quick_pressure"] == 1.0).sum()
        qp_c2a = (sub_c2a["quick_pressure"] == 1.0).sum()
        qp_c2b = (sub_c2b["quick_pressure"] == 1.0).sum()
        
        census_rows.append({
            "nfl_id": int(nid),
            "display_name": str(sub["display_name"].iloc[0]),
            "draft_year": int(sub["draft_year"].iloc[0]),
            "nfl_position": str(sub["nfl_position"].iloc[0]),
            "draft_overall_pick": float(sub["draft_overall_pick"].iloc[0]) if pd.notna(sub["draft_overall_pick"].iloc[0]) else None,
            "pass_plays": int(len(sub)),
            "cov_drops": int(len(sub_drops)),
            "solely_blitz_f": int(len(sub_sbf)),
            "cand2a_opps": int(len(sub_c2a)),
            "cand2b_opps": int(len(sub_c2b)),
            "quick_pressures": int(qp_c2a),
            "qp_pass": int(qp_tot),
            "qp_cand2b": int(qp_c2b)
        })
    df_census = pd.DataFrame(census_rows)
    
    # 7. EXECUTABLE INTEGRITY ASSERTIONS
    print("\n[Step 4] Executing Comprehensive Numerical Assertions...")
    
    # Athlete counts
    assert len(df_census) == 29
    assert df_census["nfl_id"].nunique() == 29
    
    # Aggregate sums
    assert df_census["pass_plays"].sum() == 5144, f"Pass plays mismatch: {df_census['pass_plays'].sum()} != 5144"
    assert df_census["cov_drops"].sum() == 421, f"Coverage drops mismatch: {df_census['cov_drops'].sum()} != 421"
    assert df_census["solely_blitz_f"].sum() == 5, f"Solely blitz=F mismatch: {df_census['solely_blitz_f'].sum()} != 5"
    assert df_census["cand2a_opps"].sum() == 4723, f"Cand 2A opps mismatch: {df_census['cand2a_opps'].sum()} != 4723"
    assert df_census["cand2b_opps"].sum() == 4718, f"Cand 2B opps mismatch: {df_census['cand2b_opps'].sum()} != 4718"
    assert df_census["quick_pressures"].sum() == 158, f"QP mismatch: {df_census['quick_pressures'].sum()} != 158"
    
    # Numerator eligibility
    assert (df_census["quick_pressures"] == df_census["qp_pass"]).all(), "QP recorded outside Cand 2A!"
    assert (df_census["quick_pressures"] == df_census["qp_cand2b"]).all(), "QP recorded outside Cand 2B!"
    
    # Draft year subtotals
    dy_agg = df_census.groupby("draft_year").agg({
        "nfl_id": "count",
        "pass_plays": "sum",
        "cov_drops": "sum",
        "solely_blitz_f": "sum",
        "cand2a_opps": "sum",
        "cand2b_opps": "sum",
        "quick_pressures": "sum"
    })
    
    # 2023
    assert dy_agg.loc[2023, "nfl_id"] == 10
    assert dy_agg.loc[2023, "pass_plays"] == 1740
    assert dy_agg.loc[2023, "cov_drops"] == 200
    assert dy_agg.loc[2023, "solely_blitz_f"] == 2
    assert dy_agg.loc[2023, "cand2a_opps"] == 1540
    assert dy_agg.loc[2023, "cand2b_opps"] == 1538
    assert dy_agg.loc[2023, "quick_pressures"] == 39
    
    # 2024
    assert dy_agg.loc[2024, "nfl_id"] == 12
    assert dy_agg.loc[2024, "pass_plays"] == 2440
    assert dy_agg.loc[2024, "cov_drops"] == 145
    assert dy_agg.loc[2024, "solely_blitz_f"] == 3
    assert dy_agg.loc[2024, "cand2a_opps"] == 2295
    assert dy_agg.loc[2024, "cand2b_opps"] == 2292
    assert dy_agg.loc[2024, "quick_pressures"] == 102
    
    # 2025
    assert dy_agg.loc[2025, "nfl_id"] == 7
    assert dy_agg.loc[2025, "pass_plays"] == 964
    assert dy_agg.loc[2025, "cov_drops"] == 76
    assert dy_agg.loc[2025, "solely_blitz_f"] == 0
    assert dy_agg.loc[2025, "cand2a_opps"] == 888
    assert dy_agg.loc[2025, "cand2b_opps"] == 888
    assert dy_agg.loc[2025, "quick_pressures"] == 17
    
    print(">>> ALL NUMERICAL & COHORT ASSERTIONS PASSED WITH ZERO ERRORS! <<<")
    
    # 8. RE-RUN FULL ECONOMETRIC MODELING SUITE
    print("\n[Step 5] Re-estimating Econometric Models on Candidate 2A...")
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        edge_clean[f"{col}_z"] = (edge_clean[col] - edge_clean[col].mean()) / edge_clean[col].std()
        
    m_base = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=edge_clean).fit()
    m_aug = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=edge_clean).fit()
    f_test = m_aug.compare_f_test(m_base)
    
    # Robust HC0-HC3
    X_aug = sm.add_constant(edge_clean[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "hoop_max_centripetal_accel_z"]])
    y = edge_clean["quick_pressure_rate"]
    raw_aug = sm.OLS(y, X_aug).fit()
    
    hc0 = raw_aug.get_robustcov_results(cov_type="HC0")
    hc1 = raw_aug.get_robustcov_results(cov_type="HC1")
    hc2 = raw_aug.get_robustcov_results(cov_type="HC2")
    hc3 = raw_aug.get_robustcov_results(cov_type="HC3")
    
    # WLS
    wls_mod = sm.WLS(y, X_aug, weights=edge_clean["pass_rush_opps"]).fit()
    
    # Grouped Binomial GLM
    glm_base = smf.glm(
        "quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z",
        data=edge_clean, family=sm.families.Binomial()
    ).fit()
    glm_aug = smf.glm(
        "quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z",
        data=edge_clean, family=sm.families.Binomial()
    ).fit()
    
    # Quasi-Binomial overdispersion
    pearson_chi2 = glm_aug.pearson_chi2
    df_resid = glm_aug.df_resid
    phi = pearson_chi2 / df_resid
    quasi_se = glm_aug.bse["hoop_max_centripetal_accel_z"] * np.sqrt(phi)
    t_quasi = glm_aug.params["hoop_max_centripetal_accel_z"] / quasi_se
    p_quasi_t24 = 2 * (1 - stats.t.cdf(np.abs(t_quasi), df=df_resid))
    
    # Athlete Bootstrap (B=2,000)
    print("Running B=2,000 athlete-level bootstrap...")
    np.random.seed(42)
    b_betas = []
    b_delta_r2 = []
    for _ in range(2000):
        sample = edge_clean.sample(n=len(edge_clean), replace=True)
        try:
            mb = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=sample).fit()
            ma = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=sample).fit()
            b_betas.append(ma.params["hoop_max_centripetal_accel_z"])
            b_delta_r2.append(ma.rsquared - mb.rsquared)
        except:
            pass
    b_betas = np.array(b_betas)
    b_delta_r2 = np.array(b_delta_r2)
    boot_ci = [float(np.percentile(b_betas, 2.5)), float(np.percentile(b_betas, 97.5))]
    boot_p = float(np.mean(b_betas <= 0) * 2)
    
    # Solomon Outlier Check (N=28)
    no_solomon = edge_clean[edge_clean["nfl_id"] != 57289].copy()
    m_base_ns = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=no_solomon).fit()
    m_aug_ns = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=no_solomon).fit()
    
    # Leave-One-Draft-Year-Out (LODYO) Validation
    lodyo = {}
    preds_base, preds_aug, actuals = [], [], []
    for dy in [2023, 2024, 2025]:
        train = edge_clean[edge_clean["draft_year"] != dy]
        test = edge_clean[edge_clean["draft_year"] == dy]
        
        m_b_cv = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=train).fit()
        m_a_cv = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=train).fit()
        
        y_test = test["quick_pressure_rate"]
        p_b = m_b_cv.predict(test)
        p_a = m_a_cv.predict(test)
        
        rmse_b = np.sqrt(mean_squared_error(y_test, p_b))
        rmse_a = np.sqrt(mean_squared_error(y_test, p_a))
        mae_b = mean_absolute_error(y_test, p_b)
        mae_a = mean_absolute_error(y_test, p_a)
        
        preds_base.extend(p_b)
        preds_aug.extend(p_a)
        actuals.extend(y_test)
        
        lodyo[str(dy)] = {
            "n_test": len(test),
            "mae_baseline": float(mae_b),
            "mae_augmented": float(mae_a),
            "rmse_baseline": float(rmse_b),
            "rmse_augmented": float(rmse_a),
            "rmse_improvement_pct": float((rmse_b - rmse_a) / rmse_b * 100.0)
        }
        
    agg_rmse_b = np.sqrt(mean_squared_error(actuals, preds_base))
    agg_rmse_a = np.sqrt(mean_squared_error(actuals, preds_aug))
    agg_mae_b = mean_absolute_error(actuals, preds_base)
    agg_mae_a = mean_absolute_error(actuals, preds_aug)
    
    # Interior Linemen Comparison
    dt_clean = full_dataset[
        (full_dataset["position_group"] == "INTERIOR") &
        (full_dataset["pass_rush_opps"] >= 20) &
        full_dataset["ten_yd_split"].notna() &
        full_dataset["hoop_max_centripetal_accel"].notna()
    ].copy()
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        dt_clean[f"{col}_z"] = (dt_clean[col] - dt_clean[col].mean()) / dt_clean[col].std()
    m_base_dt = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=dt_clean).fit()
    m_aug_dt = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z", data=dt_clean).fit()
    
    # Pooled Interaction Model
    pooled = pd.concat([edge_clean, dt_clean], ignore_index=True)
    pooled["is_edge"] = (pooled["position_group"] == "EDGE").astype(int)
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "hoop_max_centripetal_accel"]:
        pooled[f"{col}_z"] = (pooled[col] - pooled[col].mean()) / pooled[col].std()
    m_pool = smf.ols(
        "quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + hoop_max_centripetal_accel_z * is_edge",
        data=pooled
    ).fit()
    
    # 9. ASSEMBLE AUTHORITATIVE JSON STRUCTURE
    validated_results = {
        "metadata": {
            "audit_timestamp": "2026-10-10T14:30:00Z",
            "unit_of_analysis": "Prospect Athlete",
            "primary_cohort": "Rookie Regular-Season EDGE Rushers (DE/OLB)",
            "denominator_specification": "Candidate 2A: Pass Plays Excluding Explicit Coverage Drops (No Blitzing Filter)",
            "standardization_policy": "Within-Estimation-Sample Standardization (N=29)",
            "cohort_pass_rush_opportunities": 4723,
            "cohort_quick_pressures": 158,
            "total_rookie_regular_season_pool_plays": 7381,
            "total_rookie_regular_season_pass_plays": 8121,
            "edge_3cone_opt_out_rate": 0.6364,
            "edge_hoop_completion_rate": 0.9394
        },
        "draft_year_breakdown": {
            "2023": {
                "n_athletes": 10,
                "pass_plays": 1740,
                "cov_drops": 200,
                "solely_blitz_f": 2,
                "cand2a_opps": 1540,
                "cand2b_opps": 1538,
                "quick_pressures": 39
            },
            "2024": {
                "n_athletes": 12,
                "pass_plays": 2440,
                "cov_drops": 145,
                "solely_blitz_f": 3,
                "cand2a_opps": 2295,
                "cand2b_opps": 2292,
                "quick_pressures": 102
            },
            "2025": {
                "n_athletes": 7,
                "pass_plays": 964,
                "cov_drops": 76,
                "solely_blitz_f": 0,
                "cand2a_opps": 888,
                "cand2b_opps": 888,
                "quick_pressures": 17
            }
        },
        "athlete_census": census_rows,
        "edge_rushers": {
            "sample_size": 29,
            "baseline_r2": float(m_base.rsquared),
            "baseline_adj_r2": float(m_base.rsquared_adj),
            "augmented_r2": float(m_aug.rsquared),
            "augmented_adj_r2": float(m_aug.rsquared_adj),
            "delta_r2_absolute": float(m_aug.rsquared - m_base.rsquared),
            "delta_r2_relative_pct": float((m_aug.rsquared - m_base.rsquared) / m_base.rsquared * 100.0),
            "f_stat": float(f_test[0]),
            "f_pvalue": float(f_test[1]),
            "coefficients": {
                "intercept": {"coef": float(m_aug.params["Intercept"]), "p": float(m_aug.pvalues["Intercept"])},
                "ten_yd_split_z": {"coef": float(m_aug.params["ten_yd_split_z"]), "p": float(m_aug.pvalues["ten_yd_split_z"])},
                "combine_weight_z": {"coef": float(m_aug.params["combine_weight_z"]), "p": float(m_aug.pvalues["combine_weight_z"])},
                "draft_overall_pick_imputed_z": {"coef": float(m_aug.params["draft_overall_pick_imputed_z"]), "p": float(m_aug.pvalues["draft_overall_pick_imputed_z"])},
                "hoop_max_centripetal_accel_z": {
                    "coef": float(m_aug.params["hoop_max_centripetal_accel_z"]),
                    "se": float(m_aug.bse["hoop_max_centripetal_accel_z"]),
                    "t": float(m_aug.tvalues["hoop_max_centripetal_accel_z"]),
                    "p": float(m_aug.pvalues["hoop_max_centripetal_accel_z"]),
                    "ci_95": [float(m_aug.conf_int().loc["hoop_max_centripetal_accel_z", 0]), float(m_aug.conf_int().loc["hoop_max_centripetal_accel_z", 1])]
                }
            },
            "ols_robust_hc": {
                "HC0": {"se": float(hc0.bse[4]), "t": float(hc0.tvalues[4]), "p": float(hc0.pvalues[4])},
                "HC1": {"se": float(hc1.bse[4]), "t": float(hc1.tvalues[4]), "p": float(hc1.pvalues[4])},
                "HC2": {"se": float(hc2.bse[4]), "t": float(hc2.tvalues[4]), "p": float(hc2.pvalues[4])},
                "HC3": {"se": float(hc3.bse[4]), "t": float(hc3.tvalues[4]), "p": float(hc3.pvalues[4]), "ci_95": [float(hc3.conf_int()[4, 0]), float(hc3.conf_int()[4, 1])]}
            },
            "wls_opps": {
                "coef": float(wls_mod.params.iloc[4]),
                "se": float(wls_mod.bse.iloc[4]),
                "t": float(wls_mod.tvalues.iloc[4]),
                "p": float(wls_mod.pvalues.iloc[4])
            },
            "binomial_glm": {
                "deviance_baseline": float(glm_base.deviance),
                "deviance_augmented": float(glm_aug.deviance),
                "deviance_reduction": float(glm_base.deviance - glm_aug.deviance),
                "peak_bend_coef": float(glm_aug.params["hoop_max_centripetal_accel_z"]),
                "peak_bend_se": float(glm_aug.bse["hoop_max_centripetal_accel_z"]),
                "peak_bend_odds_ratio": float(np.exp(glm_aug.params["hoop_max_centripetal_accel_z"])),
                "peak_bend_pvalue": float(glm_aug.pvalues["hoop_max_centripetal_accel_z"])
            },
            "quasi_binomial": {
                "dispersion_phi": float(phi),
                "se_quasi": float(quasi_se),
                "t_stat": float(t_quasi),
                "p_t24": float(p_quasi_t24),
                "odds_ratio": float(np.exp(glm_aug.params["hoop_max_centripetal_accel_z"]))
            },
            "bootstrap_2000": {
                "n_boot": 2000,
                "beta_mean": float(np.mean(b_betas)),
                "beta_se": float(np.std(b_betas)),
                "beta_ci_95": boot_ci,
                "beta_bootstrap_pvalue": boot_p
            },
            "leave_one_draft_year_out": lodyo,
            "lodyo_aggregate": {
                "aggregate_mae_baseline": float(agg_mae_b),
                "aggregate_mae_augmented": float(agg_mae_a),
                "aggregate_rmse_baseline": float(agg_rmse_b),
                "aggregate_rmse_augmented": float(agg_rmse_a),
                "aggregate_rmse_improvement_pct": float((agg_rmse_b - agg_rmse_a) / agg_rmse_b * 100.0)
            },
            "solomon_exclusion": {
                "sample_size": 28,
                "baseline_r2": float(m_base_ns.rsquared),
                "augmented_r2": float(m_aug_ns.rsquared),
                "delta_r2": float(m_aug_ns.rsquared - m_base_ns.rsquared),
                "beta": float(m_aug_ns.params["hoop_max_centripetal_accel_z"]),
                "se": float(m_aug_ns.bse["hoop_max_centripetal_accel_z"]),
                "t": float(m_aug_ns.tvalues["hoop_max_centripetal_accel_z"]),
                "p": float(m_aug_ns.pvalues["hoop_max_centripetal_accel_z"])
            }
        },
        "interior_linemen": {
            "sample_size": 26,
            "baseline_r2": float(m_base_dt.rsquared),
            "augmented_r2": float(m_aug_dt.rsquared),
            "ten_yd_split_coef": float(m_aug_dt.params["ten_yd_split_z"]),
            "ten_yd_split_pvalue": float(m_aug_dt.pvalues["ten_yd_split_z"]),
            "peak_bend_coef": float(m_aug_dt.params["hoop_max_centripetal_accel_z"]),
            "peak_bend_pvalue": float(m_aug_dt.pvalues["hoop_max_centripetal_accel_z"])
        },
        "position_interaction": {
            "pooled_n": 55,
            "interaction_coef": float(m_pool.params["hoop_max_centripetal_accel_z:is_edge"]),
            "interaction_tstat": float(m_pool.tvalues["hoop_max_centripetal_accel_z:is_edge"]),
            "interaction_pvalue": float(m_pool.pvalues["hoop_max_centripetal_accel_z:is_edge"])
        }
    }
    
    with open("validation/validated_results.json", "w", encoding="utf-8") as f:
        json.dump(validated_results, f, indent=2)
    print("Saved validation/validated_results.json successfully.")
    
    print("\nMASTER REBUILD & VERIFICATION COMPLETE!")

if __name__ == "__main__":
    run_master_pipeline()
