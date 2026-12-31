"""
test_three_alternatives.py
Rigorously evaluates three serious alternatives against the primary EDGE Bend hypothesis:
1. Alternative A: DL Short Shuttle Tracked Burst/Braking -> Rookie Pressure Rate
2. Alternative B: WR Route Drill Braking Deceleration -> In-Game Separation on Cutting Routes
3. Alternative C: OT Pass Rush Drop Kick-Slide Speed -> Rookie Pressure Allowed Rate

All models fit baseline vs augmented specifications with HC3 robust inference.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.signal import savgol_filter

def run_alternative_tests():
    print("=== TESTING THREE SERIOUS ALTERNATIVE HYPOTHESES ===")
    
    ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
    players = pd.read_csv("data/players.csv")
    cr = pd.read_csv("data/combine_results.csv")
    games = pd.read_csv("data/games.csv")
    pp = pd.read_csv("data/player_play.csv", low_memory=False)
    
    pp_games = pp.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp_games = pp_games.merge(players[["nfl_id", "draft_year", "nfl_position"]], on="nfl_id", how="left")
    pp_reg = pp_games[(pp_games["season_type"] == "REG") & (pp_games["season"] == pp_games["draft_year"])].copy()

    # -------------------------------------------------------------
    # ALTERNATIVE A: DL SHORT SHUTTLE BURST -> ROOKIE QUICK PRESSURE RATE
    # -------------------------------------------------------------
    print("\n--- ALTERNATIVE A: DL SHORT SHUTTLE BURST -> PRESSURE RATE ---")
    dl_ids = set(cr[cr["combine_position"] == "DL"]["nfl_id"])
    shuttle_ct = ct[(ct["drill_name"] == "SHORT_SHUTTLE") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(dl_ids))].copy()
    
    shuttle_burst = []
    for event_id, g in shuttle_ct.groupby("event_id"):
        if len(g) < 20:
            continue
        g = g.sort_values("time")
        t = (pd.to_datetime(g["time"]) - pd.to_datetime(g["time"]).iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        w = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if w < 5:
            continue
        xs = savgol_filter(x, w, 2)
        ys = savgol_filter(y, w, 2)
        dx = np.gradient(xs, t)
        dy = np.gradient(ys, t)
        d2x = np.gradient(dx, t)
        d2y = np.gradient(dy, t)
        v = np.hypot(dx, dy)
        a_tan = (d2x * dx + d2y * dy) / np.maximum(v, 0.25)
        shuttle_burst.append({
            "nfl_id": int(g["nfl_id"].iloc[0]),
            "event_id": event_id,
            "max_burst": float(np.max(a_tan)),
            "min_brake": float(np.min(a_tan))
        })
    df_sb = pd.DataFrame(shuttle_burst).groupby("nfl_id").agg(
        shuttle_burst=("max_burst", "mean"),
        shuttle_brake=("min_brake", "mean")
    ).reset_index()
    
    # DL pass rush opportunities and quick pressures
    edge_ids = set(players[players["nfl_position"].isin(["DE", "OLB"])]["nfl_id"])
    edge_pp = pp_reg[pp_reg["nfl_id"].isin(edge_ids) & pp_reg["pass_result"].notna() & (pp_reg["play_nullified_by_penalty"] != "Y")].copy()
    edge_opps = edge_pp[edge_pp["coverage_assignment"].isna() | (edge_pp["coverage_assignment"] == "NO_ASSIGNMENT")]
    
    edge_opps["quick_pressure_num"] = pd.to_numeric(edge_opps["quick_pressure"], errors="coerce").fillna(0.0)
    dl_prod = edge_opps.groupby("nfl_id").agg(
        opps=("pass_result", "count"),
        qp=("quick_pressure_num", "sum")
    ).reset_index()
    dl_prod["qp_rate"] = dl_prod["qp"] / dl_prod["opps"]
    
    df_alt_a = cr[cr["combine_position"] == "DL"].merge(df_sb, on="nfl_id", how="inner")
    df_alt_a = df_alt_a.merge(dl_prod[dl_prod["opps"] >= 20], on="nfl_id", how="inner")
    df_alt_a = df_alt_a.merge(players[["nfl_id", "draft_overall_pick"]], on="nfl_id", how="left")
    print(f"Alt A Qualified Cohort: N = {len(df_alt_a)} EDGE rushers who ran the short shuttle")
    if len(df_alt_a) >= 8:
        for col in ["ten_yd_split", "combine_weight", "draft_overall_pick", "shuttle_burst"]:
            df_alt_a[f"{col}_z"] = (df_alt_a[col] - df_alt_a[col].mean()) / df_alt_a[col].std()
        df_alt_a_clean = df_alt_a.dropna(subset=["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_z", "shuttle_burst_z"])
        print(f"Complete cases: N = {len(df_alt_a_clean)}")
        m_a_base = smf.ols("qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_z", data=df_alt_a_clean).fit()
        m_a_aug = smf.ols("qp_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_z + shuttle_burst_z", data=df_alt_a_clean).fit(cov_type="HC3")
        print(f"Alt A Baseline R2 = {m_a_base.rsquared:.4f}")
        print(f"Alt A Augmented R2 = {m_a_aug.rsquared:.4f}, Delta R2 = {m_a_aug.rsquared - m_a_base.rsquared:+.4f}")
        print(f"Shuttle Burst beta = {m_a_aug.params['shuttle_burst_z']:+.4f}, HC3 p = {m_a_aug.pvalues['shuttle_burst_z']:.4f}")

    # -------------------------------------------------------------
    # ALTERNATIVE B: WR ROUTE BRAKING -> SEPARATION ON CUTTING ROUTES
    # -------------------------------------------------------------
    print("\n--- ALTERNATIVE B: WR ROUTE BRAKING -> IN-GAME SEPARATION ---")
    wr_ids = set(cr[cr["combine_position"] == "WR"]["nfl_id"])
    route_drills = ["DAGGER_ROUTE_LEFT", "CURL_ROUTE_RIGHT", "SLANT_ROUTE_LEFT"]
    route_ct = ct[(ct["drill_name"].isin(route_drills)) & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(wr_ids))].copy()
    
    wr_brakes = []
    for event_id, g in route_ct.groupby("event_id"):
        if len(g) < 20:
            continue
        g = g.sort_values("time")
        t = (pd.to_datetime(g["time"]) - pd.to_datetime(g["time"]).iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        w = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if w < 5:
            continue
        xs = savgol_filter(x, w, 2)
        ys = savgol_filter(y, w, 2)
        dx = np.gradient(xs, t)
        dy = np.gradient(ys, t)
        d2x = np.gradient(dx, t)
        d2y = np.gradient(dy, t)
        v = np.hypot(dx, dy)
        a_tan = (d2x * dx + d2y * dy) / np.maximum(v, 0.25)
        wr_brakes.append({
            "nfl_id": int(g["nfl_id"].iloc[0]),
            "event_id": event_id,
            "min_brake": float(np.min(a_tan))
        })
    df_wb = pd.DataFrame(wr_brakes).groupby("nfl_id").agg(route_brake=("min_brake", "mean")).reset_index()
    
    wr_pp = pp_reg[pp_reg["nfl_id"].isin(wr_ids) & pp_reg["separation_at_pass_forward"].notna()].copy()
    wr_pp["sep_num"] = pd.to_numeric(wr_pp["separation_at_pass_forward"], errors="coerce")
    wr_sep = wr_pp[wr_pp["route_ran"].isin(["SLANT", "OUT", "IN", "CORNER", "HITCH"])].groupby("nfl_id").agg(
        routes=("route_ran", "count"),
        mean_sep=("sep_num", "mean")
    ).reset_index()
    
    df_alt_b = cr[cr["combine_position"] == "WR"].merge(df_wb, on="nfl_id", how="inner")
    df_alt_b = df_alt_b.merge(wr_sep[wr_sep["routes"] >= 20], on="nfl_id", how="inner")
    df_alt_b = df_alt_b.merge(players[["nfl_id", "draft_overall_pick"]], on="nfl_id", how="left")
    print(f"Alt B Qualified Cohort: N = {len(df_alt_b)} WRs with >=20 cutting routes")
    if len(df_alt_b) >= 10:
        for col in ["forty", "combine_weight", "draft_overall_pick", "route_brake"]:
            df_alt_b[f"{col}_z"] = (df_alt_b[col] - df_alt_b[col].mean()) / df_alt_b[col].std()
        df_alt_b_clean = df_alt_b.dropna(subset=["forty_z", "combine_weight_z", "draft_overall_pick_z", "route_brake_z"])
        print(f"Complete cases: N = {len(df_alt_b_clean)}")
        m_b_base = smf.ols("mean_sep ~ forty_z + combine_weight_z + draft_overall_pick_z", data=df_alt_b_clean).fit()
        m_b_aug = smf.ols("mean_sep ~ forty_z + combine_weight_z + draft_overall_pick_z + route_brake_z", data=df_alt_b_clean).fit(cov_type="HC3")
        print(f"Alt B Baseline R2 = {m_b_base.rsquared:.4f}")
        print(f"Alt B Augmented R2 = {m_b_aug.rsquared:.4f}, Delta R2 = {m_b_aug.rsquared - m_b_base.rsquared:+.4f}")
        print(f"Route Brake beta = {m_b_aug.params['route_brake_z']:+.4f}, HC3 p = {m_b_aug.pvalues['route_brake_z']:.4f}")

    # -------------------------------------------------------------
    # ALTERNATIVE C: OT KICK-SLIDE SPEED -> PRESSURE ALLOWED RATE
    # -------------------------------------------------------------
    print("\n--- ALTERNATIVE C: OT KICK-SLIDE SPEED -> PRESSURE ALLOWED RATE ---")
    ot_ids = set(players[players["nfl_position"] == "T"]["nfl_id"])
    drop_ct = ct[(ct["drill_name"] == "PASS_RUSH_DROP") & (ct["entity_type"] == "PLAYER") & (ct["nfl_id"].isin(ot_ids))].copy()
    
    ot_drops = []
    for event_id, g in drop_ct.groupby("event_id"):
        if len(g) < 20:
            continue
        g = g.sort_values("time")
        t = (pd.to_datetime(g["time"]) - pd.to_datetime(g["time"]).iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        w = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
        if w < 5:
            continue
        ys = savgol_filter(y, w, 2)
        dy = np.gradient(ys, t)
        ot_drops.append({
            "nfl_id": int(g["nfl_id"].iloc[0]),
            "event_id": event_id,
            "max_drop_speed": float(np.max(np.abs(dy))),
            "set_depth": float(np.max(y) - np.min(y))
        })
    df_ot = pd.DataFrame(ot_drops).groupby("nfl_id").agg(
        drop_speed=("max_drop_speed", "mean"),
        set_depth=("set_depth", "mean")
    ).reset_index()
    
    ot_pp = pp_reg[pp_reg["nfl_id"].isin(ot_ids) & pp_reg["pressure_allowed"].notna()].copy()
    ot_pp["pressure_num"] = pd.to_numeric(ot_pp["pressure_allowed"], errors="coerce").fillna(0.0)
    ot_prod = ot_pp.groupby("nfl_id").agg(
        snaps=("pressure_allowed", "count"),
        pressures=("pressure_num", "sum")
    ).reset_index()
    ot_prod["press_rate"] = ot_prod["pressures"] / ot_prod["snaps"]
    
    df_alt_c = cr[cr["combine_position"] == "OL"].merge(df_ot, on="nfl_id", how="inner")
    df_alt_c = df_alt_c.merge(ot_prod[ot_prod["snaps"] >= 50], on="nfl_id", how="inner")
    df_alt_c = df_alt_c.merge(players[["nfl_id", "draft_overall_pick"]], on="nfl_id", how="left")
    print(f"Alt C Qualified Cohort: N = {len(df_alt_c)} Offensive Tackles with >=50 pass snaps")
    if len(df_alt_c) >= 10:
        for col in ["ten_yd_split", "combine_weight", "draft_overall_pick", "drop_speed"]:
            df_alt_c[f"{col}_z"] = (df_alt_c[col] - df_alt_c[col].mean()) / df_alt_c[col].std()
        df_alt_c_clean = df_alt_c.dropna(subset=["ten_yd_split_z", "combine_weight_z", "draft_overall_pick_z", "drop_speed_z"])
        print(f"Complete cases: N = {len(df_alt_c_clean)}")
        m_c_base = smf.ols("press_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_z", data=df_alt_c_clean).fit()
        m_c_aug = smf.ols("press_rate ~ ten_yd_split_z + combine_weight_z + draft_overall_pick_z + drop_speed_z", data=df_alt_c_clean).fit(cov_type="HC3")
        print(f"Alt C Baseline R2 = {m_c_base.rsquared:.4f}")
        print(f"Alt C Augmented R2 = {m_c_aug.rsquared:.4f}, Delta R2 = {m_c_aug.rsquared - m_c_base.rsquared:+.4f}")
        print(f"Drop Speed beta = {m_c_aug.params['drop_speed_z']:+.4f}, HC3 p = {m_c_aug.pvalues['drop_speed_z']:.4f}")

if __name__ == "__main__":
    run_alternative_tests()
