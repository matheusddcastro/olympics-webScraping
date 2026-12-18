# Medal Distribution and National Success at the Summer Olympics, 2000-2024

This is a Python data programming project that scrapes the medal tables of the last seven Summer Olympic Games from Wikipedia, cleans the data, stores it in an SQLite database and analyses which countries succeed and why.

## Research Questions
1. **Best Overall**: Which countries have performed best across 2000-2024?
2. **Hosting Effect**: Does hosting the Games improve a country's medal performance?
3. **Concentration**: Has medal distribution become more concentrated among the top nations?
4. **Consistency**: Which countries perform most consistently from one Games to the next?

The data comes from the Wikipedia medal table page for each Games. For example: https://en.wikipedia.org/wiki/2024_Summer_Olympics_medal_table

The final dataset has 598 rows (one row per country per Games, for every country that won at least one medal).

## How to run it
Open a terminal and run these three scripts in order:
  python scraping.py
  python clean.py
  python analysis.py
  

