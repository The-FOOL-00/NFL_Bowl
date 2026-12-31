import pandas as pd
import numpy as np

# Load datasets
players = pd.read_csv('data/players.csv')
combine = pd.read_csv('data/combine_results.csv')
pp = pd.read_csv('data/player_play.csv', low_memory=False)
games = pd.read_csv('data/games.csv')

target_ids = [
    55942, 57140, 57160, 57136, 57142, 58362, 55947, 56078, 58283, 55877,
    55989, 57265, 57177, 58282, 57215, 58329, 57436, 57342, 57289, 55995,
    58344, 55991, 57356, 57334, 55905, 58381, 58330, 56026, 56038
]

# Merge metadata
pp_games = pp.merge(games[['game_id', 'season', 'season_type', 'week']], on='game_id', how='left')
pp_cohort = pp_games[pp_games['nfl_id'].isin(target_ids)].merge(
    players[['nfl_id', 'display_name', 'draft_year', 'nfl_position', 'draft_overall_pick']],
    on='nfl_id',
    how='left'
)

# Rookie regular season filter
rookie_reg = pp_cohort[(pp_cohort['season'] == pp_cohort['draft_year']) & (pp_cohort['season_type'] == 'REG')].copy()

print(f"Total rookie regular season plays for 29 cohort: {len(rookie_reg)}")

# Pass plays without penalty nullification
pass_plays = rookie_reg[rookie_reg['pass_result'].notna() & (rookie_reg['play_nullified_by_penalty'] != 'Y')].copy()
print(f"Total rookie regular season pass plays (not nullified): {len(pass_plays)}")

# Cross-tabulate coverage_assignment vs blitzing
print("\n--- Cross-tabulation of coverage_assignment vs blitzing on pass plays ---")
ct = pd.crosstab(pass_plays['coverage_assignment'].fillna('MISSING'), pass_plays['blitzing'].fillna('MISSING'), margins=True)
print(ct)

# Check quick_pressure distribution across coverage_assignment and blitzing
print("\n--- Quick pressures across coverage_assignment vs blitzing ---")
ct_qp = pd.crosstab(
    pass_plays['coverage_assignment'].fillna('MISSING'),
    pass_plays['blitzing'].fillna('MISSING'),
    values=(pass_plays['quick_pressure'] == 1.0),
    aggfunc='sum',
    margins=True
).fillna(0).astype(int)
print(ct_qp)

# Let's inspect rows where blitzing == False
blitz_false = pass_plays[pass_plays['blitzing'] == False]
print(f"\nTotal rows with blitzing == False: {len(blitz_false)}")
print("Breakdown of coverage_assignment for blitzing == False:")
print(blitz_false['coverage_assignment'].value_counts(dropna=False))

# How many rows have blitzing == False AND (coverage_assignment is NaN or NO_ASSIGNMENT)?
# These are rows excluded SOLELY because blitzing == False!
solely_blitz_false = pass_plays[
    (pass_plays['blitzing'] == False) & 
    (pass_plays['coverage_assignment'].isna() | (pass_plays['coverage_assignment'] == 'NO_ASSIGNMENT'))
]
print(f"\nRows removed SOLELY because blitzing == False (i.e. coverage_assignment is isna or NO_ASSIGNMENT): {len(solely_blitz_false)}")
print(solely_blitz_false[['nfl_id', 'display_name', 'coverage_assignment', 'player_get_off', 'quick_pressure', 'time_to_pressure', 'sack']])

# Now let's inspect the current filter:
cov_drop_mask = (
    (pass_plays['coverage_assignment'].notna() & (pass_plays['coverage_assignment'] != 'NO_ASSIGNMENT')) |
    (pass_plays['blitzing'] == False)
)
retained_cand2 = pass_plays[~cov_drop_mask]
excluded_cand2 = pass_plays[cov_drop_mask]
print(f"\nCandidate 2 (current logged): Retained = {len(retained_cand2)}, Excluded = {len(excluded_cand2)}")
print(f"Quick pressures retained: {(retained_cand2['quick_pressure'] == 1.0).sum()}, Excluded: {(excluded_cand2['quick_pressure'] == 1.0).sum()}")

# What if we ONLY exclude genuine coverage drops:
# genuine coverage drop: coverage_assignment.notna() & (coverage_assignment != 'NO_ASSIGNMENT')
cov_drop_only_mask = (pass_plays['coverage_assignment'].notna() & (pass_plays['coverage_assignment'] != 'NO_ASSIGNMENT'))
retained_cov_only = pass_plays[~cov_drop_only_mask]
excluded_cov_only = pass_plays[cov_drop_only_mask]
print(f"\nExcluding ONLY coverage drops: Retained = {len(retained_cov_only)}, Excluded = {len(excluded_cov_only)}")
print(f"Quick pressures retained: {(retained_cov_only['quick_pressure'] == 1.0).sum()}, Excluded: {(excluded_cov_only['quick_pressure'] == 1.0).sum()}")

# What if we include ALL pass plays (Candidate 1)?
print(f"\nAll pass plays (Candidate 1): Retained = {len(pass_plays)}, Excluded = 0")
print(f"Quick pressures: {(pass_plays['quick_pressure'] == 1.0).sum()}")
