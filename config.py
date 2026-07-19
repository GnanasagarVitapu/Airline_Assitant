import os
from dotenv import load_dotenv
import logging
from openai import OpenAI


load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_API_BASE_URL")
DB_PATH = os.getenv("DB_PATH")
MODEL_NAME = os.getenv("MODEL_NAME")


logging.basicConfig(level=logging.INFO)
logging.info("Initializing OpenAI client...")

if BASE_URL is None or API_KEY is None:
    logging.error("API key or Base URL is not set. Please check your .env file.")
    raise ValueError("API key or Base URL is not set. Please check your .env file.")

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)