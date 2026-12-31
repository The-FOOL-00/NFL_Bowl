"""
src/experiments/pilot_a_bend.py
Pilot Experiment A: Rigorous evaluation of EDGE Curvilinear Cornering Bend
(RUN_THE_HOOP_DRILL Peak Bend vs. 90th Percentile Centripetal Acceleration).
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from scipy.signal import savgol_filter
from sklearn.metrics import mean_squared_error

def run_pilot_a(
    ct_path="data/combine_tracking.csv",
    players_path="data/players.csv",
    cr_path="data/combine_results.csv",
    pp_path="data/player_play.csv",
    games_path="data/games.csv",
    output_json="validation/pilot_a_results.json"
):
    print("="*70)
    print("PILOT EXPERIMENT A: EDGE CURVILINEAR BEND IN RUN THE HOOP DRILL")
    print("="*70)

    # 1. INDEPENDENT AUDIT OF RUN_THE_HOOP_DRILL TRACKING
    print("\n--- 1. COMBINE TRACKING AUDIT & PER-ATTEMPT EXTRACTION ---")
    ct = pd.read_csv(ct_path, low_memory=False)
    players = pd.read_csv(players_path)
    cr = pd.read_csv(cr_path)
    games = pd.read_csv(games_path)
    pp = pd.read_csv(pp_path, low_memory=False)

    edge_positions = ["DE", "OLB"]
    edge_players = players[players["nfl_position"].isin(edge_positions)].copy()
    edge_ids = set(edge_players["nfl_id"])

    hoop_raw = ct[
        (ct["drill_name"] == "RUN_THE_HOOP_DRILL") &
        (ct["entity_type"] == "PLAYER") &
        (ct["nfl_id"].isin(edge_ids))
    ].copy()

    hoop_raw["time"] = pd.to_datetime(hoop_raw["time"])
    hoop_raw = hoop_raw.sort_values(["event_id", "time"]).reset_index(drop=True)

    print(f"Total EDGE hoop frames: {len(hoop_raw):,}")
    print(f"Unique EDGE athletes in hoop tracking: {hoop_raw['nfl_id'].nunique()}")
    print(f"Unique event_id (reps) in hoop tracking: {hoop_raw['event_id'].nunique()}")

    # Extract attempts with rigorous kinematics
    reps = []
    for event_id, g in hoop_raw.groupby("event_id"):
        if len(g) < 15:
            continue
        t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        s = g["s"].to_numpy()

        dt = np.diff(t)
        if len(dt) == 0 or np.median(dt) < 0.05 or np.median(dt) > 0.20:
            continue

        # Check sampling rate consistency
        window = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if window < 5:
            continue

        x_s = savgol_filter(x, window, 2)
        y_s = savgol_filter(y, window, 2)

        dx = np.gradient(x_s, t)
        dy = np.gradient(y_s, t)
        d2x = np.gradient(dx, t)
        d2y = np.gradient(dy, t)

        v_sq = dx**2 + dy**2
        speed_denom = np.maximum(v_sq, 0.25)**1.5
        curvature = np.abs(dx * d2y - dy * d2x) / speed_denom
        a_c = v_sq * curvature

        # Mask near-stationary frames (< 1.5 yd/s) where heading is noise
        valid_v = np.sqrt(v_sq) >= 1.5
        if valid_v.sum() < 5:
            continue

        a_c_valid = a_c[valid_v]

        reps.append({
            "event_id": event_id,
            "nfl_id": int(g["nfl_id"].iloc[0]),
            "draft_year": int(g["draft_year"].iloc[0]),
            "attempt": int(g["attempt"].iloc[0]) if "attempt" in g.columns else 1,
            "n_frames": len(g),
            "duration_s": float(t[-1] - t[0]),
            "max_centripetal_accel": float(np.max(a_c_valid)),
            "p90_centripetal_accel": float(np.quantile(a_c_valid, 0.90)),
            "mean_centripetal_accel": float(np.mean(a_c_valid)),
            "p75_centripetal_accel": float(np.quantile(a_c_valid, 0.75)),
            "max_speed": float(np.max(s)),
            "mean_speed": float(np.mean(s))
        })

    reps_df = pd.DataFrame(reps)
    print(f"Total valid attempt reps extracted: {len(reps_df)}")

    # 2. TEST-RETEST RELIABILITY: PEAK VS 90TH PERCENTILE
    reps_df["rep_rank"] = reps_df.groupby("nfl_id")["event_id"].rank(method="first")
    repeats = reps_df[reps_df["rep_rank"].isin([1, 2])].pivot_table(
        index="nfl_id", columns="rep_rank",
        values=["max_centripetal_accel", "p90_centripetal_accel", "mean_centripetal_accel", "max_speed"]
    )
    valid_retest = repeats.dropna()
    n_retest = len(valid_retest)
    print(f"\nAthletes with repeated attempts: N = {n_retest}")

    retest_stats = {}
    for feat in ["max_centripetal_accel", "p90_centripetal_accel", "mean_centripetal_accel", "max_speed"]:
        r, p = stats.pearsonr(valid_retest[feat][1.0], valid_retest[feat][2.0])
        # Fisher z transform 95% CI
        z = np.arctanh(r)
        se_z = 1.0 / np.sqrt(n_retest - 3) if n_retest > 3 else np.nan
        ci_low = np.tanh(z - 1.96 * se_z) if not np.isnan(se_z) else np.nan
        ci_high = np.tanh(z + 1.96 * se_z) if not np.isnan(se_z) else np.nan
        retest_stats[feat] = {
            "r": float(r), "p": float(p), "ci_95": [float(ci_low), float(ci_high)]
        }
        print(f"  {feat}: Pearson r = {r:+.3f} (p = {p:.3f}, 95% CI: [{ci_low:+.2f}, {ci_high:+.2f}])")

    # Aggregate to athlete level (mean across reps)
    athlete_hoop = reps_df.groupby("nfl_id").agg({
        "max_centripetal_accel": "mean",
        "p90_centripetal_accel": "mean",
        "mean_centripetal_accel": "mean",
        "max_speed": "mean",
        "event_id": "count"
    }).rename(columns={"event_id": "n_hoop_reps"}).reset_index()

    # 3. NFL REGULAR-SEASON ROOKIE OUTCOME AUDIT
    print("\n--- 2. NFL REGULAR-SEASON ROOKIE OUTCOME AUDIT ---")
    pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp_games = pp_games.merge(edge_players[["nfl_id", "draft_year", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="inner")

    # Rookie regular season confirmed pass rush plays
    rookie_reg = pp_games[
        (pp_games["season"] == pp_games["draft_year"]) &
        (pp_games["season_type"] == "REG")
    ].copy()

    # Defensible denominator: pass plays without penalty nullification, excluding explicit coverage drops
    pass_play_mask = (
        rookie_reg["pass_result"].notna() &
        (rookie_reg["play_nullified_by_penalty"] != "Y")
    )
    cov_drop_mask = (
        rookie_reg["coverage_assignment"].notna() &
        (rookie_reg["coverage_assignment"] != "NO_ASSIGNMENT")
    )
    candidate_rushes = rookie_reg[pass_play_mask & ~cov_drop_mask].copy()

    print(f"Total rookie regular-season pass-rush plays: {len(candidate_rushes):,}")

    player_rush_stats = candidate_rushes.groupby("nfl_id").agg(
        rush_opps=("play_id", "count"),
        quick_pressures=("quick_pressure", lambda x: (x == 1.0).sum()),
        sacks=("sack", "sum"),
        tackles_for_loss=("tackle_for_loss", "sum")
    ).reset_index()
    player_rush_stats["quick_pressure_rate"] = player_rush_stats["quick_pressures"] / player_rush_stats["rush_opps"]

    # Merge dataset
    df = edge_players.merge(cr[["nfl_id", "ten_yd_split", "forty", "combine_weight", "arm_length"]], on="nfl_id", how="left")
    df = df.merge(athlete_hoop, on="nfl_id", how="inner")
    df = df.merge(player_rush_stats, on="nfl_id", how="inner")

    print(f"Total EDGE with Hoop + Rookie Rushes: N = {len(df)}")
    print(f"With rush_opps >= 20: N = {len(df[df['rush_opps'] >= 20])}")

    # Complete-case estimation sample (rush_opps >= 20 & ten_yd_split not null)
    clean = df[(df["rush_opps"] >= 20) & df["ten_yd_split"].notna() & (df["ten_yd_split"] != "NA")].copy()
    clean["ten_yd_split"] = clean["ten_yd_split"].astype(float)
    clean["combine_weight"] = clean["combine_weight"].astype(float)
    clean["draft_overall_pick_imputed"] = clean["draft_overall_pick"].fillna(260.0).astype(float)

    N = len(clean)
    print(f"Estimation Sample (Complete Case with 10-split): N = {N}")
    print(f"Breakdown by draft year: {clean['draft_year'].value_counts().to_dict()}")

    # Standardization strictly within estimation sample (mean=0, std=1)
    for col in ["ten_yd_split", "combine_weight", "draft_overall_pick_imputed", "max_centripetal_accel", "p90_centripetal_accel"]:
        clean[f"{col}_z"] = (clean[col] - clean[col].mean()) / clean[col].std()

    # 4. BASELINE VS AUGMENTED OLS ESTIMATION
    print("\n--- 3. ECONOMETRIC ESTIMATION: BASELINE VS PEAK BEND VS P90 BEND ---")
    m_base = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=clean).fit()

    # Augmented 1: Peak Bend
    m_aug_peak = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + max_centripetal_accel_z", data=clean).fit()
    f_test_peak = m_aug_peak.compare_f_test(m_base)

    # Augmented 2: P90 Bend (Pre-specified robust alternative)
    m_aug_p90 = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + p90_centripetal_accel_z", data=clean).fit()
    f_test_p90 = m_aug_p90.compare_f_test(m_base)

    print(f"Baseline OLS: R2 = {m_base.rsquared:.4f}, Adj R2 = {m_base.rsquared_adj:.4f}")
    print(f"Peak Bend OLS: R2 = {m_aug_peak.rsquared:.4f}, Adj R2 = {m_aug_peak.rsquared_adj:.4f}, delta R2 = +{m_aug_peak.rsquared - m_base.rsquared:.4f}, F = {f_test_peak[0]:.2f}, p = {f_test_peak[1]:.4f}")
    print(f"P90 Bend OLS:  R2 = {m_aug_p90.rsquared:.4f}, Adj R2 = {m_aug_p90.rsquared_adj:.4f}, delta R2 = +{m_aug_p90.rsquared - m_base.rsquared:.4f}, F = {f_test_p90[0]:.2f}, p = {f_test_p90[1]:.4f}")

    # Robust Standard Errors (HC3)
    X_peak = sm.add_constant(clean[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "max_centripetal_accel_z"]])
    X_p90 = sm.add_constant(clean[["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_imputed_z", "p90_centripetal_accel_z"]])
    y = clean["quick_pressure_rate"]

    ols_peak_raw = sm.OLS(y, X_peak).fit()
    hc3_peak = ols_peak_raw.get_robustcov_results(cov_type="HC3")

    ols_p90_raw = sm.OLS(y, X_p90).fit()
    hc3_p90 = ols_p90_raw.get_robustcov_results(cov_type="HC3")

    print("\nHC3 Standard Errors Comparison:")
    print(f"  Peak Bend: coef = {hc3_peak.params[4]:+.4f}, SE = {hc3_peak.bse[4]:.4f}, t = {hc3_peak.tvalues[4]:+.3f}, p = {hc3_peak.pvalues[4]:.4f}")
    print(f"  P90 Bend:  coef = {hc3_p90.params[4]:+.4f}, SE = {hc3_p90.bse[4]:.4f}, t = {hc3_p90.tvalues[4]:+.3f}, p = {hc3_p90.pvalues[4]:.4f}")

    # Grouped Binomial GLM & Overdispersion
    glm_peak = smf.glm(
        "quick_pressures + I(rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + max_centripetal_accel_z",
        data=clean, family=sm.families.Binomial()
    ).fit()
    phi_peak = glm_peak.pearson_chi2 / glm_peak.df_resid
    quasi_se_peak = glm_peak.bse["max_centripetal_accel_z"] * np.sqrt(phi_peak)
    t_quasi_peak = glm_peak.params["max_centripetal_accel_z"] / quasi_se_peak
    p_quasi_peak = 2 * (1 - stats.t.cdf(np.abs(t_quasi_peak), df=int(glm_peak.df_resid)))

    glm_p90 = smf.glm(
        "quick_pressures + I(rush_opps - quick_pressures) ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + p90_centripetal_accel_z",
        data=clean, family=sm.families.Binomial()
    ).fit()
    phi_p90 = glm_p90.pearson_chi2 / glm_p90.df_resid
    quasi_se_p90 = glm_p90.bse["p90_centripetal_accel_z"] * np.sqrt(phi_p90)
    t_quasi_p90 = glm_p90.params["p90_centripetal_accel_z"] / quasi_se_p90
    p_quasi_p90 = 2 * (1 - stats.t.cdf(np.abs(t_quasi_p90), df=int(glm_p90.df_resid)))

    print("\nGrouped-Binomial & Quasi-Binomial Comparison:")
    print(f"  Peak Bend: OR = {np.exp(glm_peak.params['max_centripetal_accel_z']):.3f}, GLM p = {glm_peak.pvalues['max_centripetal_accel_z']:.4f}, Quasi-Binomial t(24) p = {p_quasi_peak:.4f} (dispersion phi = {phi_peak:.3f})")
    print(f"  P90 Bend:  OR = {np.exp(glm_p90.params['p90_centripetal_accel_z']):.3f}, GLM p = {glm_p90.pvalues['p90_centripetal_accel_z']:.4f}, Quasi-Binomial t(24) p = {p_quasi_p90:.4f} (dispersion phi = {phi_p90:.3f})")

    # 5. ATHLETE-LEVEL BOOTSTRAP (2,000 RESAMPLES)
    print("\n--- 4. ATHLETE-LEVEL BOOTSTRAP (2,000 RESAMPLES) ---")
    np.random.seed(42)
    B = 2000
    boot_peak_slopes = []
    boot_p90_slopes = []
    clean_reset = clean.reset_index(drop=True)

    for _ in range(B):
        idx = np.random.choice(len(clean_reset), size=len(clean_reset), replace=True)
        sample = clean_reset.iloc[idx].copy()
        
        # Refit Peak
        try:
            m_b_peak = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + max_centripetal_accel_z", data=sample).fit()
            boot_peak_slopes.append(m_b_peak.params["max_centripetal_accel_z"])
        except:
            pass
            
        # Refit P90
        try:
            m_b_p90 = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + p90_centripetal_accel_z", data=sample).fit()
            boot_p90_slopes.append(m_b_p90.params["p90_centripetal_accel_z"])
        except:
            pass

    ci_peak_boot = [np.quantile(boot_peak_slopes, 0.025), np.quantile(boot_peak_slopes, 0.975)]
    p_peak_boot = 2 * min(np.mean(np.array(boot_peak_slopes) <= 0), np.mean(np.array(boot_peak_slopes) >= 0))

    ci_p90_boot = [np.quantile(boot_p90_slopes, 0.025), np.quantile(boot_p90_slopes, 0.975)]
    p_p90_boot = 2 * min(np.mean(np.array(boot_p90_slopes) <= 0), np.mean(np.array(boot_p90_slopes) >= 0))

    print(f"Peak Bend Bootstrap: mean beta = {np.mean(boot_peak_slopes):+.4f}, 95% CI = [{ci_peak_boot[0]:+.4f}, {ci_peak_boot[1]:+.4f}], p = {p_peak_boot:.4f}")
    print(f"P90 Bend Bootstrap:  mean beta = {np.mean(boot_p90_slopes):+.4f}, 95% CI = [{ci_p90_boot[0]:+.4f}, {ci_p90_boot[1]:+.4f}], p = {p_p90_boot:.4f}")

    # 6. INFLUENCE & LEAVE-ONE-ATHLETE-OUT DIAGNOSTICS
    print("\n--- 5. INFLUENTIAL ATHLETES & SENSITIVITY ---")
    influence_peak = ols_peak_raw.get_influence()
    cooks_d_peak = influence_peak.cooks_distance[0]
    dfbetas_peak = influence_peak.dfbetas[:, 4]

    clean["cooks_d"] = cooks_d_peak
    clean["dfbeta_bend"] = dfbetas_peak

    top_influential = clean.sort_values("cooks_d", ascending=False)[["display_name", "draft_year", "quick_pressure_rate", "max_centripetal_accel", "cooks_d", "dfbeta_bend"]].head(5)
    print("Top 5 Influential Athletes (Cook's D):")
    print(top_influential.to_string(index=False))

    # Check model without single most influential athlete
    top_athlete = top_influential.iloc[0]["display_name"]
    clean_no_top = clean[clean["display_name"] != top_athlete].copy()
    m_no_top = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + max_centripetal_accel_z", data=clean_no_top).fit()
    print(f"\nDropping top influential ({top_athlete}):")
    print(f"  Peak Bend slope: {m_no_top.params['max_centripetal_accel_z']:+.4f} (p = {m_no_top.pvalues['max_centripetal_accel_z']:.4f}, R2 = {m_no_top.rsquared:.4f})")

    # 7. LEAVE-ONE-DRAFT-YEAR-OUT CROSS-VALIDATION
    print("\n--- 6. LEAVE-ONE-DRAFT-YEAR-OUT (LODYO) CROSS VALIDATION ---")
    lodyo_results = {}
    for year in sorted(clean["draft_year"].unique()):
        train = clean[clean["draft_year"] != year]
        test = clean[clean["draft_year"] == year]

        # Fit on train
        mb = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z", data=train).fit()
        ma_peak = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + max_centripetal_accel_z", data=train).fit()
        ma_p90 = smf.ols("quick_pressure_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_imputed_z + p90_centripetal_accel_z", data=train).fit()

        rmse_base = float(np.sqrt(mean_squared_error(test["quick_pressure_rate"], mb.predict(test))))
        rmse_peak = float(np.sqrt(mean_squared_error(test["quick_pressure_rate"], ma_peak.predict(test))))
        rmse_p90 = float(np.sqrt(mean_squared_error(test["quick_pressure_rate"], ma_p90.predict(test))))

        lift_peak = (rmse_base - rmse_peak) / rmse_base * 100
        lift_p90 = (rmse_base - rmse_p90) / rmse_base * 100

        lodyo_results[int(year)] = {
            "n_test": len(test),
            "rmse_base": rmse_base,
            "rmse_peak": rmse_peak,
            "lift_peak_pct": lift_peak,
            "rmse_p90": rmse_p90,
            "lift_p90_pct": lift_p90
        }
        print(f"  Cohort {year} (N={len(test)}): Base RMSE={rmse_base:.4f} | Peak Lift={lift_peak:+.2f}% | P90 Lift={lift_p90:+.2f}%")

    # Compile comprehensive machine-readable results
    results = {
        "candidate": "Cand_A_EDGE_Bend",
        "sample_size_estimation": N,
        "sample_size_qualified": len(df[df["rush_opps"] >= 20]),
        "cohort_counts": clean["draft_year"].value_counts().to_dict(),
        "retest_reliability": retest_stats,
        "models": {
            "baseline": {
                "r2": float(m_base.rsquared),
                "r2_adj": float(m_base.rsquared_adj),
                "f_stat": float(m_base.fvalue),
                "p_val": float(m_base.f_pvalue)
            },
            "peak_bend": {
                "r2": float(m_aug_peak.rsquared),
                "r2_adj": float(m_aug_peak.rsquared_adj),
                "delta_r2": float(m_aug_peak.rsquared - m_base.rsquared),
                "coef": float(m_aug_peak.params["max_centripetal_accel_z"]),
                "se_ols": float(m_aug_peak.bse["max_centripetal_accel_z"]),
                "p_ols": float(m_aug_peak.pvalues["max_centripetal_accel_z"]),
                "se_hc3": float(hc3_peak.bse[4]),
                "p_hc3": float(hc3_peak.pvalues[4]),
                "ci_95_hc3": [float(hc3_peak.conf_int()[4][0]), float(hc3_peak.conf_int()[4][1])],
                "f_test_f": float(f_test_peak[0]),
                "f_test_p": float(f_test_peak[1]),
                "glm_or": float(np.exp(glm_peak.params["max_centripetal_accel_z"])),
                "glm_p": float(glm_peak.pvalues["max_centripetal_accel_z"]),
                "quasi_binomial_p": float(p_quasi_peak),
                "dispersion_phi": float(phi_peak),
                "bootstrap_ci_95": ci_peak_boot,
                "bootstrap_p": float(p_peak_boot)
            },
            "p90_bend": {
                "r2": float(m_aug_p90.rsquared),
                "r2_adj": float(m_aug_p90.rsquared_adj),
                "delta_r2": float(m_aug_p90.rsquared - m_base.rsquared),
                "coef": float(m_aug_p90.params["p90_centripetal_accel_z"]),
                "se_ols": float(m_aug_p90.bse["p90_centripetal_accel_z"]),
                "p_ols": float(m_aug_p90.pvalues["p90_centripetal_accel_z"]),
                "se_hc3": float(hc3_p90.bse[4]),
                "p_hc3": float(hc3_p90.pvalues[4]),
                "ci_95_hc3": [float(hc3_p90.conf_int()[4][0]), float(hc3_p90.conf_int()[4][1])],
                "f_test_f": float(f_test_p90[0]),
                "f_test_p": float(f_test_p90[1]),
                "glm_or": float(np.exp(glm_p90.params["p90_centripetal_accel_z"])),
                "glm_p": float(glm_p90.pvalues["p90_centripetal_accel_z"]),
                "quasi_binomial_p": float(p_quasi_p90),
                "dispersion_phi": float(phi_p90),
                "bootstrap_ci_95": ci_p90_boot,
                "bootstrap_p": float(p_p90_boot)
            }
        },
        "lodyo": lodyo_results
    }

    with open(output_json, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nMachine-readable results saved to: {output_json}")
    return results

if __name__ == "__main__":
    run_pilot_a()
