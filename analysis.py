import pandas as pd
import sqlite3
from scraping import DATABASE
import matplotlib
import matplotlib.pyplot as plt


RUSSIA_NAMES = {
    'ROC': 'Russia',
    'Individual Neutral Athletes': 'Russia'
}

# Reads the whole medal table
def load_medals():
    conn = sqlite3.connect(DATABASE)
    df = pd.read_sql('SELECT * FROM medals', conn)
    conn.close()
    df['country'] = df['country'].replace(RUSSIA_NAMES)
    return df

def structure(df):
    print("Structure of the medals table:")
    
    print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
    
    print('\nFirst 5 rows:')
    print(df.head(5).to_string())
    
def rows_per_game(df):
    print("Countries with at least one medal, per Games")
    
    count = df.groupby(['year', 'city']).size()
    print(count)

def medals_per_year(df):
    print("Medals awarded per Olympics:")
    
    totals = df.groupby('year')[['gold', 'silver', 'bronze', 'total']].sum()
    print(totals)
    
## Teams such as  Refugee Olympic Team, Independent Olympic Athletes
def check_odd_teams(df):
    print("Special Teams")
    
    special_teams = ['Refugee Olympic Team', 'Independent Olympic Athletes']
    
    special = df[df['country'].isin(special_teams)]
    print('Special teams Information')
    print(special[['year', 'country', 'rank', 'gold', 'silver', 'bronze', 'total']].to_string())
    
def check_quality(df):
    print("\nData Quality Checks:")
    print(df.dtypes)
    print("Missing values:")
    print(df.isnull().sum())
    print("Hosts per game: ")
    print(df.groupby('year')['is_host'].sum())
    

## Research Questions
# Q1: Which countries have performed the best overall?
def best_overall(df):
    print("\nQ1: Best countries overall (2000-2024):")
    
    by_country = df.groupby('country')[['gold', 'silver', 'bronze', 'total']].sum()
    
    # Ranking countries by the total medals and by their gold medals in descending order
    # Creates a new column 'total_rank' and 'gold_rank'
    by_country['total_rank'] = by_country['total'].rank(ascending=False, method='min').astype(int)
    by_country['gold_rank'] = by_country['gold'].rank(ascending=False, method='min').astype(int)
    
    # Returns the top 10 countries in total medals in 
    top_10 = by_country.sort_values('total', ascending=False).head(10)
    print('\nThe top 10 countries by total medals:')
    print(top_10)
    
    # Checks which countries part of the 10 differ in rank in total medals vs gold medals
    different_rank = top_10[top_10['total_rank'] != top_10['gold_rank']]
    print('\nTop 10 countries whose total rank differs from their gold rank:')
    print(different_rank[['gold', 'gold_rank', 'total', 'total_rank']])
    
    return top_10

# Q2: Does hosting the Olympics impact a country's performace?
def host_effect(df):
    print('\nMedals at home vs Medals in other countries:')
    
    hosts = df[df['is_host'] == 1]
    
    results = []
    for index, row in hosts.iterrows():
        country = row['country']
        host_year = row['year']

        other_games = df[(df['country'] == country) & (df['year'] != host_year)]
        average_away = other_games['total'].mean() # average number of medals won at 'away' games

        change = (row['total'] - average_away) / average_away * 100

        results.append({
            'year': host_year,
            'country': country,
            'home_total': row['total'],
            'average_away': round(average_away, 1),
            'change%': round(change, 1)
        })

    results = pd.DataFrame(results)
    print(results.to_string())
    print(f"\nPerformance of countries hosting vs not hosting, its average change: {results['change%'].mean():.1f}%")

    return results

# Q3: Has Olympic Medal distribution become more concentrated? 
def concentration(df):
    print('\n Share of all medals won by the top 10 countries:')
    
    results = []
    for year in sorted(df['year'].unique()):
        games = df[df['year'] == year]

        all_medals = games['total'].sum()
        # Returns the 10 biggest totals that year
        top10_medals = games['total'].nlargest(10).sum()

        results.append({
            'year': year,
            'countries_with_medal': len(games),
            'top10_share%': round(top10_medals / all_medals * 100, 1)
        })

    results = pd.DataFrame(results)
    print(results.to_string())

    return results

# Q4: Which countries are the most consistent?
def consistency(df):
    print("\nMost consistent countries across all 7 Games:")
    
    appearances = df['country'].value_counts() # counts how many times each country appears 
    every_game = appearances[appearances == 7].index # only keeps countries with 7 appearances
    regular = df[df['country'].isin(every_game)] # filters the original DataFrame so it contains only countries with medal results across all 7 Games.
    
    cv_data = regular.groupby('country')['total'].agg(['mean', 'std'])
    cv_data['cv'] = cv_data['std'] / cv_data['mean']
    cv_data = cv_data.round(2)
    
    print(f"Countries with medals at all 7 games: {len(every_game)}")
    
    print("\nMost consistent countries (lowest CV):")
    print(cv_data.sort_values('cv').head(10))
    
    print("\nLeast consistent countries (highest CV):")
    print(cv_data.sort_values('cv', ascending=False).head(10))
    
    return cv_data
    
    
## Charts
def chart_best_overall(top10):
    plt.figure(figsize=(9, 5)) # Chart will be 9 inches wide, 5 inches tall
    plt.bar(top10.index, top10['total'], color='blue')
    
    plt.title("Top 10 countries by total medals in the Summer Olympics 2000-2024")
    plt.xlabel('Country')
    plt.ylabel('Total Medals')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()
    
def chart_concentration(results):
    plt.figure(figsize=(9, 5))
    plt.plot(results['year'], results['top10_share%'], color='blue', linewidth=2)
    
    plt.title("Share of all medals won by the top 10 countries")
    plt.xlabel('Olympic Year')
    plt.ylabel('Share of medals (%)')
    plt.ylim(0, 100)
    
    plt.tight_layout()
    plt.show()
    
def main():
    df = load_medals()
    
    structure(df)
    check_quality(df)
    rows_per_game(df)
    medals_per_year(df)
    check_odd_teams(df)
    
    ## Questions
    top10 = best_overall(df)
    host_effect(df)
    results = concentration(df)
    consistency(df)
    
    chart_best_overall(top10)
    chart_concentration(results)
    
if __name__ == '__main__':
    main()