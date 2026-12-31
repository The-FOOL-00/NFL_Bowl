import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
from pathlib import Path

# Load data
ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
gt_2024 = pd.read_csv("data/game_tracking_2024.csv", low_memory=False)
gt_2025 = pd.read_csv("data/game_tracking_2025.csv", low_memory=False)

chop_id = 57142
baron_id = 58381

# 1. Combine Hoop Trajectories
chop_hoop = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["nfl_id"] == chop_id) & (ct["entity_type"] == "PLAYER")].sort_values("time")
baron_hoop = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["nfl_id"] == baron_id) & (ct["entity_type"] == "PLAYER")].sort_values("time")

# 2. In-Game Rush Trajectories
# Chop sack on CJ Stroud: game 2024121502, play 2974
chop_game = gt_2024[(gt_2024["game_id"] == 2024121502) & (gt_2024["play_id"] == 2974) & (gt_2024["nfl_id"] == chop_id)].sort_values("time")

# Baron rush: game 2025092900, play 3796 (3rd & 10 passing down)
baron_game = gt_2025[(gt_2025["game_id"] == 2025092900) & (gt_2025["play_id"] == 3796) & (gt_2025["nfl_id"] == baron_id)].sort_values("time")

fig, axes = plt.subplots(2, 2, figsize=(14, 11))

def plot_comb(ax, df_sub, title, is_chop=True):
    evt = df_sub["event_id"].iloc[0]
    g = df_sub[df_sub["event_id"] == evt].copy()
    t = (pd.to_datetime(g["time"]) - pd.to_datetime(g["time"]).iloc[0]).dt.total_seconds().to_numpy()
    x = g["x"].to_numpy()
    y = g["y"].to_numpy()
    x_rel = x - np.mean(x)
    y_rel = y - np.mean(y)
    
    x_s = savgol_filter(x_rel, 9, 2)
    y_s = savgol_filter(y_rel, 9, 2)
    dx = np.gradient(x_s, t)
    dy = np.gradient(y_s, t)
    d2x = np.gradient(dx, t)
    d2y = np.gradient(dy, t)
    curv = np.abs(dx * d2y - dy * d2x) / np.maximum(dx**2 + dy**2, 0.25)**1.5
    ac = (dx**2 + dy**2) * curv
    
    sc = ax.scatter(x_rel, y_rel, c=ac, cmap="plasma", s=40, vmin=2, vmax=9, zorder=3)
    ax.plot(x_rel, y_rel, color="#9CA3AF", linestyle=":", lw=1.2)
    ax.scatter(0, 0, marker="X", s=180, color="#DC2626", label="OT Anchor Dummy", zorder=5)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("Relative X (yards)", fontsize=10)
    ax.set_ylabel("Relative Y (yards)", fontsize=10)
    ax.axis("equal")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", fontsize=9)
    return sc

def plot_in_game(ax, g, title, is_sack=True):
    g = g.copy().reset_index(drop=True)
    snap_idx = g.index[g["event"] == "ball_snap"].tolist()
    start_i = snap_idx[0] if snap_idx else 0
    
    term_events = ["qb_sack", "sack", "pass_forward", "first_contact", "tackle"]
    term_idx = g.index[(g.index > start_i) & (g["event"].isin(term_events))].tolist()
    end_i = term_idx[0] if term_idx else len(g) - 1
    
    rush = g.iloc[start_i : end_i + 1].copy()
    t = (pd.to_datetime(rush["time"]) - pd.to_datetime(rush["time"]).iloc[0]).dt.total_seconds().to_numpy()
    
    # Orient rush forward from (0,0)
    x = rush["x"].to_numpy()
    y = rush["y"].to_numpy()
    x_rel = -(x - x[0])  # heading toward pocket
    y_rel = y - y[0]
    
    x_s = savgol_filter(x_rel, 9, 2)
    y_s = savgol_filter(y_rel, 9, 2)
    dx = np.gradient(x_s, t)
    dy = np.gradient(y_s, t)
    d2x = np.gradient(dx, t)
    d2y = np.gradient(dy, t)
    curv = np.abs(dx * d2y - dy * d2x) / np.maximum(dx**2 + dy**2, 0.25)**1.5
    ac = (dx**2 + dy**2) * curv
    
    sc = ax.scatter(x_rel, y_rel, c=ac, cmap="plasma", s=40, vmin=1, vmax=6, zorder=3)
    ax.plot(x_rel, y_rel, color="#9CA3AF", linestyle="--", lw=1.2)
    
    # Mark snap and terminal event
    ax.scatter(0, 0, marker="o", s=100, color="#2563EB", label="Ball Snap", zorder=5)
    term_label = "QB Sack" if is_sack else "Pass Release / Washed Wide"
    term_color = "#10B981" if is_sack else "#EF4444"
    ax.scatter(x_rel[-1], y_rel[-1], marker="*", s=220, color=term_color, label=term_label, zorder=5)
    
    ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("Field Depth Toward Pocket (yards)", fontsize=10)
    ax.set_ylabel("Lateral Displacement (yards)", fontsize=10)
    ax.axis("equal")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper left" if is_sack else "lower left", fontsize=9)
    return sc

# Plot Row 1: Chop Robinson (Elite Bend)
sc1 = plot_comb(axes[0, 0], chop_hoop, "A1: Chop Robinson — Combine 'Run the Hoop'\nPeak Bend: 8.28 yd/s² (Tight Arc, High Centripetal Force)")
sc2 = plot_in_game(axes[0, 1], chop_game, "A2: Chop Robinson — Live NFL Game (Sack on C.J. Stroud)\nTight Bending Arc Around Tackle into QB Pocket", is_sack=True)

# Plot Row 2: Tyler Baron (Low Bend)
sc3 = plot_comb(axes[1, 0], baron_hoop, "B1: Tyler Baron — Combine 'Run the Hoop'\nPeak Bend: 6.52 yd/s² (Wide Radius, Deceleration Decay)")
sc4 = plot_in_game(axes[1, 1], baron_game, "B2: Tyler Baron — Live NFL Game (Washed Wide on 3rd & 10)\nUnable to Flatten Corner, Loop Bypasses Pocket", is_sack=False)

fig.suptitle("FIGURE 1: Direct Translation from Combine Sensor Tracking to NFL Game Tracking\nDecoupling Curvilinear 'Bend' from Straight-Line Speed", fontsize=14, fontweight="bold", y=0.99)
plt.tight_layout()
plt.savefig("figures/fig1_hoop_trajectory_biomechanics.png", dpi=300, bbox_inches="tight")
plt.close()
print("Successfully generated updated Figure 1 showing direct Drill-to-Game 10 Hz trajectory translation!")
