with open('writeup/submission_writeup.md', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's check current word count
words = text.split()
print("Starting word count:", len(words))

# Concise edits that preserve exact facts, metrics, and tables
replacements = [
    (
        "NFL front offices evaluating edge rushers have historically anchored physical testing to linear stopwatches—primarily the 40-yard dash and 10-yard split.",
        "Front offices evaluating edge rushers historically anchor physical testing to linear stopwatches (40-yard dash, 10-yard split)."
    ),
    (
        "Traditional agility testing (the 3-cone drill) evaluates stop-and-start directional reversals rather than continuous curvilinear cornering.",
        "Traditional 3-cone drills evaluate stop-and-start reversals rather than continuous curvilinear cornering."
    ),
    (
        "Modeling center-of-mass trajectories via differential geometry, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic proxy for cornering ability under speed.",
        "Modeling center-of-mass trajectories via differential geometry, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic proxy for high-speed cornering ability."
    ),
    (
        "When an edge defender rushes around the pocket perimeter, motion follows a curvilinear trajectory. Following Savitzky-Golay smoothing ($w=7, p=2$), 10 Hz position vectors $\\mathbf{r}(t) = [x(t), y(t)]^T$ yield velocity $\\mathbf{v}(t)$ and acceleration $\\mathbf{a}(t)$ via numerical differentiation.",
        "Around the pocket perimeter, edge rushers follow curvilinear paths. Following Savitzky-Golay smoothing ($w=7, p=2$), 10 Hz position vectors $\\mathbf{r}(t)$ yield velocity $\\mathbf{v}(t)$ and acceleration $\\mathbf{a}(t)$ via numerical differentiation."
    ),
    (
        "Conventional draft evaluation assumes an edge prospect with a fast 10-yard split possesses cornering agility. Empirical data shows this assumption is incomplete.",
        "Draft evaluation often presumes fast 10-yard splits guarantee cornering agility; empirical tracking reveals this assumption is incomplete."
    ),
    (
        "Recent work by Bansal (2024) formulated lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). In-game rush paths are confounded by blocker engagement; testing whether drill bend predicts game trajectory curvature evaluates an intermediate proxy rather than pass-rush success. Evaluated against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$).",
        "Bansal (2024) examined lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). However, in-game paths are heavily confounded by blocker engagement, evaluating an intermediate path proxy rather than pass-rush success. Evaluated directly against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$)."
    ),
    (
        "Because 63.6% of edge rushers skip the 3-cone drill, Peak Bend provides an automated screening filter:",
        "Because 63.6% of edge prospects skip the 3-cone drill, Peak Bend provides an automated supplementary screening metric:"
    ),
    (
        "Evaluating Peak Centripetal Acceleration ($a_{c,\\max} = v^2 \\kappa$) from 10 Hz optical tracking in the Combine's \"Run the Hoop\" drill provides an objective measure of pass-rush cornering bend. Controlling for linear stopwatches, body mass, and draft pick, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rate ($p = 0.0153$), helping bridge the 3-cone opt-out gap while remaining bounded by sample size and out-of-sample uncertainty.",
        "Peak Centripetal Acceleration ($a_{c,\\max} = v^2 \\kappa$) from 10 Hz Combine tracking offers an objective metric for pass-rush cornering bend. Controlling for linear splits, body mass, and draft capital, Peak Bend exhibits an exploratory positive association with rookie quick-pressure rates ($p = 0.0153$), helping bridge the 3-cone opt-out gap while remaining bounded by sample size and out-of-sample uncertainty."
    ),
    (
        "All data processing, kinematic extraction, econometric models, and figures execute in under 6 seconds from raw inputs via the attached notebook:  \n[final_submission_ready.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/final_submission_ready.ipynb).",
        "All processing, models, and figures execute in ~5 seconds from raw inputs via the attached notebook:  \n[final_submission_ready.ipynb](file:///c:/Users/Sundareswaran/NFL_Bowl/notebooks/final_submission_ready.ipynb)."
    )
]

for old, new in replacements:
    if old in text:
        text = text.replace(old, new)
    else:
        print(f"Warning: pattern not found: {old[:40]}")

words = text.split()
print("New word count:", len(words))

with open('writeup/submission_writeup.md', 'w', encoding='utf-8') as f:
    f.write(text)
