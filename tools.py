from db_manager import fetch_flight_prices, fetch_unique_source_destination
import json
from config import client, MODEL_NAME

def tool_loader(tool_calls):
    for tool_call in tool_calls:
        if tool_call.function.name == "get_ticket_prices":
            arguments = json.loads(tool_call.function.arguments)
            source = arguments.get("source").lower()
            destination = arguments.get("destination").lower()
            result = get_ticket_prices(source, destination)
            tool_message = {
                "role": "tool",
                "content": result,
                "tool_call_id": tool_call.id
            }
            return tool_message

def get_ticket_prices(source, destination):
    "Get ticket prices from the database based on source and destination."
    flight_prices = fetch_flight_prices(source, destination)

    if not flight_prices:
        return "No ticket prices found for the given source and destination."
    
    formatted_prices = "\n".join([f"Airline: {row[0]} | Price: {row[1]}" for row in flight_prices])
    return formatted_prices


# ticket_prices schema for OpenRouter API
ticket_prices = {
    "name": "get_ticket_prices",
    "description": "get ticket prices based on source and destination",
    "parameters": {
        "type": "object",
        "properties": {
            "source": {
                "type": "string",
                "description": "The Source city of the flight"
            },
            "destination": {
                "type": "string",
                "description": "The Destination city of the flight"
            }
        },
        "required": ["source", "destination"],
        "additionalProperties": False
    }
}


tools = [{"type": "function", "function": ticket_prices}]