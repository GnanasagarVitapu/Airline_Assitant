import pandas as pd
import openpyxl
import sqlite3
import re

# function to format the duration column
def format_duration(duration):
    h_match = re.search(r'(\d+)h', duration)
    m_match = re.search(r'(\d+)m', duration)
    hours = int(h_match.group(1)) if h_match else 0
    minutes = int(m_match.group(1)) if m_match else 0
    return hours, minutes

# Read the Excel file into a DataFrame
df = pd.read_excel('flight-price.xlsx')
print(df.head())

# Create a compact DataFrame with only the relevant columns
compact_df = df[['Airline', 'Source', 'Destination', 'Total_Stops', 'Price']]
compact_df['Airline'] = compact_df['Airline'].str.lower()
compact_df['Source'] = compact_df['Source'].str.lower().replace('banglore', 'bangalore')
compact_df['Destination'] = compact_df['Destination'].str.lower().replace('banglore', 'bangalore')
compact_df['departure_hour'] = pd.to_datetime(df['Dep_Time'], format='%H:%M').dt.hour
compact_df['departure_minute'] = pd.to_datetime(df['Dep_Time'], format='%H:%M').dt.minute
compact_df[['duration_hour', 'duration_minute']] = df['Duration'].apply(lambda x: pd.Series(format_duration(x)))
compact_df['Total_Stops'] = df['Total_Stops'].replace({'non-stop': 0, '1 stop': 1, '2 stops': 2, '3 stops': 3, '4 stops': 4})
print(compact_df.head())

# load the compact dataframe to sqlite database
con = sqlite3.connect("airline_flight_prices.db")
compact_df.to_sql("airline_flight_prices", con, if_exists="replace", index=False)
con.close()

# Read the data back from the SQLite database to verify
with sqlite3.connect("airline_flight_prices.db") as con:
    cur = con.cursor()
    res = cur.execute("SELECT * FROM airline_flight_prices LIMIT 5")
    print(res.fetchall())