with open("writeup/submission_writeup.md", "r", encoding="utf-8") as f:
    text = f.read()

replacements = [
    # Center-of-mass replacements
    (
        "Modeling center-of-mass trajectories through Frenet-Serret curves,",
        "Modeling 2D tracking trajectories through Frenet-Serret curves,"
    ),
    (
        "*Biomechanical Clarification:* Tracking captures center-of-mass kinematics ($a_c(t)$ is an acceleration proxy derived from position, not direct ground-reaction force).",
        "*Biomechanical Clarification:* Tracking captures 2D player coordinates ($a_c(t)$ is an acceleration proxy derived from tracked position, not direct ground-reaction force or body center-of-mass)."
    ),
    (
        "1. **Kinematic Proxy**: Optical tracking captures center-of-mass trajectory curvature, not direct ground-reaction force or joint torque.",
        "1. **Kinematic Proxy**: Optical tracking captures 2D player coordinates on the field, not true body center-of-mass, ground-reaction forces, or joint torques."
    ),
    # 3-cone opt-out replacements
    (
        "Crucially, **63.6% of edge prospects in our cohort opted out of the 3-cone drill** (42 of 66 skipped testing), depriving teams of standardized agility metrics.",
        "Crucially, **63.6% of edge prospects in our cohort had no recorded 3-cone result** (42 of 66 with no official time), depriving teams of standardized agility metrics."
    ),
    (
        "| **3-Cone Agility Drill** | **24 / 66** | **19 / 52** | **43 / 118** | **36.4% (63.6% Opt-Out)** |",
        "| **3-Cone Agility Drill** | **24 / 66** | **19 / 52** | **43 / 118** | **36.4% (63.6% No Recorded Result)** |"
    ),
    (
        "Because nearly two-thirds of edge prospects skip the 3-cone drill, positional tracking restores objective cornering evaluations for 93.9% of EDGE prospects.",
        "Because nearly two-thirds of edge prospects have no recorded 3-cone time, tracking restores objective cornering evaluations for 93.9% of EDGE prospects."
    ),
    (
        "Because 63.6% of edge prospects skip the 3-cone drill, Peak Bend provides an automated supplementary screening metric:",
        "Because 63.6% of edge prospects have no recorded 3-cone result, Peak Bend provides an automated supplementary screening metric:"
    ),
    (
        "helping bridge the 3-cone opt-out gap while remaining bounded by sample size and out-of-sample uncertainty.",
        "helping bridge the 3-cone testing gap while remaining bounded by sample size and out-of-sample uncertainty."
    )
]

for old, new in replacements:
    if old in text:
        text = text.replace(old, new)
        print("Replaced:", old[:40])
    else:
        print("Warning: not found:", old[:40])

# Add threshold sensitivity
target_pos = "6. **Positional Contrast**:"
if "Opportunity Threshold Sensitivity" not in text and target_pos in text:
    replacement = (
        "6. **Opportunity Threshold Sensitivity**: Predeclared tests from $M_i \\ge 10$ to $50$ yield stable slopes ($\\beta \\in [+0.0101, +0.0136]$). At $M_i \\ge 30$ ($N=27$), fit strengthens to $\\Delta R^2 = +0.254, p = 0.0047$ (HC3 $p = 0.0145$); at $M_i \\ge 10$ ($N=33$), $\\Delta R^2 = +0.142$ (HC3 $p = 0.0540$).\n"
        "7. **Positional Contrast**:"
    )
    text = text.replace(target_pos, replacement)
    print("Added threshold sensitivity bullet!")

with open("writeup/submission_writeup.md", "w", encoding="utf-8") as f:
    f.write(text)

words = text.split()
print("Updated submission_writeup.md!")
print("Word count:", len(words))
