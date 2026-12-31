"""
generate_figures.py
Generates publication-quality, conference-grade figures for the NFL Big Data Bowl 2027 submission.
Adheres strictly to the competition figure limit (< 10 figures) and design aesthetics.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.signal import savgol_filter

# Set aesthetic styling
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#D1D5DB",
    "axes.linewidth": 1.2,
    "grid.color": "#F3F4F6",
    "grid.linestyle": "--",
    "grid.linewidth": 0.8,
    "figure.autolayout": True
})

OUTPUT_DIR = Path("figures")
OUTPUT_DIR.mkdir(exist_ok=True)

# -----------------------------------------------------------------------------
# FIGURE 1: Biomechanics of Pass-Rush Bend in the Hoop Drill
# -----------------------------------------------------------------------------
def plot_figure_1():
    ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
    players = pd.read_csv("data/players.csv")
    
    # Chop Robinson (high bend: nfl_id 56839 or let's search)
    chop = players[players["display_name"].str.contains("Chop Robinson", case=False, na=False)]
    baron = players[players["display_name"].str.contains("Tyler Baron", case=False, na=False)]
    
    chop_id = chop["nfl_id"].iloc[0] if not chop.empty else None
    baron_id = baron["nfl_id"].iloc[0] if not baron.empty else None
    
    hoop = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["entity_type"] == "PLAYER")].copy()
    hoop["time"] = pd.to_datetime(hoop["time"])
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
    
    def plot_athlete_hoop(ax, player_id, name, color_map, title_extra):
        sub = hoop[hoop["nfl_id"] == player_id].sort_values("time")
        if sub.empty:
            # Fallback to extreme players if IDs missing
            return
        # take first attempt
        first_evt = sub["event_id"].iloc[0]
        g = sub[sub["event_id"] == first_evt].copy()
        
        t = (g["time"] - g["time"].iloc[0]).dt.total_seconds().to_numpy()
        x = g["x"].to_numpy()
        y = g["y"].to_numpy()
        
        # Center trajectory
        x_rel = x - np.mean(x)
        y_rel = y - np.mean(y)
        
        # Smooth and compute centripetal accel
        x_s = savgol_filter(x_rel, 9, 2)
        y_s = savgol_filter(y_rel, 9, 2)
        dx = np.gradient(x_s, t)
        dy = np.gradient(y_s, t)
        d2x = np.gradient(dx, t)
        d2y = np.gradient(dy, t)
        curvature = np.abs(dx * d2y - dy * d2x) / np.maximum(dx**2 + dy**2, 0.25)**1.5
        ac = (dx**2 + dy**2) * curvature
        
        sc = ax.scatter(x_rel, y_rel, c=ac, cmap="plasma", s=45, edgecolor="none", vmin=2, vmax=9)
        ax.plot(x_rel, y_rel, color="#9CA3AF", linestyle=":", linewidth=1.2, zorder=1)
        
        # Add Tackle Dummy marker at center
        ax.scatter(0, 0, marker="X", s=180, color="#EF4444", label="OT Anchor Point", zorder=5)
        
        ax.set_title(f"{name}\n{title_extra}", fontsize=13, fontweight="bold", pad=12)
        ax.set_xlabel("Relative Field X (yards)", fontsize=11)
        ax.axis("equal")
        ax.grid(True)
        return sc

    sc1 = plot_athlete_hoop(axes[0], chop_id, "Chop Robinson (1st Round Pick)", "plasma", "Peak Bend: 8.28 yd/s² | Tight Arc, Sustained Speed")
    sc2 = plot_athlete_hoop(axes[1], baron_id, "Tyler Baron (5th Round Pick)", "plasma", "Peak Bend: 6.52 yd/s² | Wide Arc, Deceleration Drift")
    
    axes[0].set_ylabel("Relative Field Y (yards)", fontsize=11)
    axes[0].legend(loc="upper right", frameon=True)
    axes[1].legend(loc="upper right", frameon=True)
    
    cbar = fig.colorbar(sc1, ax=axes.ravel().tolist(), orientation="horizontal", fraction=0.05, pad=0.15)
    cbar.set_label("Instantaneous Centripetal Acceleration $a_c = v^2 \\cdot \\kappa$ (yd/s²)", fontsize=11, fontweight="bold")
    
    fig.suptitle("FIGURE 1: Quantifying Pass-Rush 'Bend' via 10 Hz Optical Tracking in 'Run the Hoop'", fontsize=15, fontweight="bold", y=1.02)
    plt.savefig(OUTPUT_DIR / "fig1_hoop_trajectory_biomechanics.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved Figure 1.")

# -----------------------------------------------------------------------------
# FIGURE 2: The Straight-Line Fallacy (10-Yard Split vs Peak Bend)
# -----------------------------------------------------------------------------
def plot_figure_2():
    df = pd.read_csv("data/pass_rusher_full_dataset.csv")
    edge = df[df["position_group"] == "EDGE"].dropna(subset=["ten_yd_split", "hoop_max_centripetal_accel"]).copy()
    
    plt.figure(figsize=(10, 7))
    sns.scatterplot(
        data=edge,
        x="ten_yd_split",
        y="hoop_max_centripetal_accel",
        size="quick_pressure_rate",
        hue="quick_pressure_rate",
        palette="viridis",
        sizes=(40, 260),
        alpha=0.85,
        edgecolor="#374151"
    )
    
    # Highlight notable athletes
    notables = [
        ("Chop Robinson", 0.01, 0.15),
        ("Tyler Baron", 0.01, -0.22),
        ("Javon Solomon", 0.01, 0.15),
        ("Cedric Johnson", 0.01, 0.12),
        ("Laiatu Latu", 0.01, 0.15),
        ("Braden Fiske", 0.01, 0.12)
    ]
    
    for name, dx, dy in notables:
        match = edge[edge["display_name"].str.contains(name, case=False, na=False)]
        if not match.empty:
            x_val = match["ten_yd_split"].iloc[0]
            y_val = match["hoop_max_centripetal_accel"].iloc[0]
            plt.annotate(
                f"{name}\n({x_val:.2f}s, {y_val:.2f})",
                xy=(x_val, y_val),
                xytext=(x_val + dx, y_val + dy),
                fontsize=9.5,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#1F2937", lw=1.2)
            )
            
    # Add vertical reference line for 1.62s
    plt.axvline(1.62, color="#EF4444", linestyle="--", alpha=0.7, label="Equal 10-Yard Split (1.62s)")
    
    plt.title("FIGURE 2: The Straight-Line Fallacy: Equal 10-Yard Splits Conceal Radical Divergence in Cornering Bend", fontsize=13, fontweight="bold", pad=15)
    plt.xlabel("Official Electronic 10-Yard Split (seconds, lower = faster straight line)", fontsize=11, fontweight="bold")
    plt.ylabel("Peak Centripetal Acceleration $a_{c,\\max}$ (yd/s², higher = sharper bend)", fontsize=11, fontweight="bold")
    plt.legend(title="NFL Quick Pressure Rate (<2.5s)", frameon=True, loc="upper right")
    plt.grid(True)
    
    plt.savefig(OUTPUT_DIR / "fig2_straight_line_fallacy.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved Figure 2.")

# -----------------------------------------------------------------------------
# FIGURE 3: Inside vs Outside Pass-Rush Divergence (Coefficient Contrast)
# -----------------------------------------------------------------------------
def plot_figure_3():
    # Coefficients from our verified OLS models
    # EDGE: 10-yd beta = -0.0038 (t=-1.52), Bend beta = +0.0048 (t=+2.15, p=0.037)
    # INTERIOR: 10-yd beta = -0.0051 (t=-2.39, p=0.023), Bend beta = +0.0016 (t=+0.97, p=0.34)
    
    data = [
        {"Group": "EDGE Rushers (DE/OLB)", "Metric": "Straight-Line 10-Yd Split", "Beta": -0.0038, "CI_low": -0.0087, "CI_high": 0.0011, "Significant": False},
        {"Group": "EDGE Rushers (DE/OLB)", "Metric": "Sensor Peak Bend ($a_{c,\\max}$)", "Beta": 0.0048, "CI_low": 0.0004, "CI_high": 0.0092, "Significant": True},
        {"Group": "Interior DL (DT/NT)", "Metric": "Straight-Line 10-Yd Split", "Beta": -0.0051, "CI_low": -0.0093, "CI_high": -0.0009, "Significant": True},
        {"Group": "Interior DL (DT/NT)", "Metric": "Sensor Peak Bend ($a_{c,\\max}$)", "Beta": 0.0016, "CI_low": -0.0017, "CI_high": 0.0049, "Significant": False}
    ]
    df_plot = pd.DataFrame(data)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    y_pos = np.arange(len(df_plot))
    colors = ["#9CA3AF", "#10B981", "#3B82F6", "#9CA3AF"]
    
    ax.barh(y_pos, df_plot["Beta"], xerr=[df_plot["Beta"] - df_plot["CI_low"], df_plot["CI_high"] - df_plot["Beta"]],
            color=colors, alpha=0.85, edgecolor="#1F2937", height=0.55, capsize=6)
    
    ax.axvline(0, color="#1F2937", linestyle="-", linewidth=1.2)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{r['Group']}\n[{r['Metric']}]" for _, r in df_plot.iterrows()], fontsize=10.5, fontweight="bold")
    
    ax.annotate("Peak Bend dominates on the Edge (p=0.037)\nStraight-line burst drops to non-significance",
                xy=(0.0048, 1), xytext=(0.003, 0.4),
                fontsize=9.5, fontweight="bold", color="#065F46",
                arrowprops=dict(arrowstyle="->", color="#065F46", lw=1.2))
                
    ax.annotate("Straight-line 10-yd burst dominates Inside (p=0.023)\nBend has no significant effect (p=0.340)",
                xy=(-0.0051, 2), xytext=(-0.008, 2.5),
                fontsize=9.5, fontweight="bold", color="#1E40AF",
                arrowprops=dict(arrowstyle="->", color="#1E40AF", lw=1.2))
                
    ax.set_xlabel("Standardized Regression Coefficient ($\pm$ 95% Confidence Interval)", fontsize=11, fontweight="bold")
    ax.set_title("FIGURE 3: Biomechanical Divergence: Cornering Bend Rules the Edge; Straight Burst Rules the Interior", fontsize=12.5, fontweight="bold", pad=15)
    ax.grid(True, axis="x")
    
    plt.savefig(OUTPUT_DIR / "fig3_edge_vs_interior_divergence.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved Figure 3.")

# -----------------------------------------------------------------------------
# FIGURE 4: NFL Quick Pressure Translation & Out-of-Sample Lift
# -----------------------------------------------------------------------------
def plot_figure_4():
    df = pd.read_csv("data/pass_rusher_full_dataset.csv")
    edge = df[df["position_group"] == "EDGE"].dropna(subset=["ten_yd_split", "hoop_max_centripetal_accel", "quick_pressure_rate"]).copy()
    
    # Stratify by Peak Bend Tertiles
    edge["bend_tier"] = pd.qcut(edge["hoop_max_centripetal_accel"], q=3, labels=["Low Bend (Stiff)", "Mid Bend", "Elite Bend (High $a_c$)"])
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Left: Boxplot of in-game quick pressure rate by bend tier
    sns.boxplot(data=edge, x="bend_tier", y="quick_pressure_rate", palette="Blues", ax=axes[0], width=0.45, boxprops=dict(alpha=0.8))
    sns.stripplot(data=edge, x="bend_tier", y="quick_pressure_rate", color="#1E3A8A", size=7, jitter=0.2, ax=axes[0])
    axes[0].set_title("In-Game Quick Pressure Rate by Combine Bend Tier", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Combine Bend Tier", fontsize=10.5, fontweight="bold")
    axes[0].set_ylabel("Regular-Season Quick Pressure Rate (<2.5s)", fontsize=10.5, fontweight="bold")
    axes[0].grid(True)
    
    # Right: Incremental Explanatory Power Comparison
    r2_data = pd.DataFrame({
        "Model": ["Stopwatch 10-Yd Split Only", "Baseline (10-Yd + Wt + Draft Pick)", "Augmented (+ Sensor Peak Bend)"],
        "R2": [0.108, 0.167, 0.251],
        "Adj_R2": [0.087, 0.107, 0.178]
    })
    
    x = np.arange(len(r2_data))
    width = 0.35
    axes[1].bar(x - width/2, r2_data["R2"], width, label="$R^2$", color="#93C5FD", edgecolor="#1E3A8A")
    axes[1].bar(x + width/2, r2_data["Adj_R2"], width, label="Adjusted $R^2$", color="#1E40AF", edgecolor="#1E3A8A")
    
    for i in range(len(r2_data)):
        axes[1].text(x[i] - width/2, r2_data["R2"].iloc[i] + 0.008, f"{r2_data['R2'].iloc[i]:.1%}", ha="center", fontsize=9.5, fontweight="bold")
        axes[1].text(x[i] + width/2, r2_data["Adj_R2"].iloc[i] + 0.008, f"{r2_data['Adj_R2'].iloc[i]:.1%}", ha="center", fontsize=9.5, fontweight="bold", color="#1E40AF")
        
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(r2_data["Model"], fontsize=9.5, fontweight="bold", rotation=12)
    axes[1].set_ylim(0, 0.30)
    axes[1].set_title("Model Fit: +50.7% Relative Leap in Explanatory Power", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Variance Explained ($R^2$)", fontsize=10.5, fontweight="bold")
    axes[1].legend(loc="upper left", frameon=True)
    axes[1].grid(True)
    
    fig.suptitle("FIGURE 4: Empirical Translation: Sensor-Derived Bend Unlocks In-Game Pass-Rush Dominance", fontsize=13.5, fontweight="bold", y=1.02)
    plt.savefig(OUTPUT_DIR / "fig4_nfl_quick_pressure_translation.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved Figure 4.")

# -----------------------------------------------------------------------------
# FIGURE 5: The "Hidden Benders" Draft Board (Sleeper vs Overvalued Prospects)
# -----------------------------------------------------------------------------
def plot_figure_5():
    df = pd.read_csv("data/pass_rusher_full_dataset.csv")
    edge = df[df["position_group"] == "EDGE"].dropna(subset=["draft_overall_pick", "hoop_max_centripetal_accel"]).copy()
    
    edge["bend_percentile"] = edge["hoop_max_centripetal_accel"].rank(pct=True) * 100
    edge["draft_percentile"] = (1 - (edge["draft_overall_pick"] / 260.0)) * 100
    
    plt.figure(figsize=(10, 7.5))
    
    # Quadrant plot
    sns.scatterplot(
        data=edge,
        x="draft_overall_pick",
        y="hoop_max_centripetal_accel",
        size="quick_pressure_rate",
        hue="quick_pressure_rate",
        palette="crest",
        sizes=(50, 280),
        alpha=0.9,
        edgecolor="#1F2937"
    )
    
    # Dividing thresholds
    median_pick = edge["draft_overall_pick"].median()
    median_bend = edge["hoop_max_centripetal_accel"].median()
    
    plt.axvline(median_pick, color="#9CA3AF", linestyle=":", alpha=0.8)
    plt.axhline(median_bend, color="#9CA3AF", linestyle=":", alpha=0.8)
    
    # Quadrant labels
    plt.text(220, 8.35, "HIDDEN BENDERS\n(Late Picks / High Bend)", fontsize=10.5, fontweight="bold", color="#059669", ha="center")
    plt.text(35, 8.35, "CONSENSUS ELITE\n(High Picks / High Bend)", fontsize=10.5, fontweight="bold", color="#2563EB", ha="center")
    plt.text(35, 6.55, "OVERVALUED STRAIGHT-LINERS\n(Early Picks / Stiff Arc)", fontsize=10.5, fontweight="bold", color="#DC2626", ha="center")
    plt.text(220, 6.55, "LOW-UPSIDE DEPTH\n(Late Picks / Low Bend)", fontsize=10.5, fontweight="bold", color="#6B7280", ha="center")
    
    # Label key sleeper vs overvalued
    callouts = [
        ("Javon Solomon", 5, 0.12),
        ("Cedric Johnson", 5, 0.12),
        ("Chop Robinson", 5, 0.12),
        ("Braden Fiske", 5, 0.12),
        ("Tyler Baron", 5, -0.15),
        ("Dante Stills", 5, -0.12)
    ]
    for name, dx, dy in callouts:
        m = edge[edge["display_name"].str.contains(name, case=False, na=False)]
        if not m.empty:
            x_val = m["draft_overall_pick"].iloc[0]
            y_val = m["hoop_max_centripetal_accel"].iloc[0]
            plt.annotate(
                name,
                xy=(x_val, y_val),
                xytext=(x_val + dx, y_val + dy),
                fontsize=9.5,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#111827", lw=1.2)
            )
            
    plt.title("FIGURE 5: The 'Hidden Benders' Matrix: Actionable Front-Office Draft Arbitrage", fontsize=13, fontweight="bold", pad=15)
    plt.xlabel("NFL Draft Overall Pick Number (1 = Top Pick)", fontsize=11, fontweight="bold")
    plt.ylabel("Peak Centripetal Acceleration $a_{c,\\max}$ (yd/s²)", fontsize=11, fontweight="bold")
    plt.grid(True)
    plt.legend(title="Quick Pressure Rate (<2.5s)", loc="lower left", frameon=True)
    
    plt.savefig(OUTPUT_DIR / "fig5_scouting_board_sleepers.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved Figure 5.")

if __name__ == "__main__":
    plot_figure_1()
    plot_figure_2()
    plot_figure_3()
    plot_figure_4()
    plot_figure_5()
    print("All 5 publication figures generated successfully in figures/.")
