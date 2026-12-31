"""
src/experiments/pilot_b_tackle_pass_pro.py
Pilot Experiment B: Rigorous evaluation of Offensive Tackle Pass Protection Mechanics
(PASS_RUSH_DROP & PASS_PRO_MIRROR_DRILL vs. Pressure Allowed Rate).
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

def run_pilot_b(
    ct_path="data/combine_tracking.csv",
    players_path="data/players.csv",
    cr_path="data/combine_results.csv",
    pp_path="data/player_play.csv",
    games_path="data/games.csv",
    output_json="validation/pilot_b_results.json"
):
    print("="*70)
    print("PILOT EXPERIMENT B: OFFENSIVE TACKLE PASS PROTECTION MECHANICS")
    print("="*70)

    # 1. TRACKING AUDIT & PER-ATTEMPT EXTRACTION
    print("\n--- 1. COMBINE TRACKING AUDIT & KICK-SLIDE EXTRACTION ---")
    ct = pd.read_csv(ct_path, low_memory=False)
    players = pd.read_csv(players_path)
    cr = pd.read_csv(cr_path)
    games = pd.read_csv(games_path)
    pp = pd.read_csv(pp_path, low_memory=False)

    # Filter Offensive Linemen and Tackles specifically
    ol_players = players[players["nfl_position"].isin(["T", "G", "C"])].copy()
    ol_ids = set(ol_players["nfl_id"])
    tackle_ids = set(players[players["nfl_position"] == "T"]["nfl_id"])

    drop_raw = ct[
        (ct["drill_name"] == "PASS_RUSH_DROP") &
        (ct["entity_type"] == "PLAYER") &
        (ct["nfl_id"].isin(ol_ids))
    ].copy()

    drop_raw["time"] = pd.to_datetime(drop_raw["time"])
    drop_raw = drop_raw.sort_values(["nfl_id", "attempt", "time"]).reset_index(drop=True)

    print(f"Total OL Pass Rush Drop frames: {len(drop_raw):,}")
    print(f"Unique OL in tracking: {drop_raw['nfl_id'].nunique()} (Tackles: {len(set(drop_raw['nfl_id']) & tackle_ids)})")

    reps = []
    for (pid, att), g in drop_raw.groupby(["nfl_id", "attempt"]):
        if len(g) < 10:
            continue
        t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        s = g["s"].to_numpy()

        w = min(7, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if w < 5:
            continue

        x_s = savgol_filter(x, w, 2)
        y_s = savgol_filter(y, w, 2)

        vx = savgol_filter(x, w, 2, deriv=1, delta=0.1)
        vy = savgol_filter(y, w, 2, deriv=1, delta=0.1)
        v = np.hypot(vx, vy)

        ax = savgol_filter(x, w, 2, deriv=2, delta=0.1)
        ay = savgol_filter(y, w, 2, deriv=2, delta=0.1)
        a = np.hypot(ax, ay)

        # Set depth: max displacement from initial stance
        dx = x_s - x_s[0]
        dy = y_s - y_s[0]
        disp = np.hypot(dx, dy)
        set_depth = float(np.max(disp))

        # Peak kick-slide velocity
        peak_speed = float(np.max(v))
        # Peak deceleration / anchor braking
        peak_accel = float(np.max(a))

        # Anchor stabilization: mean speed in final 0.5s of the rep
        final_speed = float(np.mean(v[-5:])) if len(v) >= 5 else float(v[-1])

        reps.append({
            "nfl_id": int(pid),
            "attempt": int(att),
            "draft_year": int(g["draft_year"].iloc[0]),
            "n_frames": len(g),
            "duration_s": float(t[-1] - t[0]),
            "set_depth": set_depth,
            "peak_speed": peak_speed,
            "peak_accel": peak_accel,
            "final_speed": final_speed
        })

    reps_df = pd.DataFrame(reps)
    print(f"Total valid attempt reps extracted: {len(reps_df)}")

    # 2. TEST-RETEST RELIABILITY (Rep 1 vs Rep 2)
    reps_df["rep_order"] = reps_df.groupby("nfl_id")["attempt"].rank(method="first")
    repeats = reps_df[reps_df["rep_order"].isin([1.0, 2.0])].pivot_table(
        index="nfl_id", columns="rep_order",
        values=["set_depth", "peak_speed", "peak_accel", "final_speed"]
    )
    valid_retest = repeats.dropna()
    n_retest = len(valid_retest)
    print(f"\nOL Athletes with repeated attempts: N = {n_retest}")

    retest_stats = {}
    for feat in ["set_depth", "peak_speed", "peak_accel", "final_speed"]:
        r, p = stats.pearsonr(valid_retest[feat][1.0], valid_retest[feat][2.0])
        z = np.arctanh(r)
        se_z = 1.0 / np.sqrt(n_retest - 3) if n_retest > 3 else np.nan
        ci_low = np.tanh(z - 1.96 * se_z) if not np.isnan(se_z) else np.nan
        ci_high = np.tanh(z + 1.96 * se_z) if not np.isnan(se_z) else np.nan
        retest_stats[feat] = {
            "r": float(r), "p": float(p), "ci_95": [float(ci_low), float(ci_high)]
        }
        print(f"  {feat}: Pearson r = {r:+.3f} (p = {p:.3f}, 95% CI: [{ci_low:+.2f}, {ci_high:+.2f}])")

    # Aggregate to athlete level
    athlete_ol = reps_df.groupby("nfl_id").agg({
        "set_depth": "mean",
        "peak_speed": "mean",
        "peak_accel": "mean",
        "final_speed": "mean",
        "attempt": "count"
    }).rename(columns={"attempt": "n_drop_reps"}).reset_index()

    # 3. NFL REGULAR-SEASON ROOKIE PASS PROTECTION OUTCOME AUDIT
    print("\n--- 2. NFL REGULAR-SEASON ROOKIE PASS PROTECTION OUTCOME AUDIT ---")
    pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp_games = pp_games.merge(ol_players[["nfl_id", "draft_year", "nfl_position", "display_name", "draft_overall_pick"]], on="nfl_id", how="inner")

    rookie_reg_ol = pp_games[
        (pp_games["season"] == pp_games["draft_year"]) &
        (pp_games["season_type"] == "REG")
    ].copy()

    # Confirmed pass protection snaps (pressure_allowed not null)
    pass_prot_plays = rookie_reg_ol[rookie_reg_ol["pressure_allowed"].notna()].copy()
    pass_prot_plays["pressure_allowed_num"] = (pass_prot_plays["pressure_allowed"] == True).astype(float)
    pass_prot_plays["sack_allowed_num"] = (pass_prot_plays["sack_allowed"] == True).astype(float)
    print(f"Total confirmed rookie regular-season pass-protection snaps: {len(pass_prot_plays):,}")

    player_ol_stats = pass_prot_plays.groupby("nfl_id").agg(
        pass_snaps=("pressure_allowed", "count"),
        pressures_allowed=("pressure_allowed_num", "sum"),
        sacks_allowed=("sack_allowed_num", "sum"),
        mean_peak_prob=("peak_pressure_probability_allowed", "mean")
    ).reset_index()
    player_ol_stats["pressure_rate"] = player_ol_stats["pressures_allowed"].astype(float) / player_ol_stats["pass_snaps"].astype(float)

    # Merge dataset
    df_ol = ol_players.merge(cr[["nfl_id", "ten_yd_split", "forty", "combine_weight", "arm_length"]], on="nfl_id", how="left")
    df_ol = df_ol.merge(athlete_ol, on="nfl_id", how="inner")
    df_ol = df_ol.merge(player_ol_stats, on="nfl_id", how="inner")

    print(f"Total OL with tracking + pass protection: N = {len(df_ol)}")
    print(f"With pass_snaps >= 50: N = {len(df_ol[df_ol['pass_snaps'] >= 50])} (Tackles: {len(df_ol[(df_ol['pass_snaps'] >= 50) & (df_ol['nfl_position'] == 'T')])})")

    # Clean numeric columns
    for col in ["ten_yd_split", "forty", "combine_weight", "arm_length", "draft_overall_pick"]:
        df_ol[col] = pd.to_numeric(df_ol[col], errors="coerce")
    df_ol["draft_overall_pick_imputed"] = df_ol["draft_overall_pick"].fillna(260.0).astype(float)

    # 4. TACKLES-SPECIFIC ESTIMATION (PRIMARY PILOT B COHORT)
    print("\n--- 3. ECONOMETRIC ESTIMATION: OFFENSIVE TACKLES (N = 24 / N = 20 COMPLETE CASE) ---")
    tackles_50 = df_ol[(df_ol["nfl_position"] == "T") & (df_ol["pass_snaps"] >= 50)].copy()
    tackles_clean = tackles_50[tackles_50["ten_yd_split"].notna()].copy()

    N_tackles = len(tackles_clean)
    print(f"Tackles Estimation Sample (Complete Case with 10-split): N = {N_tackles}")
    print(f"Total Tackles with >=50 snaps (relaxing 10-split): N = {len(tackles_50)}")

    # Standardize predictors strictly within Tackles estimation sample
    for col in ["combine_weight", "arm_length", "draft_overall_pick_imputed", "ten_yd_split", "peak_speed", "set_depth", "peak_accel"]:
        tackles_clean[f"{col}_z"] = (tackles_clean[col] - tackles_clean[col].mean()) / tackles_clean[col].std()

    # Baseline Model: Weight, Arm Length, Draft Pick
    m_t_base = smf.ols("pressure_rate ~ combine_weight_z + arm_length_z + draft_overall_pick_imputed_z", data=tackles_clean).fit()

    # Augmented 1: Peak Kick-Slide Velocity
    m_t_aug_speed = smf.ols("pressure_rate ~ combine_weight_z + arm_length_z + draft_overall_pick_imputed_z + peak_speed_z", data=tackles_clean).fit()
    f_test_speed = m_t_aug_speed.compare_f_test(m_t_base)

    # Augmented 2: Set Depth
    m_t_aug_depth = smf.ols("pressure_rate ~ combine_weight_z + arm_length_z + draft_overall_pick_imputed_z + set_depth_z", data=tackles_clean).fit()
    f_test_depth = m_t_aug_depth.compare_f_test(m_t_base)

    print(f"Tackles Baseline OLS: R2 = {m_t_base.rsquared:.4f}, Adj R2 = {m_t_base.rsquared_adj:.4f}")
    print(f"Tackles + Peak Speed: R2 = {m_t_aug_speed.rsquared:.4f}, Adj R2 = {m_t_aug_speed.rsquared_adj:.4f}, delta R2 = +{m_t_aug_speed.rsquared - m_t_base.rsquared:.4f}, F = {f_test_speed[0]:.2f}, p = {f_test_speed[1]:.4f}")
    print(f"Tackles + Set Depth:  R2 = {m_t_aug_depth.rsquared:.4f}, Adj R2 = {m_t_aug_depth.rsquared_adj:.4f}, delta R2 = +{m_t_aug_depth.rsquared - m_t_base.rsquared:.4f}, F = {f_test_depth[0]:.2f}, p = {f_test_depth[1]:.4f}")

    print("\nTackles Baseline Coefficients:")
    print(m_t_base.summary().tables[1])
    print("\nTackles + Peak Kick-Slide Speed Coefficients:")
    print(m_t_aug_speed.summary().tables[1])

    # HC3 Robust on Tackles
    X_speed = sm.add_constant(tackles_clean[["combine_weight_z", "arm_length_z", "draft_overall_pick_imputed_z", "peak_speed_z"]])
    y_t = tackles_clean["pressure_rate"]
    ols_t_speed_raw = sm.OLS(y_t, X_speed).fit()
    hc3_t_speed = ols_t_speed_raw.get_robustcov_results(cov_type="HC3")

    print("\nTackles HC3 Robust Standard Errors (Peak Speed):")
    print(f"  coef = {hc3_t_speed.params[4]:+.4f}, SE = {hc3_t_speed.bse[4]:.4f}, t = {hc3_t_speed.tvalues[4]:+.3f}, p = {hc3_t_speed.pvalues[4]:.4f}")

    # 5. POOLED ALL-OL COHORT ESTIMATION (N = 57 / N = 46 COMPLETE CASE)
    print("\n--- 4. POOLED ALL-OL COHORT ESTIMATION (TACKLES + GUARDS + CENTERS, N = 46) ---")
    ol_clean = df_ol[(df_ol["pass_snaps"] >= 50) & df_ol["ten_yd_split"].notna()].copy()
    print(f"All-OL Complete Case Sample: N = {len(ol_clean)} (T={len(ol_clean[ol_clean['nfl_position']=='T'])}, G={len(ol_clean[ol_clean['nfl_position']=='G'])}, C={len(ol_clean[ol_clean['nfl_position']=='C'])})")

    for col in ["combine_weight", "arm_length", "draft_overall_pick_imputed", "ten_yd_split", "peak_speed", "set_depth"]:
        ol_clean[f"{col}_z"] = (ol_clean[col] - ol_clean[col].mean()) / ol_clean[col].std()

    m_ol_base = smf.ols("pressure_rate ~ combine_weight_z + arm_length_z + draft_overall_pick_imputed_z + C(nfl_position)", data=ol_clean).fit()
    m_ol_aug = smf.ols("pressure_rate ~ combine_weight_z + arm_length_z + draft_overall_pick_imputed_z + C(nfl_position) + peak_speed_z", data=ol_clean).fit()
    f_test_ol = m_ol_aug.compare_f_test(m_ol_base)

    print(f"All-OL Baseline OLS: R2 = {m_ol_base.rsquared:.4f}, Adj R2 = {m_ol_base.rsquared_adj:.4f}")
    print(f"All-OL + Peak Speed: R2 = {m_ol_aug.rsquared:.4f}, Adj R2 = {m_ol_aug.rsquared_adj:.4f}, delta R2 = +{m_ol_aug.rsquared - m_ol_base.rsquared:.4f}, F = {f_test_ol[0]:.2f}, p = {f_test_ol[1]:.4f}")
    print("\nAll-OL + Peak Speed Coefficients:")
    print(m_ol_aug.summary().tables[1])

    # 6. ATHLETE BOOTSTRAP ON TACKLES (2,000 RESAMPLES)
    print("\n--- 5. ATHLETE-LEVEL BOOTSTRAP ON TACKLES (2,000 RESAMPLES) ---")
    np.random.seed(42)
    B = 2000
    boot_speed_slopes = []
    tackles_clean_reset = tackles_clean.reset_index(drop=True)

    for _ in range(B):
        idx = np.random.choice(len(tackles_clean_reset), size=len(tackles_clean_reset), replace=True)
        sample = tackles_clean_reset.iloc[idx].copy()
        try:
            mb = smf.ols("pressure_rate ~ combine_weight_z + arm_length_z + draft_overall_pick_imputed_z + peak_speed_z", data=sample).fit()
            boot_speed_slopes.append(mb.params["peak_speed_z"])
        except:
            pass

    ci_speed_boot = [np.quantile(boot_speed_slopes, 0.025), np.quantile(boot_speed_slopes, 0.975)]
    p_speed_boot = 2 * min(np.mean(np.array(boot_speed_slopes) <= 0), np.mean(np.array(boot_speed_slopes) >= 0))
    print(f"Tackles Peak Speed Bootstrap: mean beta = {np.mean(boot_speed_slopes):+.4f}, 95% CI = [{ci_speed_boot[0]:+.4f}, {ci_speed_boot[1]:+.4f}], p = {p_speed_boot:.4f}")

    # 7. INFLUENCE DIAGNOSTICS ON TACKLES
    influence_t = ols_t_speed_raw.get_influence()
    cooks_d_t = influence_t.cooks_distance[0]
    tackles_clean["cooks_d"] = cooks_d_t
    top_inf_t = tackles_clean.sort_values("cooks_d", ascending=False)[["display_name", "draft_year", "pressure_rate", "peak_speed", "cooks_d"]].head(5)
    print("\nTop 5 Influential Tackles (Cook's D):")
    print(top_inf_t.to_string(index=False))

    results = {
        "candidate": "Cand_B_Tackle_Pass_Protection",
        "sample_size_tackles_estimation": N_tackles,
        "sample_size_tackles_qualified": len(tackles_50),
        "sample_size_all_ol_estimation": len(ol_clean),
        "retest_reliability": retest_stats,
        "tackles_models": {
            "baseline": {
                "r2": float(m_t_base.rsquared),
                "r2_adj": float(m_t_base.rsquared_adj),
                "draft_pick_coef": float(m_t_base.params["draft_overall_pick_imputed_z"]),
                "draft_pick_p": float(m_t_base.pvalues["draft_overall_pick_imputed_z"])
            },
            "augmented_peak_speed": {
                "r2": float(m_t_aug_speed.rsquared),
                "r2_adj": float(m_t_aug_speed.rsquared_adj),
                "delta_r2": float(m_t_aug_speed.rsquared - m_t_base.rsquared),
                "coef": float(m_t_aug_speed.params["peak_speed_z"]),
                "se_ols": float(m_t_aug_speed.bse["peak_speed_z"]),
                "p_ols": float(m_t_aug_speed.pvalues["peak_speed_z"]),
                "se_hc3": float(hc3_t_speed.bse[4]),
                "p_hc3": float(hc3_t_speed.pvalues[4]),
                "ci_95_hc3": [float(hc3_t_speed.conf_int()[4][0]), float(hc3_t_speed.conf_int()[4][1])],
                "f_test_f": float(f_test_speed[0]),
                "f_test_p": float(f_test_speed[1]),
                "bootstrap_ci_95": ci_speed_boot,
                "bootstrap_p": float(p_speed_boot)
            },
            "augmented_set_depth": {
                "r2": float(m_t_aug_depth.rsquared),
                "r2_adj": float(m_t_aug_depth.rsquared_adj),
                "delta_r2": float(m_t_aug_depth.rsquared - m_t_base.rsquared),
                "coef": float(m_t_aug_depth.params["set_depth_z"]),
                "p_ols": float(m_t_aug_depth.pvalues["set_depth_z"]),
                "f_test_f": float(f_test_depth[0]),
                "f_test_p": float(f_test_depth[1])
            }
        },
        "all_ol_models": {
            "baseline_r2": float(m_ol_base.rsquared),
            "augmented_r2": float(m_ol_aug.rsquared),
            "delta_r2": float(m_ol_aug.rsquared - m_ol_base.rsquared),
            "coef": float(m_ol_aug.params["peak_speed_z"]),
            "p_ols": float(m_ol_aug.pvalues["peak_speed_z"]),
            "f_test_p": float(f_test_ol[1])
        }
    }

    with open(output_json, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nMachine-readable results saved to: {output_json}")
    return results

if __name__ == "__main__":
    run_pilot_b()
