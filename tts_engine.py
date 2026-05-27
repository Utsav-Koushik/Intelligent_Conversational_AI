import pyttsx3
import logging

class VoiceOutput:
    def __init__(self):
        try:
            self.engine = pyttsx3.init()
            voices = self.engine.getProperty('voices')
            self.engine.setProperty('voice', voices[0].id)
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 1.0)
            print("TTS engine initialized")
        except Exception as e:
            logging.error(f"TTS init failed: {e}")
            raise

    def speak(self, text):
        try:
            print(f"Speaking: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logging.error(f"TTS error: {e}")