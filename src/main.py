# NBA Player Comparison: Compares two players stats and scores each one for a specific season

import requests


def get_season_row(player_id, season):
    url = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{player_id}/stats"
    data = requests.get(url).json()

    for category in data.get("categories", []):
        if category["name"] == "averages":
            rows = [row for row in category["statistics"] if row["season"]["year"] == season]
            if len(rows) == 0:
                return None

            chosen = rows[0]
            team = chosen.get("teamSlug", "").replace("-", " ").title()
            for row in rows:
                if "Totals" in row.get("teamSlug", ""):
                    chosen = row
                    team = "Multiple teams"

            return {
                "team": team,
                "position": chosen.get("position", "?"),
                "stats": dict(zip(category["labels"], chosen["stats"])),
            }
    return None


def search_players(name, season):
    url = "https://site.web.api.espn.com/apis/search/v2"
    response = requests.get(url, params={"query": name, "limit": 25})
    data = response.json()

    players = []
    for group in data.get("results", []):
        if group["type"] == "player":
            for item in group["contents"]:
                if "l:46" in item["uid"]:
                    player_id = item["uid"].split("a:")[1]
                    player = get_season_row(player_id, season)
                    if player is not None:
                        player["name"] = item["displayName"]
                        players.append(player)
    return players


def choose_player(name, season):
    players = search_players(name, season)
    if len(players) == 0:
        print("No NBA players named", name, "played in that season. Try the full name.")
        return None

    for i, player in enumerate(players):
        print(i + 1, player["name"], player["position"], player["team"])

    while True:
        choice = input("Pick a number: ")
        if choice.isdigit() and 1 <= int(choice) <= len(players):
            return players[int(choice) - 1]
        print("Please enter a number from the list.")


def ask_for_player(label, season):
    while True:
        name = input(label)
        player = choose_player(name, season)
        if player is not None:
            return player


season_text = input("Season (example 2024-25): ")
season = int(season_text[:4]) + 1

player1 = ask_for_player("First player: ", season)
player2 = ask_for_player("Second player: ", season)

print(player1["name"], player1["stats"]["PTS"])
print(player2["name"], player2["stats"]["PTS"])