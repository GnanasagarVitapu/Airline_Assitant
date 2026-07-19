import sqlite3
from config import DB_PATH

def fetch_flight_prices(source, destination) -> list:
    "Fetch flight prices from the database based on source and destination."

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        query = "SELECT Airline, Price FROM airline_flight_prices where Source = ? AND Destination = ?"
        cursor.execute(query, (source, destination))
        return cursor.fetchall()