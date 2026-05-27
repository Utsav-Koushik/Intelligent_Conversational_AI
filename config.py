# Configuration file for environment variables

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get OpenAI API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Validate API key
if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
    print("Warning: OpenAI API key not configured. Please set OPENAI_API_KEY in your .env file.")
    OPENAI_API_KEY = None

# Set the API key in environment if valid
if OPENAI_API_KEY:
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

# Other API keys
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
NEWS_API_KEY = "e5cb779b2e8f4b89a93e1b4d653e4437"

# Application settings
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "150"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
