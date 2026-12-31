import pandas as pd
import numpy as np
from scipy.signal import savgol_filter

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
players = pd.read_csv("data/players.csv")

dl_positions = ["DE", "DT", "NT", "OLB"]
dl_players = set(players[players["nfl_position"].isin(dl_positions)]["nfl_id"])

hoop = ct[
    (ct["drill_name"] == "RUN_THE_HOOP_DRILL") &
    (ct["entity_type"] == "PLAYER") &
    (ct["nfl_id"].isin(dl_players))
].copy()
hoop["time"] = pd.to_datetime(hoop["time"])
hoop = hoop.sort_values(["event_id", "time"]).reset_index(drop=True)

print(f"Total hoop frames: {len(hoop)}")
print(f"Unique attempts: {hoop['event_id'].nunique()}")
print(f"Unique players: {hoop['nfl_id'].nunique()}")

# Check sampling rate dt across all attempts
dt_all = []
jump_anomalies = []
coords_summary = []

for eid, g in hoop.groupby("event_id"):
    t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
    dt = np.diff(t)
    dt_all.extend(dt)
    
    # Check max displacement in 0.1s step
    dx = np.diff(g["x"].to_numpy())
    dy = np.diff(g["y"].to_numpy())
    step_dist = np.hypot(dx, dy)
    max_step = np.max(step_dist) if len(step_dist) > 0 else 0
    if max_step > 2.5: # >2.5 yards in 0.1s is >25 yd/s (~51 mph), clearly impossible
        jump_anomalies.append((eid, max_step))

print(f"dt stats: median = {np.median(dt_all):.4f}, min = {np.min(dt_all):.4f}, max = {np.max(dt_all):.4f}")
print(f"Tracking frame anomalies (>2.5 yd step): {len(jump_anomalies)}")

# Now test sensitivity of kinematic features across smoothing windows
def extract_features_with_window(win, poly=2, edge_trim=5):
    records = []
    for eid, g in hoop.groupby("event_id"):
        if len(g) < win + 2:
            continue
        t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        s = g["s"].to_numpy()
        
        x_s = savgol_filter(x, win, poly)
        y_s = savgol_filter(y, win, poly)
        
        dx = np.gradient(x_s, t)
        dy = np.gradient(y_s, t)
        d2x = np.gradient(dx, t)
        d2y = np.gradient(dy, t)
        
        v_sq = dx**2 + dy**2
        speed_denom = np.maximum(v_sq, 0.25)**1.5
        curv = np.abs(dx * d2y - dy * d2x) / speed_denom
        ac = v_sq * curv
        
        # Trim trajectory boundaries to eliminate endpoint gradient artifacts
        if len(ac) > 2 * edge_trim:
            ac_valid = ac[edge_trim : -edge_trim]
            curv_valid = curv[edge_trim : -edge_trim]
            s_valid = s[edge_trim : -edge_trim]
        else:
            ac_valid = ac
            curv_valid = curv
            s_valid = s
            
        bend_mask = curv_valid > np.quantile(curv_valid, 0.75)
        sustained_bend = np.mean(ac_valid[bend_mask]) if np.any(bend_mask) else np.nan
        
        records.append({
            "event_id": eid,
            "nfl_id": g["nfl_id"].iloc[0],
            "max_ac": np.max(ac), # raw max without trim (original code)
            "max_ac_trimmed": np.max(ac_valid),
            "p95_ac": np.quantile(ac_valid, 0.95),
            "p90_ac": np.quantile(ac_valid, 0.90),
            "mean_ac": np.mean(ac_valid),
            "sustained_bend": sustained_bend,
            "peak_curv": np.max(curv_valid)
        })
    return pd.DataFrame(records)

df_w9 = extract_features_with_window(9)
df_w11 = extract_features_with_window(11) # current code
df_w13 = extract_features_with_window(13)
df_w15 = extract_features_with_window(15)

print("\n--- SENSITIVITY TO SMOOTHING WINDOW (on attempt-level max_ac) ---")
m9_11 = df_w9.merge(df_w11, on="event_id", suffixes=("_w9", "_w11"))
m11_13 = df_w11.merge(df_w13, on="event_id", suffixes=("_w11", "_w13"))
m11_15 = df_w11.merge(df_w15, on="event_id", suffixes=("_w11", "_w15"))

print(f"Correlation max_ac between window=9 and window=11:  r = {np.corrcoef(m9_11['max_ac_w9'], m9_11['max_ac_w11'])[0,1]:.4f}")
print(f"Correlation max_ac between window=11 and window=13: r = {np.corrcoef(m11_13['max_ac_w11'], m11_13['max_ac_w13'])[0,1]:.4f}")
print(f"Correlation max_ac between window=11 and window=15: r = {np.corrcoef(m11_15['max_ac_w11'], m11_15['max_ac_w15'])[0,1]:.4f}")

print("\n--- IMPACT OF ENDPOINT TRIMMING (5 frames at boundary) ---")
print(f"Correlation max_ac raw vs max_ac trimmed (win=11): r = {np.corrcoef(df_w11['max_ac'], df_w11['max_ac_trimmed'])[0,1]:.4f}")
diff = df_w11["max_ac"] - df_w11["max_ac_trimmed"]
print(f"Mean difference (raw - trimmed): {diff.mean():.4f}, Max difference: {diff.max():.4f}")
print(f"Attempts where endpoint had the maximum value: {(diff > 0.01).sum()} / {len(df_w11)}")

print("\n--- REPEATABILITY ACROSS REPEATED ATTEMPTS (N=10 players with 2 attempts) ---")
mult_players = df_w11.groupby("nfl_id").filter(lambda x: len(x) == 2)
p1 = mult_players.groupby("nfl_id").first()
p2 = mult_players.groupby("nfl_id").last()

for feat in ["max_ac", "max_ac_trimmed", "p90_ac", "mean_ac", "sustained_bend"]:
    r = np.corrcoef(p1[feat], p2[feat])[0, 1]
    print(f"  Test-retest correlation for {feat:15s}: r = {r:.3f}")
