#!/usr/bin/env python3
"""
Setup script for the Intelligent Conversational AI Assistant
"""

import os
import sys
import subprocess

def check_python_version():
    """Check if Python 3.7+ is installed"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ is required. Please upgrade your Python version.")
        return False
    print("✅ Python version check passed")
    return True

def install_dependencies():
    """Install required dependencies"""
    try:
        print("📦 Installing dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def setup_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists('.env'):
        print("📝 Creating .env file...")
        with open('.env.example', 'r') as example:
            content = example.read()
        
        with open('.env', 'w') as env_file:
            env_file.write(content)
        
        print("✅ .env file created from .env.example")
        print("⚠️  Please edit .env and add your OpenAI API key")
        return False  # Return False to indicate manual action needed
    else:
        print("✅ .env file already exists")
        return True

def check_openai_key():
    """Check if OpenAI API key is configured"""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key or api_key == "your_openai_api_key_here":
            print("⚠️  OpenAI API key not configured in .env file")
            print("   Please add your OpenAI API key to the .env file")
            return False
        else:
            print("✅ OpenAI API key found")
            return True
    except Exception as e:
        print(f"❌ Error checking OpenAI API key: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up Intelligent Conversational AI Assistant...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Setup environment file
    env_ready = setup_env_file()
    
    # Check OpenAI API key
    api_ready = check_openai_key()
    
    print("\n" + "=" * 50)
    if env_ready and api_ready:
        print("🎉 Setup complete! You can now run:")
        print("   python main.py --mode server    # For web interface")
        print("   python main.py --mode cli       # For command line")
    else:
        print("⚠️  Setup incomplete. Please:")
        if not api_ready:
            print("   1. Edit .env file and add your OpenAI API key")
        print("   2. Run: python main.py --mode server")

if __name__ == "__main__":
    main()
