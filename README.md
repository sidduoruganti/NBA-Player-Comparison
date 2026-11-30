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
- **Data source:** ESPN's public NBA endpoints, which need no API key. These endpoints are unofficial and could change
- **curl:** Used in the terminal to test the endpoints before writing any code
- **Git and GitHub:** Version control for the project, with a commit history that follows my build plan

## Roadmap

- [x] Saving ESPN responses to a local file so repeat lookups make fewer requests
- [ ] Career-wide overall score across all seasons
- [ ] Percentile rankings against the rest of the league
- [ ] Playoff stats and advanced metrics such as PER
- [ ] Plus/minus per game in the score (ESPN only has it for recent seasons)
- [ ] Search by last name only, which ESPN's search can't do reliably yet
