with open("writeup/submission_writeup.md", "r", encoding="utf-8") as f:
    text = f.read()

# Make a few targeted trims to create a solid margin below 2000 words (~1875 words)
replacements = [
    (
        "Linking Combine kinematics to rookie regular-season NFL outcomes across 2023–2025 draft classes ($N=29$ complete cases; 4,723 confirmed pass-rush opportunities and 158 quick pressures <2.5s from 7,381 rookie EDGE pass plays), we report three core findings:",
        "Linking Combine kinematics to rookie NFL outcomes ($N=29$ complete cases; 4,723 opportunities, 158 quick pressures from 7,381 EDGE pass plays), we report three findings:"
    ),
    (
        "Crucially, **63.6% of edge prospects in our cohort opted out of the 3-cone drill** (42 of 66 skipped testing), leaving teams without standardized agility metrics on draft night.",
        "Crucially, **63.6% of edge prospects in our cohort opted out of the 3-cone drill** (42 of 66 skipped testing), depriving teams of standardized agility metrics."
    ),
    (
        "In `player_play.csv` merged with `games.csv`, opportunities are operationalized under four criteria:\n1. **Rookie Regular Season:** `games.season == players.draft_year` and `games.season_type == 'REG'`.\n2. **Confirmed Pass Plays:** `pass_result.notna()` and `play_nullified_by_penalty != 'Y'`.\n3. **Exclusion of Confirmed Coverage Drops (Candidate 2A):** We strictly exclude snaps with explicit coverage assignments (`coverage_assignment.notna() & coverage_assignment != 'NO_ASSIGNMENT'`). We do not filter on `blitzing == False`, as defensive linemen in standard 4-man rushes are not schematic blitzers. All 158 credited quick pressures (<2.5s) occurred on unassigned trench pass-rushes.\n4. **Primary Outcome:** **Quick Pressure Rate (<2.5s)**: credited quick pressures divided by pass-rush opportunities ($M_i \\ge 20$). This yields 4,723 verified pass-rush opportunities and 158 quick pressures across 29 complete-case estimation prospects (from 7,381 total rookie regular-season EDGE pass plays).",
        "In `player_play.csv` merged with `games.csv`, opportunities are operationalized under four criteria:\n1. **Rookie Regular Season:** `season == draft_year` and `season_type == 'REG'`.\n2. **Confirmed Pass Plays:** `pass_result.notna()` and `play_nullified_by_penalty != 'Y'`.\n3. **Exclusion of Confirmed Coverage Drops (Candidate 2A):** Snaps with explicit coverage assignments (`coverage_assignment.notna() & coverage_assignment != 'NO_ASSIGNMENT'`) are excluded. We do not filter on `blitzing == False`, as 4-man rushes are not blitzes. All 158 quick pressures (<2.5s) occurred on unassigned trench rushes.\n4. **Primary Outcome:** **Quick Pressure Rate (<2.5s)**: credited quick pressures divided by pass opportunities ($M_i \\ge 20$), yielding 4,723 opportunities and 158 quick pressures across 29 prospects (from 7,381 rookie EDGE pass plays)."
    ),
    (
        "Across qualified rookie edge rushers:\n- 10-yard split correlates weakly with rookie quick-pressure rate ($r = -0.32$).\n- Peak Bend correlates positively with rookie quick-pressure rate ($r = +0.44$).\n- 10-yard split correlates with Peak Bend at $r = -0.48$, leaving over 75% of cornering variance uncaptured.\n- Prospects like **Javon Solomon** (1.66s split, 5th round, #1 Peak Bend at $8.51\\text{ yd/s}^2$) and **Cedric Johnson** (1.61s split, 6th round, $8.08\\text{ yd/s}^2$) display above-average cornering traits that stopwatches miss.",
        "Across qualified rookie edge rushers:\n- 10-yard split correlates weakly with quick-pressure rates ($r = -0.32$).\n- Peak Bend correlates positively with quick-pressure rates ($r = +0.44$).\n- 10-yard split correlates with Peak Bend at $r = -0.48$, leaving over 75% of cornering variance uncaptured.\n- Prospects like **Javon Solomon** (1.66s split, Rd 5, #1 Peak Bend at $8.51\\text{ yd/s}^2$) and **Cedric Johnson** (1.61s split, Rd 6, $8.08\\text{ yd/s}^2$) demonstrate cornering traits uncaptured by stopwatches."
    ),
    (
        "We estimate multiple linear regression and Binomial GLM models on qualifying rookie edge rushers ($M_i \\ge 20$ rookie pass opportunities, with official 10-yard split, $N=29$):",
        "We estimate multiple linear regressions and Binomial GLMs on qualifying rookie edge rushers ($M_i \\ge 20$, official 10-yd split, $N=29$):"
    )
]

for old, new in replacements:
    if old in text:
        text = text.replace(old, new)
    else:
        print("Warning: did not find replacement for:", old[:30])

with open("writeup/submission_writeup.md", "w", encoding="utf-8") as f:
    f.write(text)

print("Safe margin word count:", len(text.split()))
