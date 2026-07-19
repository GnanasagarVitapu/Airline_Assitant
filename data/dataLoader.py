import pandas as pd
import openpyxl
import sqlite3

# Read the Excel file into a DataFrame
df = pd.read_excel('flight-price.xlsx')
print(df.head())

# Create a compact DataFrame with only the relevant columns
compact_df = df[['Airline', 'Source', 'Destination', 'Price']]
compact_df['Airline'] = compact_df['Airline'].str.lower()
compact_df['Source'] = compact_df['Source'].str.lower().replace('banglore', 'bangalore')
compact_df['Destination'] = compact_df['Destination'].str.lower().replace('banglore', 'bangalore')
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