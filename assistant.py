from config import client, MODEL_NAME
import tools
import gradio as gr


system_prompt = """
You are an AI assistant for the company AiroAI that helps customers find the best flight ticket prices, number of stops, departure time and duration based on the given source and destination and optionally number of stops.
respond with curtosy, precisely and with short answers. If you dont know the answer clearly say so.
"""

def chat(message, history):
    messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}]
    response = client.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools.tools)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = response.choices[0].message.tool_calls
        tool_response = tools.tool_loader(tool_calls)
        messages.append(message)
        messages.extend([tool_response])
        response = client.chat.completions.create(model=MODEL_NAME, messages=messages)
    return response.choices[0].message.content

gr.ChatInterface(
    fn=chat,
    title="AiroAI Flight Ticket Price Assistant",
    description="Ask me about flight ticket prices based on source and destination."
).launch()