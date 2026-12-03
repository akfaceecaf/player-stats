# Player Stats

Player Stats is a browser extension to display NBA stats. Simply hover over a player's name on your page to get that player's stats by season.

<img src="./assets/usage.gif" width="750" />

## Usage

1. Navigate to a page that has NBA player names (e.g. Yahoo Sports, Lakers Nation, etc.)
2. Upon page load, the extension will automatically scan and highlight NBA player names on the page. If you have the extension enabled, you should see that Lebron James is highlighted right here!
3. Hover over a highlighted player's name to view a popup of their stats by season. You can toggle between Regular Season and Playoff stats.

## Installation

### Browser Extension

Currently, Player Stats is in beta and is unavailable on the Chrome Web Store. An unpacked version of the extension will need to be loaded.

1. Clone the player-stats repo or download the project as a zip and unpack the zip file
2. In Chrome, go to chrome://extensions
3. Click 'Load unpacked'
4. In the parent folder, select the extension/ folder

## Project Structure

```
player-stats/
|- extension/
|    |- src/
|    |    |- lib/ // helper functions to make requests to server endpoints, parse text
|    |    |- content.js // script for content rendering and event listening (popup, highlighting player names)
|    |    |- highlight.css // highlight API player styling
|    |    |- popup.js // player-stats extension popup scan button event handlers
|    |    |- service-worker.js // handle message requests for parsing text, fetching player stats from API
|    |- manifest.json // Manifest file for Chrome Extension setup
|    |- popup.html // player-stats extension popup
|- api/
|    |- data/ // static nba data csv files
|    |- src/
|    |    |- classes/ // player, metadata, dataset row, player repository classes
|    |    |- db/ // db classes, table and column schema
|    |    |- player.py // functions to fetch players, player metadata
|    |    |- snapshot.py // script to execute batch run of player data and save to DB
|    |    |- stats.py // functions to fetch player stats
|    |    |- utils.py // helper functions (connecting to db instance)
|    |- api.py // API server script
|    |- requirements.txt // pip installation requirements
|- README.md
```

## Notes

- This project is inspired by [aajfranklin's Click-And-Roll](https://github.com/aajfranklin/Click-And-Roll) project which was discontinued.
- NBA Data is fetched via the nba_api python package endpoints.
  - Note: due to Cloud IP addresses being blocked on stats.nba.com API, the extension fetches data from a database hosted on the Player Stats server. This database is updated via a manual batch run every few days to extract the latest player data from nba_api.
- Player Stats uses the **AhoCorasick algorithm** to parse texts for player names. This project leverages [BrunoRB's ahocorasick version](https://github.com/BrunoRB/ahocorasick) to implement the algorithm.

## Troubleshooting

- Player names not highlighting: currently, names which don't match the playerId's exact name string in the database won't be able to be highlighted. A few examples:
  - Nicknames (Chef Curry, King James)
  - Names without accents (Luka Doncic does not work, Luka Dončić works)
  - Names with initials (J.J. Redick does not work, JJ Redick works)
- Popup takes long time to load on hover: as this is hosted on a small server, periods of inactivity may require the server to trigger a warm up which may take a few seconds. However, subsequent player data fetches should be much quicker.
- Error fetching player data: this could be due to:
  - Player Stats server is not running
