from textblob import TextBlob
from deep_translator import GoogleTranslator
from openai import OpenAI
import os
import re
import logging
from datetime import datetime
from dotenv import load_dotenv
import requests
import json
from newsapi import NewsApiClient
from config import OPENAI_API_KEY, NEWS_API_KEY, WEATHER_API_KEY, MAX_TOKENS, TEMPERATURE
from utils import database_manager as db

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# Initialize News API
newsapi = NewsApiClient(api_key=NEWS_API_KEY)

# Conversation memory limit
MAX_HISTORY = 10  # Keep last 10 messages

# User profile for personalization (simple dict for demo; use database for production)
user_profile = {
    "preferences": {},
    "interaction_count": 0,
    "last_interaction": None,
    "mood_history": []
}

def get_mood_trend() -> str:
    """
    Analyze the user's mood trend from recent interactions.
    """
    if not user_profile["mood_history"]:
        return "neutral"

    recent_moods = [entry["sentiment"] for entry in user_profile["mood_history"][-5:]]  # Last 5 entries
    positive_count = recent_moods.count("positive")
    negative_count = recent_moods.count("negative")
    neutral_count = recent_moods.count("neutral")

    if positive_count > negative_count and positive_count > neutral_count:
        return "positive"
    elif negative_count > positive_count and negative_count > neutral_count:
        return "negative"
    else:
        return "neutral"

# Enhanced fallback responses for common questions
FALLBACK_RESPONSES = {
    "greeting": [
        "Hello! I'm your AI assistant. How can I help you today?",
        "Hi there! What would you like to know?",
        "Greetings! I'm here to assist you with any questions."
    ],
    "help": [
        "I can help you with various tasks like answering questions, analyzing sentiment, translating text, and more. What would you like to do?",
        "I'm here to assist! You can ask me questions, get sentiment analysis, translations, or just have a conversation.",
        "I can provide information, analyze text sentiment, translate languages, and answer general questions. What do you need?"
    ],
    "capabilities": [
        "I can answer questions, analyze sentiment of text, translate between languages, provide real-time weather updates, tell you the time, and have natural conversations.",
        "My capabilities include: answering questions, sentiment analysis, language translation, weather information, time updates, and general conversation.",
        "I can help with information lookup, text analysis, translations, weather data, and provide helpful responses to your queries."
    ],
    "weather": [
        "I don't have access to real-time weather data, but you can check weather websites or apps for current conditions.",
        "I can't provide live weather updates, but I'd recommend checking a weather service for the most accurate information.",
        "Weather information isn't available through me, but you can easily find current weather online or through weather apps."
    ],
    "joke": [
        "Why don't scientists trust atoms? Because they make up everything!",
        "What do you call a bear with no teeth? A gummy bear!",
        "Why did the scarecrow win an award? He was outstanding in his field!"
    ],
    "default": [
        "That's an interesting question! Let me think about that...",
        "I understand you're asking something important. Could you provide more context?",
        "That's a thoughtful question. While I may not have a perfect answer, I'm here to help however I can."
    ]
}

def analyze_sentiment(text: str) -> str:
    """
    Analyze the sentiment of the text and return a sentiment description.
    """
    try:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        if polarity > 0.1:
            return "positive"
        elif polarity < -0.1:
            return "negative"
        else:
            return "neutral"
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        return "unable to determine"

def translate_text(text: str, dest_language: str) -> str:
    """
    Translate text to the destination language.
    """
    try:
        translation = GoogleTranslator(target=dest_language).translate(text)
        return translation
    except Exception as e:
        logger.error(f"Error translating text: {e}")
        return "Sorry, I couldn't translate that text."

def get_weather(city: str) -> str:
    """
    Get real-time weather data for a city using WeatherAPI.
    """
    api_key = os.getenv("WEATHER_API_KEY")
    if not api_key:
        return "Weather API key not configured. Please set WEATHER_API_KEY in your .env file."
    try:
        url = f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            temp = data['current']['temp_c']
            desc = data['current']['condition']['text']
            humidity = data['current']['humidity']
            wind_speed = data['current']['wind_kph']
            return f"The weather in {city} is {desc} with temperature {temp}°C, humidity {humidity}%, and wind speed {wind_speed} km/h."
        else:
            return f"Could not fetch weather data for {city}. Please check the city name."
    except Exception as e:
        logger.error(f"Error fetching weather: {e}")
        return "Sorry, I couldn't fetch the weather data."

def get_fallback_response(user_input: str) -> str:
    """
    Provide intelligent fallback responses when OpenAI API is unavailable.
    """
    user_input_lower = user_input.lower()
    
    # Check for specific patterns
    if any(word in user_input_lower for word in ['hello', 'hi', 'hey', 'greetings']):
        import random
        return random.choice(FALLBACK_RESPONSES["greeting"])
    
    if any(word in user_input_lower for word in ['help', 'assist', 'support']):
        import random
        return random.choice(FALLBACK_RESPONSES["help"])
    
    if any(word in user_input_lower for word in ['what can you do', 'capabilities', 'features', 'abilities']):
        import random
        return random.choice(FALLBACK_RESPONSES["capabilities"])
    
    if any(word in user_input_lower for word in ['weather', 'temperature', 'forecast']):
        import random
        return random.choice(FALLBACK_RESPONSES["weather"])
    
    if any(word in user_input_lower for word in ['joke', 'funny', 'laugh', 'humor']):
        import random
        return random.choice(FALLBACK_RESPONSES["joke"])
    
    if any(word in user_input_lower for word in ['name', 'who are you', 'what are you']):
        return "I'm your intelligent conversational AI assistant, designed to help you with various tasks and answer your questions."
    
    if any(word in user_input_lower for word in ['time', 'clock', 'hour']):
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}."
    
    if any(word in user_input_lower for word in ['date', 'today', 'day']):
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."
    
    if any(word in user_input_lower for word in ['thank', 'thanks', 'appreciate']):
        return "You're very welcome! I'm happy to help anytime."

    if any(word in user_input_lower for word in ['how are you', 'how do you feel']):
        return "I'm functioning perfectly! As an AI, I don't have feelings, but I'm always ready to assist you."

    if user_input_lower.startswith('what is'):
        query = user_input_lower.replace('what is', '').strip()
        if 'computer' in query:
            return "A computer is an electronic device that processes data and performs calculations. It can store, retrieve, and process information using hardware and software."
        elif 'ai' in query or 'artificial intelligence' in query:
            return "Artificial Intelligence (AI) is the simulation of human intelligence in machines that are programmed to think and learn like humans."
        elif 'internet' in query:
            return "The Internet is a global network of interconnected computers that communicate using standardized protocols."
        elif 'software' in query:
            return "Software is a collection of programs, data, and instructions that tell a computer how to perform specific tasks."
        elif 'hardware' in query:
            return "Hardware refers to the physical components of a computer system, such as the CPU, memory, storage devices, and input/output devices."
        else:
            return f"A {query} is a fundamental concept in computing and technology. Could you provide more details about what aspect you're interested in?"
    
    # Default response for unmatched queries
    import random
    return random.choice(FALLBACK_RESPONSES["default"])

import math

def add_reminder(reminder_text: str) -> str:
    db.add_reminder('default', reminder_text)
    return f"Reminder added: {reminder_text}"

def list_reminders() -> str:
    rems = db.get_reminders('default')
    if not rems:
        return "You have no reminders."
    return "Your reminders are:\n" + "\n".join(f"- {r}" for r in rems)

def clear_reminders() -> str:
    db.clear_reminders('default')
    return "All reminders have been cleared."

def calculate_expression(expression: str) -> str:
    try:
        # Only allow safe characters
        if not re.match(r'^[0-9+\-*/(). ]+$', expression):
            return "Sorry, I can only calculate simple math expressions."
        result = eval(expression, {"__builtins__": None}, {})
        return f"The result of {expression} is {result}."
    except Exception as e:
        logger.error(f"Error calculating expression: {e}")
        return "Sorry, I couldn't calculate that expression."

def get_news_headlines() -> str:
    if not NEWS_API_KEY:
        return "News API key not configured. Please set NEWS_API_KEY in your .env file."
    try:
        # Use requests directly to avoid attribute error on newsapi.api_key
        url = f"https://newsapi.org/v2/top-headlines?language=en&pageSize=5&apiKey={NEWS_API_KEY}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            articles = data.get('articles', [])
            if not articles:
                return "Sorry, I couldn't find any news headlines right now."
            headlines = [f"{i+1}. {article['title']}" for i, article in enumerate(articles)]
            return "Here are the top news headlines:\n" + "\n".join(headlines)
        else:
            return f"Could not fetch news headlines. Status code: {response.status_code}"
    except Exception as e:
        logger.error(f"Error fetching news: {e}")
        return "Sorry, I couldn't fetch the news."

def generate_response(user_input: str) -> dict:
    """
    Generate a response or execute a command based on user input.
    Returns a dict with 'response' and 'explanation' for explainable AI.
    """
    explanation = ""
    if not user_input or not user_input.strip():
        return {"response": "I didn't receive any input. Please try again.", "explanation": "No input was provided by the user."}

    user_input = user_input.strip()
    user_input_lower = user_input.lower()

    # Update user profile for personalization
    user_profile["interaction_count"] += 1
    user_profile["last_interaction"] = datetime.now()

    # Analyze user mood based on sentiment
    user_sentiment = analyze_sentiment(user_input)
    user_profile["mood_history"].append({"timestamp": datetime.now(), "sentiment": user_sentiment})
    if len(user_profile["mood_history"]) > 10:  # Keep last 10 mood entries
        user_profile["mood_history"].pop(0)

    # Add to conversation history
    db.add_chat_message('default', 'user', user_input)

    # Enhanced system commands with full access
    if "open" in user_input_lower:
        if "chrome" in user_input_lower or "google chrome" in user_input_lower:
            try:
                os.system("start chrome")
                explanation = "Executed system command to open Chrome browser."
                return {"response": "Opening Chrome browser for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening Chrome: {e}")
                explanation = "Failed to execute system command to open Chrome."
                return {"response": "I couldn't open Chrome. Please try opening it manually.", "explanation": explanation}
        elif "youtube" in user_input_lower:
            try:
                os.system("start https://www.youtube.com")
                explanation = "Opened YouTube in default browser."
                return {"response": "Opening YouTube for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening YouTube: {e}")
                explanation = "Failed to open YouTube."
                return {"response": "I couldn't open YouTube. Please try opening it manually.", "explanation": explanation}
        elif "notepad" in user_input_lower or "editor" in user_input_lower:
            try:
                os.system("start notepad")
                explanation = "Opened Notepad text editor."
                return {"response": "Opening Notepad for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening Notepad: {e}")
                return {"response": "I couldn't open Notepad.", "explanation": "Failed to execute system command."}
        elif "calculator" in user_input_lower or "calc" in user_input_lower:
            try:
                os.system("start calc")
                explanation = "Opened Windows Calculator."
                return {"response": "Opening Calculator for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening Calculator: {e}")
                return {"response": "I couldn't open Calculator.", "explanation": "Failed to execute system command."}
        elif "file explorer" in user_input_lower or "explorer" in user_input_lower:
            try:
                os.system("start explorer")
                explanation = "Opened File Explorer."
                return {"response": "Opening File Explorer for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening File Explorer: {e}")
                return {"response": "I couldn't open File Explorer.", "explanation": "Failed to execute system command."}
        elif "command prompt" in user_input_lower or "cmd" in user_input_lower:
            try:
                os.system("start cmd")
                explanation = "Opened Command Prompt."
                return {"response": "Opening Command Prompt for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening Command Prompt: {e}")
                return {"response": "I couldn't open Command Prompt.", "explanation": "Failed to execute system command."}
        elif "control panel" in user_input_lower:
            try:
                os.system("start control")
                explanation = "Opened Control Panel."
                return {"response": "Opening Control Panel for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening Control Panel: {e}")
                return {"response": "I couldn't open Control Panel.", "explanation": "Failed to execute system command."}
        elif "settings" in user_input_lower:
            try:
                os.system("start ms-settings:")
                explanation = "Opened Windows Settings."
                return {"response": "Opening Windows Settings for you.", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error opening Settings: {e}")
                return {"response": "I couldn't open Windows Settings.", "explanation": "Failed to execute system command."}
        else:
            explanation = "Open command not recognized."
            return {"response": "I can help you open: Chrome, YouTube, Notepad, Calculator, File Explorer, Command Prompt, Control Panel, or Settings. What would you like to open?", "explanation": explanation}

    # System control commands
    if "shutdown" in user_input_lower or "shut down" in user_input_lower:
        try:
            os.system("shutdown /s /t 30")
            explanation = "Initiated system shutdown in 30 seconds."
            return {"response": "System will shut down in 30 seconds. Use 'shutdown /a' in Command Prompt to cancel.", "explanation": explanation}
        except Exception as e:
            logger.error(f"Error executing shutdown: {e}")
            return {"response": "I couldn't initiate shutdown.", "explanation": "Failed to execute system command."}

    if "restart" in user_input_lower or "reboot" in user_input_lower:
        try:
            os.system("shutdown /r /t 30")
            explanation = "Initiated system restart in 30 seconds."
            return {"response": "System will restart in 30 seconds. Use 'shutdown /a' in Command Prompt to cancel.", "explanation": explanation}
        except Exception as e:
            logger.error(f"Error executing restart: {e}")
            return {"response": "I couldn't initiate restart.", "explanation": "Failed to execute system command."}

    if "lock" in user_input_lower or "lock screen" in user_input_lower:
        try:
            os.system("rundll32.exe user32.dll,LockWorkStation")
            explanation = "Locked the workstation."
            return {"response": "Locking your screen now.", "explanation": explanation}
        except Exception as e:
            logger.error(f"Error locking screen: {e}")
            return {"response": "I couldn't lock the screen.", "explanation": "Failed to execute system command."}

    if "task manager" in user_input_lower:
        try:
            os.system("start taskmgr")
            explanation = "Opened Task Manager."
            return {"response": "Opening Task Manager for you.", "explanation": explanation}
        except Exception as e:
            logger.error(f"Error opening Task Manager: {e}")
            return {"response": "I couldn't open Task Manager.", "explanation": "Failed to execute system command."}

    # File system commands
    if "create folder" in user_input_lower or "make directory" in user_input_lower:
        match = re.search(r'create folder (.+)', user_input_lower) or re.search(r'make directory (.+)', user_input_lower)
        if match:
            folder_name = match.group(1).strip()
            try:
                os.makedirs(folder_name, exist_ok=True)
                explanation = f"Created directory: {folder_name}"
                return {"response": f"Created folder: {folder_name}", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error creating folder: {e}")
                return {"response": f"I couldn't create the folder: {folder_name}", "explanation": "Failed to create directory."}

    if "delete file" in user_input_lower or "remove file" in user_input_lower:
        match = re.search(r'delete file (.+)', user_input_lower) or re.search(r'remove file (.+)', user_input_lower)
        if match:
            file_path = match.group(1).strip()
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    explanation = f"Deleted file: {file_path}"
                    return {"response": f"Deleted file: {file_path}", "explanation": explanation}
                else:
                    return {"response": f"File not found: {file_path}", "explanation": "File does not exist."}
            except Exception as e:
                logger.error(f"Error deleting file: {e}")
                return {"response": f"I couldn't delete the file: {file_path}", "explanation": "Failed to delete file."}

    # Network commands
    if "ipconfig" in user_input_lower or "network info" in user_input_lower:
        try:
            result = os.popen("ipconfig").read()
            explanation = "Retrieved network configuration information."
            return {"response": f"Network Information:\n{result}", "explanation": explanation}
        except Exception as e:
            logger.error(f"Error getting network info: {e}")
            return {"response": "I couldn't retrieve network information.", "explanation": "Failed to execute network command."}

    if "ping" in user_input_lower:
        match = re.search(r'ping (.+)', user_input_lower)
        if match:
            host = match.group(1).strip()
            try:
                result = os.popen(f"ping {host}").read()
                explanation = f"Pinged host: {host}"
                return {"response": f"Ping results for {host}:\n{result}", "explanation": explanation}
            except Exception as e:
                logger.error(f"Error pinging host: {e}")
                return {"response": f"I couldn't ping {host}.", "explanation": "Failed to execute ping command."}

    if any(word in user_input_lower for word in ['stop', 'exit', 'quit', 'bye', 'goodbye']):
        explanation = "User requested to stop the assistant."
        return {"response": "Thank you for using the assistant. Have a great day!", "explanation": explanation}

    if "sentiment" in user_input_lower:
        sentiment = analyze_sentiment(user_input)
        explanation = f"Analyzed sentiment of the input text as {sentiment}."
        return {"response": f"Based on my analysis, the sentiment of your message appears to be {sentiment}.", "explanation": explanation}

    if "reminder" in user_input_lower:
        if any(word in user_input_lower for word in ['add', 'set', 'create']):
            reminder_text = user_input_lower.split("reminder",1)[-1].strip()
            if reminder_text:
                response = add_reminder(reminder_text)
                explanation = "Added a new reminder."
                return {"response": response, "explanation": explanation}
            else:
                explanation = "No reminder text provided."
                return {"response": "Please specify the reminder text.", "explanation": explanation}
        elif any(word in user_input_lower for word in ['list', 'show', 'what']):
            response = list_reminders()
            explanation = "Listed all reminders."
            return {"response": response, "explanation": explanation}
        elif any(word in user_input_lower for word in ['clear', 'delete', 'remove']):
            response = clear_reminders()
            explanation = "Cleared all reminders."
            return {"response": response, "explanation": explanation}

    if "calculate" in user_input_lower:
        # Extract math expression
        match = re.search(r'calculate (.+)', user_input_lower)
        if match:
            expression = match.group(1).strip()
            response = calculate_expression(expression)
            explanation = "Performed math calculation on the expression."
            return {"response": response, "explanation": explanation}

    if "news" in user_input_lower:
        response = get_news_headlines()
        explanation = "Fetched latest news headlines."
        return {"response": response, "explanation": explanation}

    if "translate" in user_input_lower:
        # Enhanced translation with better pattern matching
        patterns = [
            r'translate (.+) into (\w+)',
            r'translate (.+) to (\w+)',
            r'convert (.+) to (\w+) language',
            r'how do you say (.+) in (\w+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input_lower)
            if match:
                text_to_translate = match.group(1).strip()
                target_language = match.group(2).strip()
                translation = translate_text(text_to_translate, target_language)
                explanation = f"Translated text to {target_language}."
                return {"response": f"'{text_to_translate}' in {target_language} is: {translation}", "explanation": explanation}
        
        explanation = "Translation request missing text or target language."
        return {"response": "Please specify the text and target language. For example: 'translate hello into Spanish'", "explanation": explanation}

    if "weather" in user_input_lower:
        match = re.search(r'weather(?: in)? (\w+)', user_input_lower)
        if match:
            city = match.group(1)
            response = get_weather(city)
            explanation = f"Fetched weather data for {city}."
            return {"response": response, "explanation": explanation}
        else:
            explanation = "Weather request missing city name."
            return {"response": "Please specify a city, e.g., 'weather in London'", "explanation": explanation}

    # Try OpenAI API first for natural responses with conversation history and personalization
    if openai_client:
        try:
            # Enhanced system prompt with personalization
            system_prompt = f"You are a helpful, friendly, and intelligent conversational AI assistant with memory of previous interactions. This user has interacted {user_profile['interaction_count']} times. Their recent mood trend shows mostly {get_mood_trend()} sentiment. Adapt your responses accordingly - be more encouraging if they're feeling down, more energetic if they're positive. Provide concise, accurate, and helpful responses. Remember context from the conversation."

            # Prepare messages with conversation history from DB
            history = db.get_chat_history('default', limit=MAX_HISTORY)
            history_messages = [{"role": msg["role"], "content": msg["content"]} for msg in history]

            messages = [
                {"role": "system", "content": system_prompt}
            ] + history_messages

            response = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
            )
            answer = response.choices[0].message.content.strip()
            # Add AI response to history DB
            db.add_chat_message('default', 'assistant', answer)
            explanation = "Generated personalized response using OpenAI GPT-3.5-turbo model with conversation context and user profile."
            return {"response": answer, "explanation": explanation}
        except Exception as e:
            error_str = str(e).lower()
            if "incorrect api key" in error_str or "authentication" in error_str or "invalid" in error_str:
                logger.error("OpenAI API key is invalid")
                explanation = "OpenAI API key invalid, used fallback response."
                fallback = get_fallback_response(user_input)
                db.add_chat_message('default', 'assistant', fallback)
                return {"response": fallback, "explanation": explanation}
            elif "rate limit" in error_str or "quota" in error_str:
                logger.warning("OpenAI rate limit exceeded")
                explanation = "OpenAI rate limit exceeded, used fallback response."
                fallback = get_fallback_response(user_input)
                db.add_chat_message('default', 'assistant', fallback)
                return {"response": "I'm experiencing high demand right now. " + fallback, "explanation": explanation}
            else:
                logger.error(f"OpenAI API error: {e}")
                explanation = "OpenAI API error, used fallback response."
                fallback = get_fallback_response(user_input)
                db.add_chat_message('default', 'assistant', fallback)
                return {"response": fallback, "explanation": explanation}
    else:
        # Use enhanced fallback responses when OpenAI is not configured
        logger.info("Using fallback responses (OpenAI API key not configured)")
        explanation = "OpenAI API key not configured, used fallback response."
        fallback = get_fallback_response(user_input)
        db.add_chat_message('default', 'assistant', fallback)
        return {"response": fallback, "explanation": explanation}
