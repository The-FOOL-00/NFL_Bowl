import pandas as pd

pp = pd.read_csv("data/player_play.csv", low_memory=False)
games = pd.read_csv("data/games.csv")
players = pd.read_csv("data/players.csv")

chop = players[players["display_name"].str.contains("Chop Robinson", case=False, na=False)]
baron = players[players["display_name"].str.contains("Tyler Baron", case=False, na=False)]

print("Chop Robinson player info:")
print(chop[["nfl_id", "display_name", "draft_year", "draft_round", "draft_overall_pick", "nfl_position"]])

print("\nTyler Baron player info:")
print(baron[["nfl_id", "display_name", "draft_year", "draft_round", "draft_overall_pick", "nfl_position"]])

# Check Chop Robinson play: game 2024121502, play 2974
chop_id = chop["nfl_id"].iloc[0]
chop_play = pp[(pp["game_id"] == 2024121502) & (pp["play_id"] == 2974) & (pp["nfl_id"] == chop_id)]
print("\nChop play row in player_play:")
print(chop_play[["game_id", "play_id", "nfl_id", "sack", "quick_pressure", "time_to_pressure", "play_description"]].to_dict(orient="records"))
chop_game = games[games["game_id"] == 2024121502]
print("Chop game info:", chop_game[["game_id", "season", "season_type", "week", "home_team_abbr", "visitor_team_abbr"]].to_dict(orient="records"))

# Check Tyler Baron play: game 2025092900, play 3796
baron_id = baron["nfl_id"].iloc[0]
baron_play = pp[(pp["game_id"] == 2025092900) & (pp["play_id"] == 3796) & (pp["nfl_id"] == baron_id)]
print("\nBaron play row in player_play:")
print(baron_play[["game_id", "play_id", "nfl_id", "sack", "quick_pressure", "time_to_pressure", "play_description"]].to_dict(orient="records"))
baron_game = games[games["game_id"] == 2025092900]
print("Baron game info:", baron_game[["game_id", "season", "season_type", "week", "home_team_abbr", "visitor_team_abbr"]].to_dict(orient="records"))
