# Authoritative Attempt Census & Population Reconciliation: Run the Hoop Drill

**Audit Date:** October 10, 2026  
**Deliverable File:** [`validation/attempt_census_reconciliation.md`](file:///c:/Users/Sundareswaran/NFL_Bowl/validation/attempt_census_reconciliation.md)  
**Standard:** Raw tracking row-level traceability, zero ambiguity in cohort labels, explicit accounting for all recorded and usable attempts.

---

## 1. Executive Summary & Raw Tracking Audit

Every record analyzed in the *Quantifying the Arc* feature extraction pipeline originates from [`data/combine_tracking.csv`](file:///c:/Users/Sundareswaran/NFL_Bowl/data/combine_tracking.csv). A systematic audit of the raw dataset yields the following ground-truth facts:

1. **Total Rows in Raw Tracking:** 463,189 rows across all drills and draft classes (2023–2025).
2. **Rows for `RUN_THE_HOOP_DRILL`:** Exactly **9,120 rows**.
3. **Entity Types:** 100.0% of rows have `entity_type == 'PLAYER'` (9,120 rows; 0 football/equipment tracking rows).
4. **Unique Event Identifiers (`event_id`):** Exactly **119 unique events**.
5. **Unique Athletes (`nfl_id`):** Exactly **109 unique athletes**.
6. **Unique Athlete-Attempt Pairs `(nfl_id, event_id)`:** Exactly **119 unique pairs**. There are zero shared event IDs across athletes.
7. **Positional Composition:** 100.0% of participating athletes belong to the defensive front:
   - **Defensive Ends (DE):** 33 unique athletes (37 attempts)
   - **Defensive Tackles (DT):** 43 unique athletes (47 attempts)
   - **Nose Tackles (NT):** 4 unique athletes (4 attempts)
   - **Outside Linebackers (OLB):** 29 unique athletes (31 attempts)
   - *Total:* 33 + 43 + 4 + 29 = **109 unique athletes** (119 attempts). Zero offensive linemen, wide receivers, defensive backs, or running backs participated in this drill.

---

## 2. Census Reconciliation Table

The table below reconciles all historical, audit, and raw population counts, identifying the precise reason for previous discrepancies:

```
+---------------------------------------------------------------------------------------------------------------------------------------+
| ATTEMPT CENSUS & POPULATION RECONCILIATION TABLE                                                                                      |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| Population / Filter Definition     | Unique    | Recorded | Usable    | Kinematic | Provenance / Reconciliation Explanation           |
|                                    | Athletes  | Attempts | Attempts  | Pass Rate |                                                   |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| 1. Raw Hoop Tracking (All Entities)| 109       | 119      | 119       | 100.0%    | Ground truth from combine_tracking.csv.           |
|                                    |           |          |           |           | 9,120 rows, entity_type = 'PLAYER'.               |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| 2. Defensive Line Front (DL/EDGE)  | 109       | 119      | 119       | 100.0%    | Identical to Population 1. 100% of hoop players   |
|                                    |           |          |           |           | are DE, DT, NT, or OLB.                           |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| 3. EDGE Rushers Only (DE / OLB)    | 62        | 68       | 68        | 100.0%    | 33 DE + 29 OLB; 56 with 1 rep, 6 with 2 reps      |
|                                    |           |          |           |           | (56 + 12 = 68 attempts).                          |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| 4. Interior DL Only (DT / NT)      | 47        | 51       | 51        | 100.0%    | 43 DT + 4 NT; 43 with 1 rep, 4 with 2 reps        |
|                                    |           |          |           |           | (43 + 8 = 51 attempts).                           |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| 5. EDGE Rookie Pass-Rush Pool      | 40        | 44       | 44        | 100.0%    | Drafted EDGE rushers with >= 20 rookie regular-   |
|    (Candidate 2A Denominator)      |           |          |           |           | season pass-rush opps and hoop tracking.          |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| 6. Final Estimation Sample (N=29)  | 29        | 33       | 33        | 100.0%    | Complete-case EDGE cohort with official 10-split. |
|                                    |           |          |           |           | 25 with 1 rep, 4 with 2 reps (25 + 8 = 33).       |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
| [DISCARDED] "184 recorded /        | —         | —        | —         | —         | Erroneous preliminary note from an unverified     |
| 139 usable attempts"               |           |          |           |           | working draft. No tracking rows support this.     |
+------------------------------------+-----------+----------+-----------+-----------+---------------------------------------------------+
```

### Kinematic Quality Criteria
An attempt is defined as usable if:
- Frame count $\ge 20$ (actual range: 64 to 96 frames; mean: 76.64 frames, std: 5.08).
- Median sampling interval $\Delta t \in [0.05, 0.20]\text{ s}$ (actual: exactly 0.10s across all 119 attempts).
- Finite, non-degenerate coordinates ($x, y, s$).

**Result:** Exactly **119 of 119 attempts (100.0%)** pass all kinematic quality criteria across all Savitzky-Golay smoothing windows ($w \in [5, 15]$).

---

## 3. Discrepancy Resolution: The Origin of "184 / 139"

An earlier working draft referenced "184 recorded hoop attempts across all players" and "139 usable kinematic attempts among defensive linemen." 

A complete audit of every raw file in `data/` confirms:
1. `combine_tracking.csv` contains only **119 total event IDs** and **9,120 rows** for `RUN_THE_HOOP_DRILL`.
2. The number 184 does not exist in any tracking table. It was an unverified draft typo that inadvertently entered an intermediate working note.
3. The number 139 does not represent usable DL attempts. The true usable DL attempt count is **119**.
4. All authoritative models, figures, and manifests in this repository have always run on the true 119 attempts across 109 prospects (as reflected in `data/dl_hoop_kinematics.csv`).

---

## 4. Repeatability Cohorts & Disambiguation of Table Labels

In the raw tracking data, exactly **10 athletes completed two attempts** (and 0 athletes completed $>2$ attempts). 

The table below provides the authoritative census of all 10 repeated athletes, their position, draft pedigree, on-field participation, and cohort membership:

```
+-----------------------------------------------------------------------------------------------------------------------------------------+
| AUTHORITATIVE REPEATED-ATHLETE CENSUS (ALL 10 ATHLETES WITH 2 RECORDED HOOP ATTEMPTS)                                                   |
+----+--------+-----------------------+----------+------+------+-------+-------+----------+----------+-------------+----------------------+
| #  | NFL ID | Athlete Name          | Position | Pos  | Draft| Pick  | Pass  | Quick    | 10-yd    | In N=29 Est | Status / Exclusion   |
|    |        |                       | Group    | (Raw)| Year | (Ovr) | Opps  | Pressures| Split (s)| Cohort?     | Reason               |
+----+--------+-----------------------+----------+------+------+-------+-------+----------+----------+-------------+----------------------+
| 1  | 57140  | Jared Verse           | EDGE     | OLB  | 2024 | 19    | 447   | 27       | 1.60     | YES         | Complete Case        |
| 2  | 57195  | Bralen Trice          | EDGE     | OLB  | 2024 | 74    | 0     | 0        | 1.65     | NO          | Injured Reserve (0 op|
| 3  | 57218  | McKinnley Jackson     | INTERIOR | DT   | 2024 | 97    | 128   | 2        | 1.78     | NO          | Interior DL Position |
| 4  | 57265  | Austin Booker         | EDGE     | DE   | 2024 | 144   | 145   | 4        | 1.67     | YES         | Complete Case        |
| 5  | 57334  | Cedric Johnson        | EDGE     | DE   | 2024 | 214   | 52    | 3        | 1.61     | YES         | Complete Case        |
| 6  | 58271  | Ashton Gillotte       | EDGE     | DE   | 2025 | 66    | 247   | 4        | NaN      | NO          | Missing 10-yd Split  |
| 7  | 58344  | Tyrion Ingram-Dawkins | EDGE     | DE   | 2025 | 139   | 66    | 2        | 1.69     | YES         | Complete Case        |
| 8  | 58403  | Warren Brinson        | INTERIOR | DT   | 2025 | 198   | 140   | 0        | 1.76     | NO          | Interior DL Position |
| 9  | 58452  | Tommy Akingbesote     | INTERIOR | DT   | 2025 | 247   | 0     | 0        | 1.77     | NO          | Interior DL Position |
| 10 | 58963  | Cam Horsley           | INTERIOR | DT   | 2025 | UDFA  | 6     | 0        | NaN      | NO          | Interior DL Position |
+----+--------+-----------------------+----------+------+------+-------+-------+----------+----------+-------------+----------------------+
```

### Disambiguation of Population Subsamples
To prevent future ambiguity, all research tables and reports must strictly adhere to the following standardized labels:

1. **`All Repeated DL (N = 10)`:** All 10 defensive linemen (6 EDGE, 4 Interior DT) who logged 2 usable hoop attempts. Test-retest correlation: $r = 0.4882$ (Peak), $r = 0.5768$ (P90).
2. **`All Repeated EDGE (N = 6)`:** All 6 edge rushers (DE/OLB) who logged 2 usable hoop attempts. Test-retest correlation: $r = 0.5424$ (Peak), $r = 0.6803$ (P90).
3. **`Repeated EDGE in Final Estimation Cohort (N = 4)`:** The 4 edge rushers who completed 2 hoop trials AND meet all estimation sample criteria ($\ge 20$ pass-rush opps and valid electronic 10-split): Jared Verse, Austin Booker, Cedric Johnson, Tyrion Ingram-Dawkins. Test-retest correlation: $r = 0.1637$ (Peak), $r = 0.7285$ (P90).

*Ambiguous labels such as "EDGE in estimation sample N=6 (4 drafted EDGE)" are completely eliminated.*
