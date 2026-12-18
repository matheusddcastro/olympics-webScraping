import requests
import time
from bs4 import BeautifulSoup
import sqlite3

# A dictionary containing the years, cities, host countries, and URLs for the Olympics
olympics = {
    2000: {
        'city': 'Sydney',
        'host': 'Australia',
        'url': 'https://en.wikipedia.org/wiki/2000_Summer_Olympics_medal_table'
    },
    2004: {
        'city': 'Athens',
        'host': 'Greece',
        'url': 'https://en.wikipedia.org/wiki/2004_Summer_Olympics_medal_table'
    },
    2008: {
        'city': 'Beijing',
        'host': 'China',
        'url': 'https://en.wikipedia.org/wiki/2008_Summer_Olympics_medal_table'
        },
    2012: {
        'city': 'London',
        'host': 'Great Britain',
        'url': 'https://en.wikipedia.org/wiki/2012_Summer_Olympics_medal_table'
        },
    2016: {
        'city': 'Rio de Janeiro',
        'host': 'Brazil',
        'url': 'https://en.wikipedia.org/wiki/2016_Summer_Olympics_medal_table'
        },
    2020: {
        'city': 'Tokyo',
        'host': 'Japan',
        'url': 'https://en.wikipedia.org/wiki/2020_Summer_Olympics_medal_table'
        },
    2024: {
        'city': 'Paris',
        'host': 'France',
        'url': 'https://en.wikipedia.org/wiki/2024_Summer_Olympics_medal_table'
        }
}

USER_AGENT = "DataProgramming_Project/1.0 (student project; contact:x25267442@student.ncirl.ie)"
DATABASE = "olympics.db"

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('''
            CREATE TABLE IF NOT EXISTS raw_medal_table(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER,
                city TEXT,
                country TEXT,
                rank INTEGER,
                gold INTEGER,
                silver INTEGER,
                bronze INTEGER,
                total INTEGER,
                is_host INTEGER
            )       
            ''')
    conn.commit()

def fetch_page(url):
    headers = {'User-Agent': USER_AGENT}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status() # Checks the HTTP response status code
    time.sleep(1)
    return response.text

    
def find_medal_table(soup):
    # Find the medal table in the HTML
    for table in soup.find_all('table', class_="wikitable"):
        header_text = table.find('tr').get_text()
        if 'Gold' in header_text and 'Silver' in header_text and 'Bronze' in header_text:
            return table
    return None

def parse_medal_table(html, year):
    soup = BeautifulSoup(html, 'html.parser')
    table = find_medal_table(soup) 
    if table is None:
        print(f"No medal table found for {year}")
        return []
    
    rows = []
    for tr in table.find_all('tr'):
        country_cell = tr.find('th') 
        cells = tr.find_all('td')
        
        if country_cell is None or len(cells) < 4:
            continue
    
        country = country_cell.get_text(' ', strip=True)
        
        if 'Total' in country:
            continue
        
        if len(cells) == 5:
            rank = cells[0].get_text(strip=True)
            medal_cells = cells[1:]
        else:
            rank = None
            medal_cells = cells
            
        rows.append({
            'year': year,
            'rank': rank,
            'country': country,
            'gold': medal_cells[0].get_text(strip=True),
            'silver': medal_cells[1].get_text(strip=True),
            'bronze': medal_cells[2].get_text(strip=True),
            'total': medal_cells[3].get_text(strip=True),
        })
    return rows

def scrape_olympics():
    all_rows = []
    for year, info in olympics.items():
        print(f"Scraping {year} Olympics medal table...")
        html = fetch_page(info['url'])
        rows = parse_medal_table(html, year)

        for row in rows:
            row['city'] = info['city']
            row['is_host'] = 1 if row['country'] == info['host'] else 0
        print(f"Found {len(rows)} for {year}")
        all_rows.extend(rows)
    return all_rows

def save_to_db(rows):
    conn = sqlite3.connect(DATABASE)
    create_table(conn)
    conn.execute('DELETE FROM raw_medal_table') ## Prevents any duplication, if script is ran again
    conn.executemany('''
        INSERT INTO raw_medal_table
            (year, city, country, rank, gold, silver, bronze, total, is_host)
        VALUES
            (:year, :city, :country, :rank, :gold, :silver, :bronze, :total, :is_host)
    ''', rows)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    rows = scrape_olympics()
    save_to_db(rows)