# NBA Player Comparison Tool

A Python command-line tool that compares two NBA players' stats side by side and scores each one for a chosen season.

## The Problem

I have followed the NBA my whole life, and debates about who is the greatest of all time or whether one is better than another almost always come down to statistics. Finding credible numbers for a specific player and season means looking through multiple sources, which is slow and makes it hard to back up an argument. Without an easy way to compare players fairly, these debates stay shallow and rarely get the nuance they deserve.

## How It Works

I am building a Python command line program that lets you enter two NBA players, each with their own season, and prints their stats side by side. That means you can compare two different players or the same player in two different seasons. It also calculates an overall score for each player from a weighted formula, so debates can be settled with clear, consistent numbers.

The MVP includes:

- Asking for a season and a player name for each of the two players, then letting the user pick from a list that shows each match's position and team for that season
- Requesting season stats from ESPN's public NBA endpoints, which need no API key
- Printing every stat the two players share, with the main box score stats first
- Calculating a weighted overall score and showing which player scores higher

Responses from ESPN are saved to a local cache file, so looking up the same player or search again is instant and makes no new requests.

![System diagram](docs/diagram.png)

The planning documents are in the `docs/` folder: the [Eisenhower matrix](docs/Eisenhower%20Matrix.pdf) and the system diagram source file, [diagram.drawio.xml](docs/diagram.drawio.xml).

## Tech Stack

- **Language:** Python
- **requests:** Sends the HTTP calls to ESPN and turns the JSON response into Python dictionaries
- **json:** Saves ESPN responses to a local cache file so repeat lookups are faster
- **os:** Checks whether the cache file already exists
- **datetime:** Checks that a season the user types is not in the future
- **Data source:** ESPN's public NBA endpoints, which need no API key. These endpoints are unofficial and could change.
- **curl:** Used in the terminal to test the endpoints before writing any code
- **Git and GitHub:** Version control for the project, with a commit history that follows my build plan

## Setup

You need Python 3 installed (3.9 or newer works). Then, in a terminal:

```bash
git clone https://github.com/sidduoruganti/NBA-Player-Comparison
cd NBA-Player-Comparison
python3 -m venv venv
source venv/bin/activate
pip install requests
```

## Usage

From the project folder, with the virtual environment active, run:

```bash
python3 src/main.py
```

The program asks for a season and a player name for each of the two players. Seasons can be typed like `2024-25` or `2024-2025`, and each player can come from a different season. Enter a full first and last name, since ESPN's search can hide NBA players when you type only a common surname. If several players match, pick one from the numbered list.

```
Player 1 season (example 2024-25): 2015-16
Player 1 name: Stephen Curry
1 Stephen Curry G Golden State Warriors
Pick a number: 1
Player 2 season (example 2024-25): 1995-96
Player 2 name: Michael Jordan
1 Michael Jordan G Chicago Bulls
Pick a number: 1

             Stephen Curry (2015-16)    Michael Jordan (1995-96)
Team           Golden State Warriors               Chicago Bulls
Pos                                G                           G
GP                                79                          82
GS                                79                          82
MIN                             34.2                        37.7
PTS                             30.1                        30.4
REB                              5.4                         6.6
AST                              6.7                         4.3
STL                              2.1                         2.2
BLK                              0.2                         0.5
FG                         10.2-20.2                   11.2-22.6
FG%                             50.4                        49.5
3PT                         5.1-11.2                     1.4-3.2
3P%                             45.4                        42.7
FT                           4.6-5.1                     6.7-8.0
FT%                             90.8                        83.4
OR                               0.9                         1.8
DR                               4.6                         4.8
PF                               2.0                         2.4
TO                               3.3                         2.4
TS%                             67.1                        58.2
SCORE                           75.2                        73.7

Counted in score: PTS, REB, AST, STL, BLK, TO, FG%, FT%, TS%

Stephen Curry (2015-16) has the higher overall score.
```

The first lookup for a player takes a few seconds. After that, the response is saved in cache.json and repeat lookups are instant

After each comparison, the program asks if you want to compare another pair, so you can keep going without restarting.

## Roadmap

- [x] Compare another pair of players without restarting the program
- [x] Saving ESPN responses to a local file so repeat lookups make fewer requests
- [ ] Career-wide overall score across all seasons
- [ ] Percentile rankings against the rest of the league
- [ ] Playoff stats and advanced metrics such as PER
- [ ] Plus/minus per game in the score
- [ ] Search by last name only, which ESPN's search can't do reliably yet
