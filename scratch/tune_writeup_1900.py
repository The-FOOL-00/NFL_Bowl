import re

content = open("writeup/submission_writeup.md", encoding="utf-8").read()

# Let's inspect where words can be tightened:
# 1. Section 6:
old_s6 = """## 6. Resolving Prior Literature: Apex Cornering vs. Curve Banking

Bansal (2024) examined lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). However, in-game paths are heavily confounded by blocker engagement, evaluating an intermediate path proxy rather than pass-rush success. Evaluated directly against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$).

Our kinematic analysis reconciles drill mechanics:
- **P90 Centripetal Acceleration ($a_{c,90}$)** captures sustained approach banking; while moderately reliable ($r \\approx 0.50$), it **fails to predict quick pressures ($F = 0.08, p = 0.786$)**.
- **Instantaneous Peak Bend ($a_{c,\\max}$)** captures the **apex cornering transition** at the top of the hoop where rushers flatten toward the passer, where quick pressures are decided."""

new_s6 = """## 6. Resolving Prior Literature: Apex Cornering vs. Curve Banking

Bansal (2024) analyzed lateral acceleration ($v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). However, in-game paths are heavily confounded by blocker engagement. Evaluated directly against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$).

Our kinematic analysis reconciles drill mechanics: sustained banking (**$a_{c,90}$**) fails to predict quick pressures ($F = 0.08, p = 0.786$), whereas **Instantaneous Peak Bend ($a_{c,\\max}$)** captures the **apex cornering transition** where rushers flatten toward the passer and quick pressures are decided."""

# 2. Section 7:
old_s7 = """### Application 1: Pre-Draft Trait Screening
Because 63.6% of edge prospects have no recorded 3-cone result, Peak Bend provides an automated supplementary screening metric:
- **High-Bend Targets**: **Cedric Johnson** (Pick 214, Round 6) achieved $8.08\\text{ yd/s}^2$ Peak Bend (92nd percentile) and produced a $5.8\\%$ rookie quick-pressure rate. **Javon Solomon** (Pick 168, Round 5) posted $8.51\\text{ yd/s}^2$ (#1 overall, $8.5\\%$ quick-pressure rate).
- **Linear-Only Prospects**: **Tyler Baron** was drafted at Pick 176 following a 1.61s split, but his Peak Bend ranked in the bottom 5th percentile ($6.52\\text{ yd/s}^2$), yielding zero quick pressures across rookie regular-season pass snaps.

### Application 2: Scheme & Alignment Profiling
- **Wide-9 Alignments**: Outer-track speed rushers require high centripetal acceleration ($a_{c,\\max} \\ge 8.0\\text{ yd/s}^2$) to turn the corner without drifting past the pocket.
- **Tight-Front Roles**: Rushers with below-average bend ($a_{c,\\max} < 7.0\\text{ yd/s}^2$) are better deployed in condensed alignments (4i/5-technique) where linear anchor matters more than perimeter turning radius."""

new_s7 = """### Application 1: Pre-Draft Trait Screening
With 63.6% of edge prospects lacking recorded 3-cone times, Peak Bend provides automated trait screening:
- **High-Bend Targets**: **Cedric Johnson** (Pick 214, Rd 6) posted $8.08\\text{ yd/s}^2$ Peak Bend (92nd percentile; 5.8% quick-pressure rate). **Javon Solomon** (Pick 168, Rd 5) reached $8.51\\text{ yd/s}^2$ (#1 overall; 8.5% quick-pressure rate).
- **Linear-Only Prospects**: **Tyler Baron** (Pick 176, 1.61s split) ranked in the bottom 5th percentile ($6.52\\text{ yd/s}^2$), producing zero rookie regular-season quick pressures.

### Application 2: Scheme & Alignment Profiling
- **Wide-9 Alignments**: Outer-track rushers require high centripetal acceleration ($a_{c,\\max} \\ge 8.0\\text{ yd/s}^2$) to flatten without drifting past the quarterback.
- **Tight-Front Roles**: Rushers with lower bend ($a_{c,\\max} < 7.0\\text{ yd/s}^2$) suit interior alignments (4i/5-tech) where linear anchor outweighs cornering radius."""

# 3. Section 5 Robustness text:
old_s5 = """### Robustness & Sensitivity Suite
1. **HC3 Robust Inference**: HC3 standard errors yield **$p = \\mathbf{0.0464}$** (SE = 0.0054, $t = 2.100$, 95% CI: $[0.0002, 0.0226]$).
2. **Binomial GLM & Overdispersion**: Grouped-binomial GLM yields **OR = 1.268 ($p = \\mathbf{0.0106}$)**. Adjusting for overdispersion ($\\hat{\\phi} = 1.592$) yields $t(24) = 2.026, p = \\mathbf{0.0540}$ (95% CI: $[0.996, 1.615]$), resting on the nominal alpha boundary.
3. **Athlete Bootstrap**: Across 2,000 player bootstrap resamples, the 95% percentile CI for $\\beta$ is positive: **$[+0.0006, +0.0207]$ ($p = \\mathbf{0.0400}$)**.
4. **Outlier Sensitivity (Javon Solomon Check)**: Dropping 5th-round standout Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ (SE = 0.0041, $t = 1.688, p = \\mathbf{0.1048}$), demonstrating small-sample outlier sensitivity.
5. **Out-of-Sample Validation (LODYO)**: Cross-validation yields an aggregate RMSE improvement of **+9.8%** ($0.0273 \\to 0.0247$). However, out-of-sample evidence is mixed across cohorts: test RMSE improves by **+14.4% in 2024** and **+26.7% in 2025**, but degrades by **-9.7% in 2023** (RMSE $0.02286 \\to 0.02508$).
6. **Opportunity Threshold Sensitivity**: Predeclared tests from $M_i \\ge 10$ to $50$ yield stable slopes ($\\beta \\in [+0.0101, +0.0136]$). At $M_i \\ge 30$ ($N=27$), fit strengthens to $\\Delta R^2 = +0.254, p = 0.0047$ (HC3 $p = 0.0145$); at $M_i \\ge 10$ ($N=33$), $\\Delta R^2 = +0.142$ (HC3 $p = 0.0540$).
7. **Positional Contrast**: In an identical Interior Linemen model ($N=26$), Peak Bend is non-significant ($p = 0.371$). A pooled interaction model yields $\\beta = +0.0098$ ($p = 0.0697$), supporting directional divergence between edge and interior mechanics."""

new_s5 = """### Robustness & Sensitivity Suite
1. **HC3 Robust Inference**: HC3 standard errors yield **$p = \\mathbf{0.0464}$** (SE = 0.0054, $t = 2.100$, 95% CI: $[0.0002, 0.0226]$).
2. **Binomial GLM & Overdispersion**: Grouped-binomial GLM yields **OR = 1.268 ($p = \\mathbf{0.0106}$)**. Overdispersion adjustment ($\\hat{\\phi} = 1.592$) yields $t(24) = 2.026, p = \\mathbf{0.0540}$ (95% CI: $[0.996, 1.615]$), sitting on the nominal alpha boundary.
3. **Athlete Bootstrap**: Across 2,000 player bootstrap resamples, the 95% percentile CI for $\\beta$ is positive: **$[+0.0006, +0.0207]$ ($p = \\mathbf{0.0400}$)**.
4. **Outlier Sensitivity (Javon Solomon Check)**: Dropping Day 3 standout Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ (SE = 0.0041, $t = 1.688, p = \\mathbf{0.1048}$), demonstrating small-sample outlier sensitivity.
5. **Out-of-Sample Validation (LODYO)**: Cross-validation yields an aggregate RMSE reduction of **+9.8%** ($0.0273 \\to 0.0247$). Out-of-sample evidence is mixed across cohorts: test RMSE improves by **+14.4% in 2024** and **+26.7% in 2025**, but degrades by **-9.7% in 2023** (RMSE $0.02286 \\to 0.02508$).
6. **Opportunity Threshold Sensitivity**: Predeclared tests from $M_i \\ge 10$ to $50$ yield stable slopes ($\\beta \\in [+0.0101, +0.0136]$). At $M_i \\ge 30$ ($N=27$), fit strengthens to $\\Delta R^2 = +0.254, p = 0.0047$ (HC3 $p = 0.0145$); at $M_i \\ge 10$ ($N=33$), $\\Delta R^2 = +0.142$ (HC3 $p = 0.0540$).
7. **Positional Contrast**: In an identical Interior Linemen model ($N=26$), Peak Bend is non-significant ($p = 0.371$). A pooled interaction model yields $\\beta = +0.0098$ ($p = 0.0697$), supporting edge vs. interior mechanical divergence."""

# 4. Section 4:
old_s4 = """Across qualified rookie edge rushers:
- 10-yard split correlates weakly with quick-pressure rates ($r = -0.32$).
- Peak Bend correlates positively with quick-pressure rates ($r = +0.44$).
- 10-yard split correlates with Peak Bend at $r = -0.48$, leaving over 75% of cornering variance uncaptured.
- Prospects like **Javon Solomon** (1.66s split, Rd 5, #1 Peak Bend at $8.51\\text{ yd/s}^2$) and **Cedric Johnson** (1.61s split, Rd 6, $8.08\\text{ yd/s}^2$) demonstrate cornering traits uncaptured by stopwatches."""

new_s4 = """Across qualified rookie edge rushers:
- 10-yard split correlates weakly with quick-pressure rates ($r = -0.32$).
- Peak Bend correlates positively with quick-pressure rates ($r = +0.44$).
- 10-yard split correlates with Peak Bend at $r = -0.48$, leaving over 75% of cornering variance uncaptured.
- Standouts like **Javon Solomon** (1.66s split, Rd 5, #1 Peak Bend at $8.51\\text{ yd/s}^2$) and **Cedric Johnson** (1.61s split, Rd 6, $8.08\\text{ yd/s}^2$) demonstrate cornering ability unmeasured by stopwatches."""

# 5. Section 1 Executive Summary:
old_s1 = """Linking Combine kinematics to rookie regular-season NFL performance ($N=29$ complete cases; 4,723 opportunities, 158 quick pressures), we report three findings:
1. **The Straight-Line Decoupling**: Identical 10-yard splits conceal substantial variation in cornering bend ($r = -0.48$), leaving over 75% of cornering variance uncaptured by linear stopwatches ($1 - r^2 = 0.77$).
2. **Exploratory Association**: Controlling for 10-yard split, body weight, and draft pick, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rate (<2.5s) ($\\beta_z = +0.0114, p = \\mathbf{0.0153}$), increasing explained variance from **$R^2 = 0.1498$ to $0.3380$ ($\mathbf{\\Delta R^2 = +18.82\\%, F = 6.82}$)**—a **126% relative gain**.
3. **Inferential Boundaries & Robustness**: Heteroskedasticity-consistent HC3 inference yields **$p = \\mathbf{0.0464}$**. In a grouped-binomial GLM, each 1-SD increase in Peak Bend increases quick-pressure odds by **+26.8% (OR = 1.268, $p = \\mathbf{0.0106}$)**; adjusting for overdispersion ($\\hat{\\phi} = 1.592$) yields $t_{24} = 2.026, p = \\mathbf{0.0540}$, crossing the nominal alpha boundary. Dropping Day 3 outlier Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ ($p = \\mathbf{0.1048}$). Leave-one-draft-year-out cross-validation yields a +9.8% aggregate RMSE reduction, though performance is mixed across cohorts (2024: +14.4%, 2025: +26.7%, 2023: -9.7%)."""

new_s1 = """Linking Combine kinematics to rookie regular-season NFL performance ($N=29$ complete cases; 4,723 opportunities, 158 quick pressures), we report three findings:
1. **Straight-Line Decoupling**: Equal 10-yard splits conceal substantial variation in cornering bend ($r = -0.48$). Stopwatches leave over 75% of cornering variance uncaptured ($1 - r^2 = 0.77$).
2. **Exploratory Association**: Controlling for 10-yard split, weight, and draft pick, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rate (<2.5s) ($\\beta_z = +0.0114, p = \\mathbf{0.0153}$), increasing explained variance from **$R^2 = 0.1498$ to $0.3380$ ($\mathbf{\\Delta R^2 = +18.82\\%, F = 6.82}$)**—a **126% relative gain**.
3. **Robustness & Boundaries**: HC3 robust inference yields **$p = \\mathbf{0.0464}$**. In a grouped-binomial GLM, each 1-SD increase in Peak Bend increases quick-pressure odds by **+26.8% (OR = 1.268, $p = \\mathbf{0.0106}$)**; overdispersion adjustment ($\\hat{\\phi} = 1.592$) yields $t_{24} = 2.026, p = \\mathbf{0.0540}$, crossing the nominal alpha boundary. Dropping Day 3 outlier Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ ($p = \\mathbf{0.1048}$). Leave-one-draft-year-out cross-validation yields a +9.8% aggregate RMSE reduction, though performance is mixed across cohorts (2024: +14.4%, 2025: +26.7%, 2023: -9.7%)."""

# Apply substitutions
t = content.replace(old_s6, new_s6).replace(old_s7, new_s7).replace(old_s5, new_s5).replace(old_s4, new_s4).replace(old_s1, new_s1)
print("Updated word count:", len(t.split()))
open("writeup/submission_writeup.md", "w", encoding="utf-8").write(t)
