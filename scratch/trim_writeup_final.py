with open("writeup/submission_writeup.md", "r", encoding="utf-8") as f:
    text = f.read()

replacements = [
    (
        "Modeling 2D tracking trajectories through Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic proxy for cornering under speed.",
        "Using Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic cornering proxy."
    ),
    (
        "Linking Combine kinematics to rookie NFL outcomes ($N=29$ complete cases; 4,723 opportunities, 158 quick pressures from 7,381 EDGE pass plays), we report three findings:",
        "Linking Combine kinematics to rookie NFL outcomes ($N=29$ complete cases; 4,723 opportunities, 158 quick pressures), we report three findings:"
    ),
    (
        "Conventional draft evaluation assumes an edge prospect with a fast 10-yard split possesses cornering agility. Empirical data shows this assumption is incomplete.",
        "Evaluation often assumes fast 10-yard splits guarantee cornering agility; tracking shows this assumption is incomplete."
    ),
    (
        "Bansal (2024) formulated lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). However, in-game paths are confounded by blocker engagement, evaluating an intermediate path proxy rather than pass-rush success. Evaluated directly against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$).",
        "Bansal (2024) noted Combine bend did not correlate with in-game path curvature ($\\rho = -0.0015$). However, in-game paths are confounded by blocker engagement. Evaluated directly against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$)."
    ),
    (
        "Our kinematic analysis reconciles drill mechanics:\n- **P90 Centripetal Acceleration ($a_{c,90}$)** captures sustained curve banking around approach cones. While moderately reliable across trials ($r \\approx 0.50$), it **fails to predict quick pressures ($F = 0.08, p = 0.786$)**.\n- **Instantaneous Peak Bend ($a_{c,\\max}$)** captures the **apex cornering event** at the top of the hoop where an edge defender flattens their angle toward the passer. Quick pressures are won at the apex transition, not during sustained approach banking.",
        "Our kinematic analysis reconciles drill mechanics:\n- **P90 Centripetal Acceleration ($a_{c,90}$)** captures sustained approach banking; while moderately reliable ($r \\approx 0.50$), it **fails to predict quick pressures ($F = 0.08, p = 0.786$)**.\n- **Instantaneous Peak Bend ($a_{c,\\max}$)** captures the **apex cornering transition** at the top of the hoop where rushers flatten toward the passer, where quick pressures are decided."
    ),
    (
        "1. **HC3 Robust Inference**: MacKinnon-White HC3 errors yield **$p = \\mathbf{0.0464}$** (SE = 0.0054, $t = 2.100$, 95% CI: $[0.0002, 0.0226]$).",
        "1. **HC3 Robust Inference**: HC3 standard errors yield **$p = \\mathbf{0.0464}$** (SE = 0.0054, $t = 2.100$, 95% CI: $[0.0002, 0.0226]$)."
    ),
    (
        "2. **Binomial GLM & Overdispersion**: Grouped-binomial GLM yields **OR = 1.268 ($p = \\mathbf{0.0106}$)**. Adjusting for overdispersion ($\\hat{\\phi} = 1.592$) yields finite-sample $t(24) = 2.026, p = \\mathbf{0.0540}$ (95% CI: $[0.996, 1.615]$), sitting on the alpha boundary.",
        "2. **Binomial GLM & Overdispersion**: Grouped-binomial GLM yields **OR = 1.268 ($p = \\mathbf{0.0106}$)**. Adjusting for overdispersion ($\\hat{\\phi} = 1.592$) yields $t(24) = 2.026, p = \\mathbf{0.0540}$ (95% CI: $[0.996, 1.615]$), resting on the nominal alpha boundary."
    )
]

for old, new in replacements:
    if old in text:
        text = text.replace(old, new)
    else:
        print("Warning: not found:", old[:30])

with open("writeup/submission_writeup.md", "w", encoding="utf-8") as f:
    f.write(text)

words = text.split()
print("Updated final writeup word count:", len(words))
