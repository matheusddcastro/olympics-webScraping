import pandas as pd
import sqlite3
from scraping import olympics, DATABASE

def load_data(conn):
    return pd.read_sql('SELECT * FROM raw_medal_table', conn)

def clean_data(raw_df):
    df = raw_df.copy() # preserves original dataset by creating a copy
    
    # Cleaning country names
    df['country'] = df['country'].str.split('‡').str[0] # removes ‡
    df['country'] = df['country'].str.split('*').str[0] # removes *
    df['country'] = df['country'].str.split('[').str[0] # removes footnotes ([4])
    df['country'] = df['country'].str.strip() # removes space
    
    # Cleaning Rank Column
    df['rank'] = df['rank'].replace('', None)
    df['rank'] = df['rank'].ffill() # Replaces 'None' value with the value from previous line
    df['rank'] = pd.to_numeric(df['rank'], errors='coerce').astype('Int64')
    
    # Cleaning Medal Column
    for column in ['gold', 'silver', 'bronze', 'total']:
        df[column] = df[column].astype(int)
        
    # Add host_city and is_host info(1 = host country, 0 = not host country)
    df['city'] = df['year'].map(lambda y: olympics[y]['city'])
    host_names = df['year'].map(lambda y: olympics[y]['host'])
    df['is_host'] = (df['country'] == host_names).astype(int)
    
    df = df[['year', 'city', 'country', 'rank', 'gold', 'silver', 'bronze', 'total', 'is_host']]
    return df

def check_data(df):
    # Checks if every has exactly one host
    hosts = df[df['is_host'] == 1]
    print("\nHost countries found:")
    print(hosts[['year', 'country']].to_string())
    if len(hosts) != len(olympics):
        print("Error: Some host countries were not found.")
        
    # Check that gold + silver + bronze is always equal to the total    
    wrong_sum = df[df['gold'] + df['silver'] + df['bronze'] != df['total']]
    print(f"\nRows where total amount of medals is wrong: {len(wrong_sum)}")
    
    # Checks how many rows in each Olympics
    print("\nRows per Olympics:")
    print(df.groupby('year').size())

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medals(
            medal_id INTEGER PRIMARY KEY AUTOINCREMENT,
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
    
def save_to_db(df, conn):
    cursor = conn.cursor()
    cursor.execute('DELETE FROM medals') # Running this script again avoids duplicates
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='medals'") # Resets medal_id to 1
    conn.commit()
    
    df.to_sql('medals', conn, if_exists="append", index=False)
    
def main():
    conn = sqlite3.connect(DATABASE)
    
    raw_df = load_data(conn)
    print(f"Loaded {len(raw_df)} rows from the raw_medal table")
    
    clean_df = clean_data(raw_df)
    check_data(clean_df)
    
    create_table(conn)
    save_to_db(clean_df, conn)
    conn.close()
    
    
if __name__ == '__main__':
    main()