content = open("writeup/submission_writeup.md", encoding="utf-8").read()

# Replace any corrupted R characters in Figure 4
content = content.replace("Panel B: R increases", "Panel B: $R^2$ increases")
content = content.replace("Panel B: R increases", "Panel B: $R^2$ increases")

# Replace in Section 5
old_s5_1 = "3. **Athlete Bootstrap**: Across 2,000 player bootstrap resamples, the 95% percentile CI for $\\beta$ is positive: **$[+0.0006, +0.0207]$ ($p = \\mathbf{0.0400}$)**.\n4. **Outlier Sensitivity (Javon Solomon Check)**: Dropping Day 3 standout Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ (SE = 0.0041, $t = 1.688, p = \\mathbf{0.1048}$), demonstrating small-sample outlier sensitivity.\n5. **Out-of-Sample Validation (LODYO)**: Cross-validation yields an aggregate RMSE reduction of **+9.8%** ($0.0273 \\to 0.0247$). Out-of-sample evidence is mixed across cohorts: test RMSE improves by **+14.4% in 2024** and **+26.7% in 2025**, but degrades by **-9.7% in 2023** (RMSE $0.02286 \\to 0.02508$).\n6. **Opportunity Threshold Sensitivity**: Predeclared tests from $M_i \\ge 10$ to $50$ yield stable slopes ($\\beta \\in [+0.0101, +0.0136]$). At $M_i \\ge 30$ ($N=27$), fit strengthens to $\\Delta R^2 = +0.254, p = 0.0047$ (HC3 $p = 0.0145$); at $M_i \\ge 10$ ($N=33$), $\\Delta R^2 = +0.142$ (HC3 $p = 0.0540$).\n7. **Positional Contrast**: In an identical Interior Linemen model ($N=26$), Peak Bend is non-significant ($p = 0.371$). A pooled interaction model yields $\\beta = +0.0098$ ($p = 0.0697$), supporting edge vs. interior mechanical divergence."

new_s5_1 = "3. **Athlete Bootstrap**: 2,000 bootstrap resamples yield positive 95% percentile CI: **$[+0.0006, +0.0207]$ ($p = \\mathbf{0.0400}$)**.\n4. **Outlier Sensitivity (Javon Solomon Check)**: Dropping Day 3 standout Javon Solomon ($N=28$) attenuates the slope to $\\beta = +0.0070$ (SE = 0.0041, $t = 1.688, p = \\mathbf{0.1048}$).\n5. **Out-of-Sample Validation (LODYO)**: Aggregate RMSE reduction is **+9.8%** ($0.0273 \\to 0.0247$), but generalization is mixed: 2024 (+14.4%) and 2025 (+26.7%) improve, while 2023 degrades by **-9.7%** (RMSE $0.02286 \\to 0.02508$).\n6. **Opportunity Threshold Sensitivity**: Predeclared tests from $M_i \\ge 10$ to $50$ yield stable slopes ($\\beta \\in [+0.0101, +0.0136]$). At $M_i \\ge 30$ ($N=27$), fit strengthens to $\\Delta R^2 = +0.254, p = 0.0047$ (HC3 $p = 0.0145$); at $M_i \\ge 10$ ($N=33$), $\\Delta R^2 = +0.142$ (HC3 $p = 0.0540$).\n7. **Positional Contrast**: In Interior Linemen ($N=26$), Peak Bend is non-significant ($p = 0.371$). A pooled interaction yields $\\beta = +0.0098$ ($p = 0.0697$)."

if old_s5_1 in content:
    content = content.replace(old_s5_1, new_s5_1)
    print("Replaced s5_1 successfully!")
else:
    print("Could not find old_s5_1 directly.")

open("writeup/submission_writeup.md", "w", encoding="utf-8").write(content)
print("Final word count:", len(open("writeup/submission_writeup.md", encoding="utf-8").read().split()))
