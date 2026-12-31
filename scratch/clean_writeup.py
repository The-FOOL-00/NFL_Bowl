with open("writeup/submission_writeup.md", "r", encoding="utf-8") as f:
    text = f.read()

print("Initial word count:", len(text.split()))

# Target phrases to simplify
subs = [
    (
        "NFL front offices evaluating pass rushers have historically anchored physical testing to linear stopwatches—primarily the 40-yard dash and 10-yard split. Yet, edge rushers rarely win linearly; their mechanical challenge is turning the corner against offensive tackles and flattening their path toward the quarterback—a trait termed **\"Bend\"**.",
        "Front offices evaluating edge rushers historically anchor physical testing to linear stopwatches (40-yard dash, 10-yard split). Yet edge rushers rarely win linearly; their mechanical demand is turning the corner against offensive tackles and flattening their angle toward the quarterback—a trait termed **\"Bend\"**."
    ),
    (
        "Traditional agility testing (the 3-cone drill) measures stop-and-start reversals rather than continuous cornering.",
        "Traditional 3-cone drills evaluate stop-and-start reversals rather than continuous cornering."
    ),
    (
        "leaving front offices without standardized agility metrics on draft night.",
        "leaving teams without standardized agility metrics on draft night."
    ),
    (
        "To address this gap, we evaluate **10 Hz optical tracking from the Combine's positional \"Run the Hoop\" drill** (93.9% completion rate). Modeling center-of-mass trajectories through Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic proxy for cornering ability under speed.",
        "To address this gap, we evaluate **10 Hz optical tracking from the Combine's positional \"Run the Hoop\" drill** (93.9% completion rate). Modeling center-of-mass trajectories through Frenet-Serret curves, we extract **Peak Centripetal Acceleration** ($a_{c,\\max} = \\max_t [v(t)^2 \\kappa(t)]$) as a kinematic proxy for cornering under speed."
    ),
    (
        "Because nearly two-thirds of edge rushers skip the 3-cone drill, positional tracking restores objective cornering evaluations for 93.9% of EDGE prospects.",
        "Because nearly two-thirds of edge prospects skip the 3-cone drill, positional tracking restores objective cornering evaluations for 93.9% of EDGE prospects."
    ),
    (
        "Conventional draft evaluation assumes an edge prospect with a fast 10-yard split possesses cornering agility. Empirical data shows this assumption is incomplete.",
        "Draft evaluation often presumes fast 10-yard splits guarantee cornering agility; empirical tracking reveals this assumption is incomplete."
    ),
    (
        "Recent work by Bansal (2024) formulated lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). In-game rush paths are confounded by blocker engagement; testing whether drill bend predicts game trajectory curvature evaluates an intermediate proxy rather than pass-rush success.",
        "Bansal (2024) examined lateral acceleration ($a_{\\text{lat}} = v^2/R$) and reported that Combine bend did not correlate with in-game trajectory curvature ($\\rho = -0.0015$). However, in-game paths are heavily confounded by blocker engagement, evaluating an intermediate path proxy rather than pass-rush success."
    ),
    (
        "Evaluated against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$).",
        "Evaluated directly against **on-field production (quick pressures <2.5s)**, Combine Peak Bend provides an exploratory predictive signal ($\\Delta R^2 = +18.82\\%, p = 0.0153$)."
    ),
    (
        "Furthermore, our kinematic check highlights drill mechanics:",
        "Our kinematic analysis reconciles drill mechanics:"
    ),
    (
        "Because 63.6% of edge rushers skip the 3-cone drill, Peak Bend provides an automated screening filter:",
        "Because 63.6% of edge prospects skip the 3-cone drill, Peak Bend provides an automated screening metric:"
    )
]

for old, new in subs:
    if old in text:
        text = text.replace(old, new)
    else:
        print("Not found:", old[:40])

final_words = text.split()
print("Final word count:", len(final_words))

with open("writeup/submission_writeup.md", "w", encoding="utf-8") as f:
    f.write(text)
