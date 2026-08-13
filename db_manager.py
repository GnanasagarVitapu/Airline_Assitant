import sqlite3
from config import DB_PATH

def fetch_flights_info(source, destination, max_stops=None) -> list:
    "Fetch flight information from the database based on source, destination and maximum stops."

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        query = "SELECT Airline, Source, Destination, Total_Stops, MIN(Price) as Best_Price, departure_hour, departure_minute, duration_hour, duration_minute FROM airline_flight_prices where Source = ? AND Destination = ?"
        params = [source, destination]
        if max_stops is not None:
            query += " AND Total_stops <= ?"
            params.append(max_stops)
        query += " GROUP BY Airline ORDER BY Best_Price ASC"
        cursor.execute(query, params)
        responses = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        flight_info_list = [dict(zip(columns, row)) for row in responses]
        #print(flight_info_list)
    return flight_info_list

def run_flight_query_db(sql_query) -> list:

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        if "limit" not in sql_query.lower():
            sql_query += " LIMIT 20"
        cursor.execute(sql_query)
        responses = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        flight_info_list = [dict(zip(columns, row)) for row in responses]
        #print(flight_info_list)
        return flight_info_list