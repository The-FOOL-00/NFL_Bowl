import pandas as pd

pp = pd.read_csv('data/player_play.csv', low_memory=False)
players = pd.read_csv('data/players.csv')
games = pd.read_csv('data/games.csv')

pp = pp.merge(players[['nfl_id', 'display_name', 'nfl_position', 'draft_year']], on='nfl_id', how='left')
pp = pp.merge(games[['game_id', 'season', 'season_type']], on='game_id', how='left')

target_ids = [
    55942, 57140, 57160, 57136, 57142, 58362, 55947, 56078, 58283, 55877,
    55989, 57265, 57177, 58282, 57215, 58329, 57436, 57342, 57289, 55995,
    58344, 55991, 57356, 57334, 55905, 58381, 58330, 56026, 56038
]

rookie_reg = pp[(pp['nfl_id'].isin(target_ids)) & (pp['season'] == pp['draft_year']) & (pp['season_type'] == 'REG')].copy()
pass_plays = rookie_reg[rookie_reg['pass_result'].notna() & (rookie_reg['play_nullified_by_penalty'] != 'Y')].copy()

five_plays = pass_plays[(pass_plays['blitzing'] == False) & (pass_plays['coverage_assignment'] == 'NO_ASSIGNMENT')]
for idx, r in five_plays.iterrows():
    print(f"Player: {r['display_name']} ({r['nfl_id']}) | Game: {r['game_id']} | Play: {r['play_id']} | Pos: {r['lined_up_position']}")
    print(f"  Desc: {r['play_description']}")
    print(f"  blitzing: {r['blitzing']}, cov: {r['coverage_assignment']}, get_off: {r['player_get_off']}, qp: {r['quick_pressure']}, sack: {r['sack']}")
