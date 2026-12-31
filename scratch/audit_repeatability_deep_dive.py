import pandas as pd
import numpy as np
from scipy.signal import savgol_filter
from scipy import stats

# 1. Load players and tracking
players = pd.read_csv("data/players.csv")
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
q_cohort = pd.read_csv("data/pass_rusher_full_dataset.csv")
edge29 = q_cohort[
    (q_cohort["position_group"] == "EDGE") &
    (q_cohort["pass_rush_opps"] >= 20) &
    q_cohort["ten_yd_split"].notna()
]
edge29_ids = set(edge29["nfl_id"])

dl_pos = ["DE", "DT", "NT", "OLB"]
dl_players = players[players["nfl_position"].isin(dl_pos)].copy()
dl_map = dl_players.set_index("nfl_id")[["display_name", "nfl_position", "draft_year"]].to_dict("index")

hoop = ct[
    (ct["drill_name"] == "RUN_THE_HOOP_DRILL") &
    (ct["entity_type"] == "PLAYER") &
    (ct["nfl_id"].isin(dl_players["nfl_id"]))
].copy()
hoop["time"] = pd.to_datetime(hoop["time"])
hoop = hoop.sort_values(["event_id", "time"]).reset_index(drop=True)

# Raw event counts across all DL/EDGE
raw_event_counts = hoop.groupby("nfl_id")["event_id"].nunique()
print("="*80)
print("1. RAW TRACKING DATA COUNTS ACROSS ALL DL/EDGE (RUN THE HOOP)")
print("="*80)
print(f"Total DL/EDGE players with tracking: {len(raw_event_counts)}")
print(raw_event_counts.value_counts())

# Check 29 cohort in raw tracking
hoop_29 = hoop[hoop["nfl_id"].isin(edge29_ids)]
ev_29 = hoop_29.groupby("nfl_id")["event_id"].nunique()
print("\n" + "="*80)
print("2. RAW TRACKING DATA COUNTS FOR THE 29 ESTIMATION COHORT")
print("="*80)
print(f"Total players in 29 cohort with tracking: {len(ev_29)}")
print(ev_29.value_counts())

# Check quality filtering on each rep
hoop_records = []
for event_id, g in hoop.groupby("event_id"):
    n_frames = len(g)
    nid = int(g["nfl_id"].iloc[0])
    dy = int(g["draft_year"].iloc[0])
    
    # Filtering check
    pass_len = n_frames >= 20
    if not pass_len:
        print(f"Exclusion: event_id {event_id} for nfl_id {nid} has only {n_frames} frames (<20).")
        continue
        
    t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
    x, y, s = g["x"].to_numpy(), g["y"].to_numpy(), g["s"].to_numpy()
    
    win = min(11, len(x) if len(x) % 2 != 0 else len(x) - 1)
    if win < 5:
        print(f"Exclusion: event_id {event_id} for nfl_id {nid} has window {win} (<5).")
        continue
        
    x_s = savgol_filter(x, win, 2)
    y_s = savgol_filter(y, win, 2)
    
    dx = np.gradient(x_s, t)
    dy_g = np.gradient(y_s, t)
    d2x = np.gradient(dx, t)
    d2y = np.gradient(dy_g, t)
    
    v_sq = dx**2 + dy_g**2
    speed_denom = np.maximum(v_sq, 0.25)**1.5
    curvature = np.abs(dx * d2y - dy_g * d2x) / speed_denom
    a_c = v_sq * curvature
    
    hoop_records.append({
        "event_id": event_id,
        "nfl_id": nid,
        "draft_year": dy,
        "n_frames": n_frames,
        "max_centripetal_accel": float(np.max(a_c)),
        "p90_centripetal_accel": float(np.quantile(a_c, 0.90)),
        "mean_centripetal_accel": float(np.mean(a_c)),
        "peak_curvature": float(np.max(curvature)),
        "max_speed": float(np.max(s))
    })

df_reps = pd.DataFrame(hoop_records)
print("\n" + "="*80)
print(f"3. USABLE KINEMATIC REPS AFTER QUALITY FILTERING: {len(df_reps)} reps across {df_reps['nfl_id'].nunique()} players")
print("="*80)

# Repeated players
rep_counts = df_reps.groupby("nfl_id")["event_id"].count()
repeated_ids = rep_counts[rep_counts >= 2].index.tolist()
print(f"Number of players with >= 2 usable kinematic reps: {len(repeated_ids)}")

print("\n" + "="*80)
print("4. DETAILED CENSUS OF ALL 10 PLAYERS WITH REPEATED ATTEMPTS")
print("="*80)
rows = []
for nid in repeated_ids:
    info = dl_map[nid]
    pos_group = "EDGE" if info["nfl_position"] in ["DE", "OLB"] else "INTERIOR"
    in_29 = nid in edge29_ids
    player_reps = df_reps[df_reps["nfl_id"] == nid].sort_values("event_id").reset_index(drop=True)
    r1 = player_reps.iloc[0]
    r2 = player_reps.iloc[1]
    rows.append({
        "nfl_id": nid,
        "name": info["display_name"],
        "draft_year": info["draft_year"],
        "position": info["nfl_position"],
        "pos_group": pos_group,
        "in_29_cohort": in_29,
        "rep1_event": r1["event_id"],
        "rep1_frames": r1["n_frames"],
        "rep1_max_ac": r1["max_centripetal_accel"],
        "rep2_event": r2["event_id"],
        "rep2_frames": r2["n_frames"],
        "rep2_max_ac": r2["max_centripetal_accel"],
        "diff_max_ac": r2["max_centripetal_accel"] - r1["max_centripetal_accel"]
    })

df_audit = pd.DataFrame(rows)
print(df_audit.to_string(index=False))

# Calculate repeatability metrics
print("\n" + "="*80)
print("5. TEST-RETEST REPEATABILITY METRICS")
print("="*80)

def calc_reliability(sub_df, name):
    r1 = sub_df["rep1_max_ac"]
    r2 = sub_df["rep2_max_ac"]
    n = len(sub_df)
    r_pearson, p_pearson = stats.pearsonr(r1, r2)
    rho_spearman, p_spearman = stats.spearmanr(r1, r2)
    
    # 95% CI for Pearson r via Fisher z-transform
    z = np.arctanh(r_pearson)
    se_z = 1.0 / np.sqrt(n - 3)
    z_low, z_high = z - 1.96 * se_z, z + 1.96 * se_z
    ci_low, ci_high = np.tanh(z_low), np.tanh(z_high)
    
    # ICC(1,1) and ICC(2,1)
    # Between-subjects variance vs within-subject variance
    matrix = np.column_stack([r1, r2])
    k = 2
    row_means = np.mean(matrix, axis=1)
    grand_mean = np.mean(matrix)
    ss_total = np.sum((matrix - grand_mean)**2)
    ss_rows = k * np.sum((row_means - grand_mean)**2)
    ss_within = ss_total - ss_rows
    col_means = np.mean(matrix, axis=0)
    ss_cols = n * np.sum((col_means - grand_mean)**2)
    ss_resid = ss_within - ss_cols
    
    ms_rows = ss_rows / (n - 1)
    ms_within = ss_within / (n * (k - 1))
    ms_cols = ss_cols / (k - 1)
    ms_resid = ss_resid / ((n - 1) * (k - 1))
    
    # ICC(1,1): One-way random effects
    icc_1_1 = (ms_rows - ms_within) / (ms_rows + (k - 1) * ms_within)
    # ICC(2,1): Two-way random effects (single rater / trial)
    icc_2_1 = (ms_rows - ms_resid) / (ms_rows + (k - 1) * ms_resid + (k * (ms_cols - ms_resid) / n))
    # ICC(3,1): Two-way mixed (consistency)
    icc_3_1 = (ms_rows - ms_resid) / (ms_rows + (k - 1) * ms_resid)
    
    print(f"--- {name} (N = {n}) ---")
    print(f"Rep 1 Mean (SD): {r1.mean():.3f} ({r1.std():.3f}) yd/s^2")
    print(f"Rep 2 Mean (SD): {r2.mean():.3f} ({r2.std():.3f}) yd/s^2")
    print(f"Pearson r:       {r_pearson:.4f} (p = {p_pearson:.4f}, 95% CI: [{ci_low:.4f}, {ci_high:.4f}])")
    print(f"Spearman rho:    {rho_spearman:.4f} (p = {p_spearman:.4f})")
    print(f"ICC(1,1):        {icc_1_1:.4f}")
    print(f"ICC(2,1):        {icc_2_1:.4f}")
    print(f"ICC(3,1):        {icc_3_1:.4f}")

calc_reliability(df_audit, "ALL DEFENSIVE LINEMEN WITH 2 REPS")
calc_reliability(df_audit[df_audit["pos_group"] == "EDGE"], "EDGE RUSHERS WITH 2 REPS ONLY")
calc_reliability(df_audit[df_audit["in_29_cohort"] == True], "ESTIMATION COHORT WITH 2 REPS ONLY")
