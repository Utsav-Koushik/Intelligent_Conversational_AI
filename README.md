# Intelligent Conversational AI Assistant

## Overview
This is an intelligent conversational AI assistant that can answer questions, analyze sentiment, translate languages, and provide helpful responses through both CLI and web interfaces.

## Features
- **Natural Language Processing**: Advanced AI responses using OpenAI GPT
- **Sentiment Analysis**: Analyze emotional tone of text
- **Language Translation**: Translate between multiple languages
- **Explainable AI**: Provides explanations for responses to enhance transparency
- **Reminders**: Set, list, and clear reminders
- **Math Calculations**: Perform simple mathematical calculations
- **News Fetching**: Get latest news headlines
- **Web Interface**: Chat via browser at `http://localhost:5000`
- **CLI Interface**: Command-line interaction with explanations
- **Voice Commands**: Basic voice command support
- **Security**: Built-in security checks and authentication

## Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys
1. Copy the `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_actual_openai_api_key_here
   ```

### 3. Run the Application

#### Option A: Web Interface (Production Ready)
```bash
python main.py
```
Then visit `http://localhost:5000` in your browser

#### Option B: Development Mode
For development with debug mode:
```bash
export FLASK_ENV=development
python main.py
```

## Usage

### Web Interface
1. Visit `http://localhost:5000`
2. Login with password: `voiceassistant123`
3. Complete privacy check
4. Choose "chat" mode
5. Start asking questions!

### CLI Interface
Simply speak or type your questions, and the AI will respond.

## Common Issues and Solutions

### AI Not Responding to Questions
- **Missing API Key**: Ensure your `.env` file has a valid `OPENAI_API_KEY`
- **Network Issues**: Check your internet connection
- **Rate Limits**: The system will automatically use fallback responses if OpenAI limits are exceeded

### Dependencies Issues
- Run `pip install -r requirements.txt` to install all required packages
- Ensure Python 3.7+ is installed

### Web Interface Not Loading
- Check if port 5000 is available
- Verify Flask is installed: `pip install flask`

## API Endpoints

- `POST /api/message` - Send messages to the AI
- `GET /chat` - Access the chat interface
- `GET /talk` - Access the voice interface

## Troubleshooting

### AI Only Gives Generic Responses
This usually indicates:
1. **Missing OpenAI API Key** - Check your `.env file`
2. **API Key Invalid** - Verify your OpenAI API key is correct
3. **Network Issues** - Ensure internet connectivity

### Fix Steps:
1. Check `.env` file exists and has valid API key
2. Restart the application after updating API key
3. Test with simple questions like "Hello" or "What time is it?"

## Deployment

### Heroku Deployment (Recommended)

1. **Install Heroku CLI** and login:
   ```bash
   # Install Heroku CLI (if not already installed)
   # Then login
   heroku login
   ```

2. **Create Heroku App**:
   ```bash
   heroku create your-app-name
   ```

3. **Set Environment Variables**:
   ```bash
   heroku config:set OPENAI_API_KEY=your_openai_api_key_here
   heroku config:set SECRET_KEY=your_secret_key_here
   # Optional
   heroku config:set WEATHER_API_KEY=your_weather_api_key_here
   heroku config:set NEWS_API_KEY=your_news_api_key_here
   ```

4. **Deploy**:
   ```bash
   git push heroku main
   ```

5. **Open App**:
   ```bash
   heroku open
   ```

### Railway Deployment

1. **Connect Repository** to Railway
2. **Set Environment Variables** in Railway dashboard
3. **Deploy** - Railway will automatically detect Python app

### Render Deployment

1. **Connect Repository** to Render
2. **Configure Build Settings**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn main:create_app() -b 0.0.0.0:$PORT`
3. **Set Environment Variables**
4. **Deploy**

### Local Development with Docker

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "main.py"]
```

## Recent Updates

### Version Compatibility Fixes
- ✅ Updated OpenAI API to use latest client library (v1.3.0)
- ✅ Fixed API key configuration and validation
- ✅ Improved error handling for API failures
- ✅ Added production-ready deployment configuration

### Security Improvements
- ✅ Environment variables properly configured
- ✅ Sensitive files added to `.gitignore`
- ✅ Production-ready secret key handling

### Deployment Ready
- ✅ Heroku `Procfile` created
- ✅ Production `requirements.txt` optimized
- ✅ Gunicorn WSGI server configured
- ✅ Environment variable support added

## Advanced Configuration

### Customizing Responses
Edit the `FALLBACK_RESPONSES` dictionary in `utils/nlp_processing.py` to customize fallback responses.

### Changing AI Model
Update the model in `generate_response()` function to use different OpenAI models like `gpt-4`.

### Adding New Commands
Add new command patterns in the `generate_response()` function following the existing pattern.
