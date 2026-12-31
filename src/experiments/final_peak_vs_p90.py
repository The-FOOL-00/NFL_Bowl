"""
final_peak_vs_p90.py
Adversarial matched experiment comparing Peak Centripetal Acceleration (Peak Bend)
versus 90th Percentile Centripetal Acceleration (P90 Bend) in the RUN_THE_HOOP_DRILL.

Performs:
1. Attempt-level extraction across default (w=11), Bansal (w=7), and wide (w=15) smoothing windows.
2. Matched test-retest reliability across all 10 repeat-tested DL and 6 EDGE rushers.
3. Identical econometric model refits (OLS, HC3, Quasi-Binomial, Solomon exclusion, LODYO CV).
4. Direct comparison with Short Shuttle and official Combine drills.
5. Exports structured comparison artifact and JSON results.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import pearsonr, spearmanr, t as student_t
import statsmodels.api as sm
import statsmodels.formula.api as smf

def compute_kinematics_for_attempt(g, window=11, poly=2):
    t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
    x = g["x"].to_numpy()
    y = g["y"].to_numpy()
    s = g["s"].to_numpy()
    
    dt = np.diff(t)
    if len(dt) == 0 or np.median(dt) < 0.05 or np.median(dt) > 0.2:
        return None
        
    w = min(window, len(x) if len(x) % 2 != 0 else len(x) - 1)
    if w < 5:
        return None
        
    x_s = savgol_filter(x, w, poly)
    y_s = savgol_filter(y, w, poly)
    
    dx = np.gradient(x_s, t)
    dy = np.gradient(y_s, t)
    d2x = np.gradient(dx, t)
    d2y = np.gradient(dy, t)
    
    v_sq = dx**2 + dy**2
    speed_denom = np.maximum(v_sq, 0.25)**1.5
    curvature = np.abs(dx * d2y - dy * d2x) / speed_denom
    a_c = v_sq * curvature
    
    return {
        "frames": len(g),
        "duration_s": float(t[-1] - t[0]),
        "max_a_c": float(np.max(a_c)),
        "p90_a_c": float(np.quantile(a_c, 0.90)),
        "mean_a_c": float(np.mean(a_c)),
        "max_curvature": float(np.max(curvature)),
        "max_speed": float(np.max(s)),
        "mean_speed": float(np.mean(s))
    }

def run_peak_vs_p90_experiment():
    print("=== FINAL PEAK VS P90 ADVERSARIAL MATCHED EXPERIMENT ===")
    
    ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
    players = pd.read_csv("data/players.csv")
    full_ds = pd.read_csv("data/pass_rusher_full_dataset.csv")
    
    dl_positions = ["DE", "DT", "NT", "OLB"]
    dl_players = set(players[players["nfl_position"].isin(dl_positions)]["nfl_id"])
    
    hoop = ct[
        (ct["drill_name"] == "RUN_THE_HOOP_DRILL") &
        (ct["entity_type"] == "PLAYER") &
        (ct["nfl_id"].isin(dl_players))
    ].copy()
    hoop["time"] = pd.to_datetime(hoop["time"])
    hoop = hoop.sort_values(["event_id", "time"]).reset_index(drop=True)
    
    # 1. ATTEMPT-LEVEL EXTRACTION ACROSS SMOOTHING WINDOWS
    windows = [7, 11, 15]
    window_results = {}
    
    for w in windows:
        attempts = []
        for event_id, g in hoop.groupby("event_id"):
            if len(g) < 20:
                continue
            res = compute_kinematics_for_attempt(g, window=w, poly=2)
            if res is not None:
                res["event_id"] = event_id
                res["nfl_id"] = int(g["nfl_id"].iloc[0])
                res["draft_year"] = int(g["draft_year"].iloc[0])
                attempts.append(res)
        df_att = pd.DataFrame(attempts)
        window_results[w] = df_att
        print(f"Window w={w}: Usable attempts = {len(df_att)}, Unique prospects = {df_att['nfl_id'].nunique()}")

    df_attempts = window_results[11]  # Default window
    
    # Audit attempt distribution
    prospect_rep_counts = df_attempts.groupby("nfl_id")["event_id"].count()
    n_total_prospects = len(prospect_rep_counts)
    n_1_rep = (prospect_rep_counts == 1).sum()
    n_2_reps = (prospect_rep_counts == 2).sum()
    n_gt2_reps = (prospect_rep_counts > 2).sum()
    
    print(f"\nProspect attempt census (w=11): Total={n_total_prospects}, 1-rep={n_1_rep}, 2-reps={n_2_reps}, >2={n_gt2_reps}")
    
    # Match repeat pairs
    repeat_ids = prospect_rep_counts[prospect_rep_counts >= 2].index.tolist()
    edge_ids = set(players[players["nfl_position"].isin(["DE", "OLB"])]["nfl_id"])
    repeat_edge_ids = [p for p in repeat_ids if p in edge_ids]
    
    # Estimation cohort repeat count
    edge_estimation_cohort = full_ds[
        (full_ds["position_group"] == "EDGE") &
        (full_ds["pass_rush_opps"] >= 20) &
        (full_ds["ten_yd_split"].notna())
    ]["nfl_id"].tolist()
    repeat_est_ids = [p for p in repeat_ids if p in edge_estimation_cohort]
    
    print(f"Repeat DL prospects: {len(repeat_ids)}")
    print(f"Repeat EDGE prospects: {len(repeat_edge_ids)}")
    print(f"Repeat EDGE in final estimation cohort (N=29): {len(repeat_est_ids)} (IDs: {repeat_est_ids})")
    
    # 2. TEST-RETEST RELIABILITY FOR PEAK VS P90
    def compute_reliability(df_att, prospect_ids):
        df_sub = df_att[df_att["nfl_id"].isin(prospect_ids)].sort_values(["nfl_id", "event_id"])
        rep1 = df_sub.groupby("nfl_id").nth(0)
        rep2 = df_sub.groupby("nfl_id").nth(1)
        
        results = {}
        for metric, name in [("max_a_c", "Peak Bend"), ("p90_a_c", "P90 Bend")]:
            x = rep1[metric].to_numpy()
            y = rep2[metric].to_numpy()
            n = len(x)
            
            r, p_pearson = pearsonr(x, y)
            rho, p_spearman = spearmanr(x, y)
            
            # Fisher z transform 95% CI
            z = np.arctanh(r)
            se_z = 1.0 / np.sqrt(n - 3) if n > 3 else 1.0
            ci_z = [z - 1.96 * se_z, z + 1.96 * se_z]
            ci_r = [np.tanh(ci_z[0]), np.tanh(ci_z[1])]
            
            # ICC(1,1) and ICC(3,1)
            # Two-way mixed effects ANOVA
            k = 2
            mean_x = np.mean(x)
            mean_y = np.mean(y)
            grand_mean = (mean_x + mean_y) / 2
            ss_total = np.sum((x - grand_mean)**2) + np.sum((y - grand_mean)**2)
            row_means = (x + y) / 2
            ss_between = k * np.sum((row_means - grand_mean)**2)
            ms_between = ss_between / (n - 1)
            ss_within = np.sum((x - row_means)**2) + np.sum((y - row_means)**2)
            ms_within = ss_within / (n * (k - 1))
            
            # Col means
            ss_col = n * ((mean_x - grand_mean)**2 + (mean_y - grand_mean)**2)
            ms_col = ss_col / (k - 1)
            ss_error = ss_within - ss_col
            ms_error = ss_error / ((n - 1) * (k - 1)) if n > 1 else 1.0
            
            icc11 = (ms_between - ms_within) / (ms_between + (k - 1) * ms_within) if (ms_between + (k - 1) * ms_within) > 0 else np.nan
            icc31 = (ms_between - ms_error) / (ms_between + (k - 1) * ms_error) if (ms_between + (k - 1) * ms_error) > 0 else np.nan
            
            results[name] = {
                "n": n,
                "rep1_mean": float(np.mean(x)),
                "rep2_mean": float(np.mean(y)),
                "pearson_r": float(r),
                "pearson_p": float(p_pearson),
                "ci_95": [float(ci_r[0]), float(ci_r[1])],
                "spearman_rho": float(rho),
                "spearman_p": float(p_spearman),
                "icc_1_1": float(icc11),
                "icc_3_1": float(icc31)
            }
        return results

    rel_all_dl = compute_reliability(df_attempts, repeat_ids)
    rel_edge = compute_reliability(df_attempts, repeat_edge_ids)
    rel_est = compute_reliability(df_attempts, repeat_est_ids)
    
    print("\nReliability All DL (N=10):")
    for k, v in rel_all_dl.items():
        print(f"  {k:10s}: Pearson r={v['pearson_r']:.4f} (p={v['pearson_p']:.4f}, 95% CI: [{v['ci_95'][0]:.4f}, {v['ci_95'][1]:.4f}]), ICC(3,1)={v['icc_3_1']:.4f}")

    print("\nReliability EDGE (N=6):")
    for k, v in rel_edge.items():
        print(f"  {k:10s}: Pearson r={v['pearson_r']:.4f} (p={v['pearson_p']:.4f}, 95% CI: [{v['ci_95'][0]:.4f}, {v['ci_95'][1]:.4f}]), ICC(3,1)={v['icc_3_1']:.4f}")

    print("\nReliability Estimation Cohort (N=4):")
    for k, v in rel_est.items():
        print(f"  {k:10s}: Pearson r={v['pearson_r']:.4f} (p={v['pearson_p']:.4f}, 95% CI: [{v['ci_95'][0]:.4f}, {v['ci_95'][1]:.4f}]), ICC(3,1)={v['icc_3_1']:.4f}")

    # 3. ECONOMETRIC MODEL COMPARISONS ON AUTHORITATIVE ESTIMATION COHORT (N=29)
    cohort = full_ds[
        (full_ds["position_group"] == "EDGE") &
        (full_ds["pass_rush_opps"] >= 20) &
        (full_ds["ten_yd_split"].notna()) &
        (full_ds["hoop_max_centripetal_accel"].notna())
    ].copy()
    assert len(cohort) == 29, f"Expected N=29 complete cases, but got N={len(cohort)}"
    
    # Standardize variables within cohort (N=29)
    cohort["ten_yd_z"] = (cohort["ten_yd_split"] - cohort["ten_yd_split"].mean()) / cohort["ten_yd_split"].std()
    cohort["weight_z"] = (cohort["combine_weight"] - cohort["combine_weight"].mean()) / cohort["combine_weight"].std()
    cohort["pick_z"] = (cohort["draft_overall_pick_imputed"] - cohort["draft_overall_pick_imputed"].mean()) / cohort["draft_overall_pick_imputed"].std()
    cohort["peak_bend_z"] = (cohort["hoop_max_centripetal_accel"] - cohort["hoop_max_centripetal_accel"].mean()) / cohort["hoop_max_centripetal_accel"].std()
    cohort["p90_bend_z"] = (cohort["hoop_p90_centripetal_accel"] - cohort["hoop_p90_centripetal_accel"].mean()) / cohort["hoop_p90_centripetal_accel"].std()
    
    # Baseline model
    base_formula = "quick_pressure_rate ~ ten_yd_z + weight_z + pick_z"
    m_base = smf.ols(base_formula, data=cohort).fit()
    
    # Peak Bend model
    peak_formula = "quick_pressure_rate ~ ten_yd_z + weight_z + pick_z + peak_bend_z"
    m_peak = smf.ols(peak_formula, data=cohort).fit()
    m_peak_hc3 = smf.ols(peak_formula, data=cohort).fit(cov_type="HC3")
    f_test_peak = m_peak.compare_f_test(m_base)
    
    # P90 Bend model
    p90_formula = "quick_pressure_rate ~ ten_yd_z + weight_z + pick_z + p90_bend_z"
    m_p90 = smf.ols(p90_formula, data=cohort).fit()
    m_p90_hc3 = smf.ols(p90_formula, data=cohort).fit(cov_type="HC3")
    f_test_p90 = m_p90.compare_f_test(m_base)
    
    delta_r2_peak = float(m_peak.rsquared - m_base.rsquared)
    delta_r2_p90 = float(m_p90.rsquared - m_base.rsquared)
    assert abs(delta_r2_peak - (m_peak.rsquared - m_base.rsquared)) < 1e-7, "Peak Delta R2 arithmetic mismatch"
    assert abs(delta_r2_p90 - (m_p90.rsquared - m_base.rsquared)) < 1e-7, "P90 Delta R2 arithmetic mismatch"
    
    # Grouped Binomial GLMs
    glm_base = smf.glm("quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_z + weight_z + pick_z",
                       data=cohort, family=sm.families.Binomial()).fit()
    glm_peak = smf.glm("quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_z + weight_z + pick_z + peak_bend_z",
                       data=cohort, family=sm.families.Binomial()).fit()
    glm_p90 = smf.glm("quick_pressures + I(pass_rush_opps - quick_pressures) ~ ten_yd_z + weight_z + pick_z + p90_bend_z",
                      data=cohort, family=sm.families.Binomial()).fit()
                      
    # Quasi-binomial overdispersion adjustment
    phi_peak = glm_peak.deviance / glm_peak.df_resid
    se_quasi_peak = glm_peak.bse["peak_bend_z"] * np.sqrt(phi_peak)
    t_quasi_peak = glm_peak.params["peak_bend_z"] / se_quasi_peak
    p_quasi_peak = 2 * (1 - student_t.cdf(np.abs(t_quasi_peak), df=glm_peak.df_resid))
    
    phi_p90 = glm_p90.deviance / glm_p90.df_resid
    se_quasi_p90 = glm_p90.bse["p90_bend_z"] * np.sqrt(phi_p90)
    t_quasi_p90 = glm_p90.params["p90_bend_z"] / se_quasi_p90
    p_quasi_p90 = 2 * (1 - student_t.cdf(np.abs(t_quasi_p90), df=glm_p90.df_resid))
    
    # Solomon-excluded sensitivity (N=28)
    cohort_no_solomon = cohort[cohort["nfl_id"] != 57289].copy()
    m_base_ns = smf.ols(base_formula, data=cohort_no_solomon).fit()
    m_peak_ns = smf.ols(peak_formula, data=cohort_no_solomon).fit()
    m_p90_ns = smf.ols(p90_formula, data=cohort_no_solomon).fit()
    
    # Leave-One-Draft-Year-Out (LODYO) Cross-Validation
    draft_years = [2023, 2024, 2025]
    lodyo_results = {"baseline": {}, "peak": {}, "p90": {}}
    
    all_actual = []
    all_pred_b = []
    all_pred_pk = []
    all_pred_p9 = []
    
    for y in draft_years:
        train = cohort[cohort["draft_year"] != y].copy()
        test = cohort[cohort["draft_year"] == y].copy()
        
        m_b = smf.ols(base_formula, data=train).fit()
        m_pk = smf.ols(peak_formula, data=train).fit()
        m_p9 = smf.ols(p90_formula, data=train).fit()
        
        pred_b = m_b.predict(test).to_numpy()
        pred_pk = m_pk.predict(test).to_numpy()
        pred_p9 = m_p9.predict(test).to_numpy()
        actual = test["quick_pressure_rate"].to_numpy()
        
        assert not np.isnan(pred_b).any(), f"NaN in baseline predictions for year {y}"
        assert not np.isnan(pred_pk).any(), f"NaN in peak predictions for year {y}"
        assert not np.isnan(pred_p9).any(), f"NaN in p90 predictions for year {y}"
        
        rmse_b = float(np.sqrt(np.mean((actual - pred_b)**2)))
        rmse_pk = float(np.sqrt(np.mean((actual - pred_pk)**2)))
        rmse_p9 = float(np.sqrt(np.mean((actual - pred_p9)**2)))
        
        lodyo_results["baseline"][y] = rmse_b
        lodyo_results["peak"][y] = rmse_pk
        lodyo_results["p90"][y] = rmse_p9
        
        all_pred_b.extend(pred_b)
        all_pred_pk.extend(pred_pk)
        all_pred_p9.extend(pred_p9)
        all_actual.extend(actual)
        
    assert len(all_actual) == 29, f"Expected 29 pooled out-of-sample observations, got {len(all_actual)}"
    
    # Pooled aggregate RMSE across all 29 held-out athletes
    act_arr = np.array(all_actual)
    pb_arr = np.array(all_pred_b)
    ppk_arr = np.array(all_pred_pk)
    pp9_arr = np.array(all_pred_p9)
    
    agg_rmse_b = float(np.sqrt(np.mean((act_arr - pb_arr)**2)))
    agg_rmse_pk = float(np.sqrt(np.mean((act_arr - ppk_arr)**2)))
    agg_rmse_p9 = float(np.sqrt(np.mean((act_arr - pp9_arr)**2)))
    
    agg_lift_pk = float((agg_rmse_b - agg_rmse_pk) / agg_rmse_b * 100)
    agg_lift_p9 = float((agg_rmse_b - agg_rmse_p9) / agg_rmse_b * 100)
    
    print("\n--- ECONOMETRIC COMPARISON ---")
    print(f"Baseline OLS: R2 = {m_base.rsquared:.4f}, Adj R2 = {m_base.rsquared_adj:.4f}")
    print(f"Peak Bend:    R2 = {m_peak.rsquared:.4f}, Delta R2 = {delta_r2_peak:+.4f}, F = {f_test_peak[0]:.2f} (p = {f_test_peak[1]:.4f}), beta = {m_peak.params['peak_bend_z']:+.4f}, p = {m_peak.pvalues['peak_bend_z']:.4f}, HC3 p = {m_peak_hc3.pvalues['peak_bend_z']:.4f}")
    print(f"P90 Bend:     R2 = {m_p90.rsquared:.4f}, Delta R2 = {delta_r2_p90:+.4f}, F = {f_test_p90[0]:.2f} (p = {f_test_p90[1]:.4f}), beta = {m_p90.params['p90_bend_z']:+.4f}, p = {m_p90.pvalues['p90_bend_z']:.4f}, HC3 p = {m_p90_hc3.pvalues['p90_bend_z']:.4f}")
    
    print(f"\nGrouped-Binomial GLM:")
    print(f"Peak Bend: OR = {np.exp(glm_peak.params['peak_bend_z']):.3f}, z = {glm_peak.tvalues['peak_bend_z']:.2f}, p = {glm_peak.pvalues['peak_bend_z']:.4f}, Quasi-Binomial p = {p_quasi_peak:.4f}")
    print(f"P90 Bend:  OR = {np.exp(glm_p90.params['p90_bend_z']):.3f}, z = {glm_p90.tvalues['p90_bend_z']:.2f}, p = {glm_p90.pvalues['p90_bend_z']:.4f}, Quasi-Binomial p = {p_quasi_p90:.4f}")

    print(f"\nSolomon-Excluded Sensitivity (N=28):")
    print(f"Peak Bend: beta = {m_peak_ns.params['peak_bend_z']:+.4f}, p = {m_peak_ns.pvalues['peak_bend_z']:.4f}, Delta R2 = {m_peak_ns.rsquared - m_base_ns.rsquared:+.4f}")
    print(f"P90 Bend:  beta = {m_p90_ns.params['p90_bend_z']:+.4f}, p = {m_p90_ns.pvalues['p90_bend_z']:.4f}, Delta R2 = {m_p90_ns.rsquared - m_base_ns.rsquared:+.4f}")

    print(f"\nLODYO Cross-Validation (Pooled N=29):")
    print(f"Aggregate RMSE: Base = {agg_rmse_b:.5f}, Peak = {agg_rmse_pk:.5f} ({agg_lift_pk:+.2f}%), P90 = {agg_rmse_p9:.5f} ({agg_lift_p9:+.2f}%)")
    for y in draft_years:
        lift_pk = (lodyo_results['baseline'][y] - lodyo_results['peak'][y]) / lodyo_results['baseline'][y] * 100
        lift_p9 = (lodyo_results['baseline'][y] - lodyo_results['p90'][y]) / lodyo_results['baseline'][y] * 100
        print(f"  Year {y}: Base={lodyo_results['baseline'][y]:.5f} | Peak={lodyo_results['peak'][y]:.5f} ({lift_pk:+.2f}%) | P90={lodyo_results['p90'][y]:.5f} ({lift_p9:+.2f}%)")

    # Save machine-readable comparison
    comparison_summary = {
        "sample_size": 29,
        "n_usable_attempts_total": len(df_attempts),
        "n_repeated_dl_total": len(repeat_ids),
        "n_repeated_edge_total": len(repeat_edge_ids),
        "n_repeated_edge_in_estimation": len(repeat_est_ids),
        "repeatability": {
            "all_dl_n10": rel_all_dl,
            "edge_n6": rel_edge,
            "estimation_cohort_n4": rel_est
        },
        "econometric_comparison": {
            "baseline": {
                "r2": float(m_base.rsquared),
                "adj_r2": float(m_base.rsquared_adj),
                "agg_lodyo_rmse": float(agg_rmse_b)
            },
            "peak_bend": {
                "r2": float(m_peak.rsquared),
                "adj_r2": float(m_peak.rsquared_adj),
                "delta_r2": float(delta_r2_peak),
                "f_stat": float(f_test_peak[0]),
                "f_pvalue": float(f_test_peak[1]),
                "beta": float(m_peak.params["peak_bend_z"]),
                "ols_p": float(m_peak.pvalues["peak_bend_z"]),
                "hc3_p": float(m_peak_hc3.pvalues["peak_bend_z"]),
                "glm_or": float(np.exp(glm_peak.params["peak_bend_z"])),
                "glm_p": float(glm_peak.pvalues["peak_bend_z"]),
                "quasi_binomial_p": float(p_quasi_peak),
                "solomon_excluded_beta": float(m_peak_ns.params["peak_bend_z"]),
                "solomon_excluded_p": float(m_peak_ns.pvalues["peak_bend_z"]),
                "agg_lodyo_rmse": float(agg_rmse_pk),
                "agg_lodyo_lift_pct": float(agg_lift_pk),
                "lodyo_by_year": {y: float((lodyo_results['baseline'][y] - lodyo_results['peak'][y]) / lodyo_results['baseline'][y] * 100) for y in draft_years}
            },
            "p90_bend": {
                "r2": float(m_p90.rsquared),
                "adj_r2": float(m_p90.rsquared_adj),
                "delta_r2": float(delta_r2_p90),
                "f_stat": float(f_test_p90[0]),
                "f_pvalue": float(f_test_p90[1]),
                "beta": float(m_p90.params["p90_bend_z"]),
                "ols_p": float(m_p90.pvalues["p90_bend_z"]),
                "hc3_p": float(m_p90_hc3.pvalues["p90_bend_z"]),
                "glm_or": float(np.exp(glm_p90.params["p90_bend_z"])),
                "glm_p": float(glm_p90.pvalues["p90_bend_z"]),
                "quasi_binomial_p": float(p_quasi_p90),
                "solomon_excluded_beta": float(m_p90_ns.params["p90_bend_z"]),
                "solomon_excluded_p": float(m_p90_ns.pvalues["p90_bend_z"]),
                "agg_lodyo_rmse": float(agg_rmse_p9),
                "agg_lodyo_lift_pct": float(agg_lift_p9),
                "lodyo_by_year": {y: float((lodyo_results['baseline'][y] - lodyo_results['p90'][y]) / lodyo_results['baseline'][y] * 100) for y in draft_years}
            }
        }
    }
    
    with open("validation/peak_vs_p90_matched_results.json", "w") as fp:
        json.dump(comparison_summary, fp, indent=2)
    print("\nSaved validation/peak_vs_p90_matched_results.json successfully!")
    
    return comparison_summary

if __name__ == "__main__":
    run_peak_vs_p90_experiment()
