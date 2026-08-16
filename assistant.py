from config import client, MODEL_NAME
import tools
import logging
import gradio as gr

logger = logging.getLogger(__name__)


system_prompt = """
You are an AI assistant for the company AiroAI that helps customers find the best flight ticket prices, number of stops, departure time and duration based on the given source and destination and optionally number of stops.
respond with curtosy, precisely and with short answers. If you dont know the answer clearly say so.
"""

def chat(message, history, request: gr.Request):

    session_id = request.session_hash

    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}]
    logger.info(f"[{session_id}] | messages is set for the chat completions API call")
    logger.info(f"[{session_id}] | Calling the chat completions API with system, history and user message - {message} and tools - {[tool["function"]["name"] for tool in tools.tools]}")
    response = client.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools.tools)
    logger.debug(f"[{session_id}] | Response from chat completions API: %s", response)
    while response.choices[0].finish_reason == "tool_calls":
        logger.info(f"[{session_id}] | Tool calls detected in the response. Processing tool calls")
        message = response.choices[0].message
        tool_calls = response.choices[0].message.tool_calls
        logger.debug(f"[{session_id}] | Tool calls from response: %s", tool_calls)
        tool_response = tools.tool_loader(tool_calls, session_id=session_id)
        logger.info(f"[{session_id}] | Tool response: %s", tool_response)
        messages.append(message)
        messages.extend([tool_response])
        logger.info(f"[{session_id}] | Calling the chat completions API again along with the tool response")
        response = client.chat.completions.create(model=MODEL_NAME, messages=messages)
    logger.info(f"[{session_id}] | Final response content from chat completions API: %s", response.choices[0].message.content)
    return response.choices[0].message.content

gr.ChatInterface(
    fn=chat,
    title="AiroAI Flight Ticket Price Assistant",
    description="Ask me about flight ticket prices based on source and destination."
).launch()