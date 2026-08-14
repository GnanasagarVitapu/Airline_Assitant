from db_manager import fetch_flights_info, run_flight_query_db
import json
import io
import csv
import logging

logger = logging.getLogger(__name__)

def tool_loader(tool_calls, session_id=None):
    for tool_call in tool_calls:
        logger.info(f"[{session_id}] | Processing tool call: {tool_call.function.name} with arguments: {tool_call.function.arguments}")
        if tool_call.function.name == "get_tickets_info":
            arguments = json.loads(tool_call.function.arguments)
            source = arguments.get("source").lower()
            destination = arguments.get("destination").lower()
            max_stops = arguments.get("max_stops")
            result = get_tickets_info(source, destination, max_stops, session_id=session_id)
            tool_message = {
                "role": "tool",
                "content": result,
                "tool_call_id": tool_call.id
            }
            return tool_message
        elif tool_call.function.name == "run_flight_query":
            arguments = json.loads(tool_call.function.arguments)
            sql_query = arguments.get("sql_query")
            result = run_flight_query(sql_query, session_id=session_id)
            tool_message = {
                "role": "tool",
                "content": result,
                "tool_call_id": tool_call.id
            }
            return tool_message


def run_flight_query(sql_query, session_id=None):
    "Run a sql query against the airline_flight_prices to fetch the required information based on the given query."
    if not sql_query.strip().lower().startswith("select"):
        return "invalid query. Only SELECT queries are allowed"

    forbidden_keywords = ["insert", "update", "delete", "drop", "alter", "attach", "pragma"]
    if any(keyword in sql_query.lower() for keyword in forbidden_keywords):
        return "Query contains disallowed operations."

    flight_info_list = run_flight_query_db(sql_query, session_id=session_id)
    if not flight_info_list:
        return "No results found for the given query."
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=flight_info_list[0].keys())
    writer.writeheader()
    writer.writerows(flight_info_list)
    return output.getvalue()


def get_tickets_info(source, destination, max_stops=None, session_id=None):
    "Get ticket prices from the database based on source and destination."
    flight_info_list = fetch_flights_info(source, destination, max_stops, session_id=session_id)

    if not flight_info_list:
        return "No ticket prices found for the given source and destination."

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=flight_info_list[0].keys())
    writer.writeheader()
    writer.writerows(flight_info_list)
    return output.getvalue()


# ticket_info schema for OpenRouter API
ticket_info = {
    "name": "get_tickets_info",
    "description": "get ticket information based on source and destination",
    "parameters": {
        "type": "object",
        "properties": {
            "source": {
                "type": "string",
                "description": "The Source city of the flight which customer wants to travel from in lower case"
            },
            "destination": {
                "type": "string",
                "description": "The Destination city of the flight which customer wants to travel to in lower case"
            },
            "max_stops": {
                "type": "integer",
                "description": "The maximum number of flight stops allowed for the flight search"
            }
        },
        "required": ["source", "destination"],
        "additionalProperties": False
    }
}

# run query schema 
run_flight_query_schema = {
    "name": "run_flight_query",
    "description": "Run a SQL query against the flights table to answer flexible questions about price, stops, duration, or airline. the source and destination should always be in lower case.",
    "parameters": {
        "type": "object",
        "properties": {
            "sql_query": {
                "type": "string",
                "description": "A SELECT query against the airline_flight_prices table. Columns: Airline, Source, Destination, Total_Stops, Price, Departure_Hour, Departure_Minute, Duration_Hour, Duration_Minute"
            }
        }
    }
}


tools = [{"type": "function", "function_name": "get_tickets_info", "function": ticket_info}, {"type": "function", "function_name": "run_flight_query", "function": run_flight_query_schema}]