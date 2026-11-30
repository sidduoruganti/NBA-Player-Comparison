# NBA Player Comparison: Compares two players stats and scores each one for a specific season

import datetime
import json
import os
import requests

# saves ESPN responses so I don't ask ESPN for the same thing twice
CACHE_FILE = "cache.json"

# how much each stat counts. turnovers are negative since they hurt your team
# TS% already measures efficiency, so FG% and FT% are small
WEIGHTS = {
    "PTS": 1.25,
    "REB": 1.2,
    "AST": 1.5,
    "STL": 2.0,
    "BLK": 2.0,
    "TO": -2.0,
    "FG%": 0.1,
    "FT%": 0.05,
    "TS%": 0.2,
}

# the NBA didn't track steals and blocks until 1974, or turnovers until 1978
FIRST_YEAR = {"STL": 1974, "BLK": 1974, "TO": 1978}

# main stats first, then the rest
TABLE_ORDER = ["GP", "GS", "MIN", "PTS", "REB", "AST", "STL", "BLK",
               "FG", "FG%", "3PT", "3P%", "FT", "FT%", "OR", "DR", "PF", "TO", "TS%"]


def load_cache():
    if not os.path.exists(CACHE_FILE):
        return {}
    try:
        with open(CACHE_FILE) as file:
            return json.load(file)
    except ValueError:
        # if the file is broken, just start over
        return {}


def save_cache():
    with open(CACHE_FILE, "w") as file:
        json.dump(cache, file)


def get_json(url, params=None):
    # the search terms are part of the key so different searches don't mix
    key = url + str(params)
    if key in cache:
        return cache[key]

    response = requests.get(url, params=params)
    data = response.json()
    # only save good responses so errors don't get stuck in the cache
    if response.status_code == 200:
        cache[key] = data
        save_cache()
    return data


cache = load_cache()


def split_made_attempted(text):
    # ESPN gives shooting as text like "10.6-22.6" (made-attempted)
    made, attempted = text.split("-")
    return float(made), float(attempted)


def true_shooting(stats):
    # ESPN doesn't give TS%, so I calculate it. it counts 3s and free throws too
    try:
        fgm, fga = split_made_attempted(stats["FG"])
        ftm, fta = split_made_attempted(stats["FT"])
        points = float(stats["PTS"])
    except (ValueError, KeyError):
        # some old seasons have missing values
        return "-"

    # 0.44 is the usual estimate for free throws
    denominator = 2 * (fga + 0.44 * fta)
    if denominator == 0:
        return "-"
    return str(round(points / denominator * 100, 1))


def get_season_row(player_id, season):
    url = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{player_id}/stats"
    data = get_json(url)

    for category in data.get("categories", []):
        if category["name"] == "averages":
            rows = []
            for row in category["statistics"]:
                if row["season"]["year"] == season:
                    rows.append(row)
            if len(rows) == 0:
                return None

            # traded players have a row for each team plus a Totals row
            # I use Totals so the stats cover the whole season
            chosen = rows[0]
            team = chosen.get("teamSlug", "").replace("-", " ").title()
            for row in rows:
                if "Totals" in row.get("teamSlug", ""):
                    chosen = row
                    team = "Multiple teams"

            # match each label to the value in the same spot
            stats = {}
            for i in range(len(category["labels"])):
                stats[category["labels"][i]] = chosen["stats"][i]
            stats["TS%"] = true_shooting(stats)

            return {
                "team": team,
                "position": chosen.get("position", "?"),
                "season": chosen["season"]["displayName"],
                "year": chosen["season"]["year"],
                "stats": stats,
            }
    return None


def search_players(name, season):
    url = "https://site.web.api.espn.com/apis/search/v2"
    # ask for 25 results because the search includes every sport
    # 10 cut off some NBA players
    data = get_json(url, {"query": name, "limit": 25})

    players = []
    found = 0
    for group in data.get("results", []):
        if group["type"] == "player":
            for item in group["contents"]:
                # l:46 means NBA
                if "l:46" in item["uid"]:
                    found += 1
                    # the ID is the number after a:
                    player_id = item["uid"].split("a:")[1]
                    player = get_season_row(player_id, season)
                    if player is not None:
                        player["name"] = item["displayName"]
                        players.append(player)
    # found tells me if the player exists even if they didn't play that season
    return players, found


def choose_player(name, season):
    players, found = search_players(name, season)
    if len(players) == 0:
        if found == 0:
            print("No NBA player found named", name + ". Try the full name.")
        else:
            print("Found NBA players named", name + ", but none of them played in that season.")
        return None

    for i, player in enumerate(players):
        print(i + 1, player["name"], player["position"], player["team"])

    while True:
        choice = input("Pick a number: ")
        if choice.isdigit() and 1 <= int(choice) <= len(players):
            return players[int(choice) - 1]
        print("Please enter a number from the list.")


def ask_for_season(label):
    while True:
        text = input(label + " season (example 2024-25): ").strip()
        parts = text.split("-")
        # only allow one season like 2024-25 or 2024-2025 (not 1995-1998)
        if len(parts) == 2 and len(parts[0]) == 4 and parts[0].isdigit():
            start = int(parts[0])
            end_year = str(start + 1)
            short_end = end_year[2:]
            if parts[1] == end_year or parts[1] == short_end:
                # 1946 was the first season
                if 1946 <= start <= datetime.date.today().year:
                    # ESPN names a season by the year it ends, so 2024-25 is 2025
                    return start + 1
        print("Please enter one season like 2024-25 or 2024-2025.")


def ask_for_player(label):
    season = ask_for_season(label)

    # keep asking for a name, but don't ask for the season again
    while True:
        name = input(label + " name: ")
        player = choose_player(name, season)
        if player is not None:
            return player


def to_number(text):
    try:
        return float(text)
    except ValueError:
        return None


def stats_in_score(p1, p2):
    # only count a stat if both seasons have it so older players aren't punished
    labels = []
    for label in WEIGHTS:
        first = FIRST_YEAR.get(label, 0)
        if p1["year"] < first or p2["year"] < first:
            continue
        if to_number(p1["stats"].get(label, "-")) is None:
            continue
        if to_number(p2["stats"].get(label, "-")) is None:
            continue
        labels.append(label)
    return labels


def overall_score(player, labels):
    total = 0
    for label in labels:
        total += to_number(player["stats"][label]) * WEIGHTS[label]
    return total


def player_label(player):
    return player["name"] + " (" + player["season"] + ")"


def print_row(label, value1, value2, width):
    print(label.ljust(8) + value1.rjust(width) + value2.rjust(width))


def print_comparison(p1, p2, score1, score2):
    header1 = player_label(p1)
    header2 = player_label(p2)
    width = max(len(header1), len(header2)) + 4

    print()
    print_row("", header1, header2, width)
    print_row("Team", p1["team"], p2["team"], width)
    print_row("Pos", p1["position"], p2["position"], width)
    for label in TABLE_ORDER:
        if label in p1["stats"] and label in p2["stats"]:
            print_row(label, p1["stats"][label], p2["stats"][label], width)
    # show any other stat both players have
    for label in p1["stats"]:
        if label not in TABLE_ORDER and label in p2["stats"]:
            print_row(label, p1["stats"][label], p2["stats"][label], width)
    print_row("SCORE", str(round(score1, 1)), str(round(score2, 1)), width)


# keep comparing until the user says no
while True:
    player1 = ask_for_player("Player 1")
    player2 = ask_for_player("Player 2")

    labels = stats_in_score(player1, player2)
    score1 = overall_score(player1, labels)
    score2 = overall_score(player2, labels)
    print_comparison(player1, player2, score1, score2)

    print()
    print("Counted in score:", ", ".join(labels))
    skipped = []
    for label in WEIGHTS:
        if label not in labels:
            skipped.append(label)
    if len(skipped) > 0:
        print("Not counted (not recorded for both seasons):", ", ".join(skipped))

    print()
    if score1 > score2:
        print(player_label(player1), "has the higher overall score.")
    elif score2 > score1:
        print(player_label(player2), "has the higher overall score.")
    else:
        print("The two scores are tied.")

    print()
    again = input("Compare another pair? (y/n): ").strip().lower()
    if again != "y" and again != "yes":
        break