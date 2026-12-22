# Football Odds Calibration Project

Data analytics project exploring how accurate bookmaker odds are in the top 5 European football leagues. The project combines data cleaning, probability calibration and four methods of removing the bookmaker's margin to check if unlikely results are really overpriced.

App: https://footballodds-edsqoudmotkdae24rgk5p8.streamlit.app/

Data: https://football-data.co.uk/data.php

## Problem
Bookmakers make predictions and make money from betting. Odds are a prediction, but they also include the bookmaker's margin. The usual way of removing it is the simplest one, and it can make the odds look more biased than they are. This is known as the favourite-longshot bias.

## Insights
- Odds are close to what really happens, draws are the hardest result to predict
- With the simple method, longshots look slightly overpriced and strong home favourites underpriced
- With the odds ratio, Shin and power methods most of this bias disappears, so it comes mostly from how the margin is removed
- Margins fell from about 108.5% (Bet365) and 110% (Bet&Win) to under 106% in 20 seasons
- Betting on the favourite every time loses 3-4% in the long run

## Approach
- Data cleaning (36,188 matches, 5 leagues, 20 seasons, 2 bookmakers)
- EDA (match results, home advantage, margins)
- Calibration of the odds and Brier score decomposition
- Comparison of four margin removal methods
- SQL database and queries

## Files
- `build_panel.py` - cleans the CSV files and joins them into one table
- `devig_proportional.py` - calculates the margin and removes it the simple way
- `devig3.py` - removes the margin with the odds ratio, Shin and power methods
- `calibration.py` - functions for calibration and the main plots
- `1_panel_data.ipynb` - research question, glossary, data checks, EDA
- `2_odds_calibration.ipynb` - calibration of the odds
- `3_methods_comparison.ipynb` - comparison of the methods, conclusion
- `4_querying.ipynb` - SQLite database and SQL queries
- `app.py` - Streamlit app
- `requirements.txt` - Python packages

## How to run
1. Install the packages: `pip install -r requirements.txt`
2. Download the top division CSV files from the data link and put them in the folders `EN`, `SP`, `IT`, `FR`, `DE`. Name them `E1`, `S1`, `I1`, `F1`, `D1` with the season number, from `E1 (0).csv` for 2006-2007 to `E1 (19).csv` for 2025-2026
3. Run `build_panel.py`, then `devig_proportional.py`, then `devig3.py`
4. Run the notebooks from 1 to 4
5. Start the app: `streamlit run app.py`