import pandas as pd

players = pd.read_csv('data/players.csv')
p_ids = set(players['nfl_id'])

hallucinated_ids = [
    55263, 55306, 55318, 55325, 55335, 55344, 55388, 55423, 55428, 55476,
    56439, 56441, 56443, 56445, 56447, 56467, 56475, 56490, 56498, 56501,
    56569, 56611, 57321, 57324, 57327, 57335, 57351, 57366, 57371
]

print("=== CHECKING THE 29 IDS FROM THE ERRONEOUS TABLE ===")
found = [nid for nid in hallucinated_ids if nid in p_ids]
print(f"Found {len(found)} of 29 in data/players.csv:\n")

for nid in hallucinated_ids:
    if nid in p_ids:
        row = players[players['nfl_id'] == nid].iloc[0]
        print(f"ID {nid}: {row['display_name']} (Pos: {row['nfl_position']}, Draft: {row['draft_year']}, Pick: {row['draft_overall_pick']})")
    else:
        print(f"ID {nid}: >>> NOT PRESENT IN data/players.csv! <<<")

print("\n=== NOW SEARCHING REAL NFL IDS FOR THOSE NAMES IN players.csv ===")
names_in_erroneous_table = [
    "Will Anderson", "Felix Anudike-Uzomah", "Derick Hall", "Isaiah Foskey", "BJ Ojulari",
    "Keion White", "Byron Young", "Nick Herbig", "Dylan Horton", "Viliami Fehoko",
    "Laiatu Latu", "Dallas Turner", "Jared Verse", "Chop Robinson", "Darius Robinson",
    "Marshawn Kneeland", "Chris Braswell", "Jonah Elliss", "Bralen Trice", "Adisa Isaac",
    "Javon Solomon", "Cedric Johnson", "James Pearce", "Nic Scourton", "Abdul Carter",
    "Mykel Williams", "Donovan Ezeiruaku", "Kyle Kennard", "Landon Jackson"
]

for name in names_in_erroneous_table:
    match = players[players['display_name'].str.contains(name, case=False, na=False)]
    if len(match) > 0:
        for _, r in match.iterrows():
            print(f"Real ID for '{name}': {r['nfl_id']} | {r['display_name']} ({r['nfl_position']}, {r['draft_year']})")
    else:
        print(f"Real ID for '{name}': NOT FOUND IN PLAYERS.CSV")
