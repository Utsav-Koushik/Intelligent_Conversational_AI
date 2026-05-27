import speech_recognition as sr

class AudioRecognizer:
    def __init__(self):
        self.engine = sr.Recognizer()
        
        # List and select microphone
        print("\n=== Microphone Configuration ===")
        print("Available microphones:")
        mics = sr.Microphone.list_microphone_names()
        for idx, name in enumerate(mics):
            print(f"{idx}: {name}")
        
        # Try default microphone first (index 0)
        self.mic = sr.Microphone(device_index=0)
        print(f"\nUsing microphone: {mics[0]} (index 0)")
        print("Adjusting for ambient noise...")
        
        # Calibrate microphone
        with self.mic as source:
            self.engine.adjust_for_ambient_noise(source, duration=2)
        print("Audio system ready\n")
        
    def capture_audio(self, timeout=5, phrase_time_limit=8):
        """Capture and transcribe audio with error handling"""
        with self.mic as source:
            try:
                print("Listening... (speak now)")
                audio = self.engine.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                text = self.engine.recognize_google(audio)
                print(f"Recognized: {text}")
                return text
                
            except sr.WaitTimeoutError:
                print("Listening timed out")
                return None
            except sr.UnknownValueError:
                print("Could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"API error: {e}")
                return None
            except Exception as e:
                print(f"Unexpected error: {e}")
                return None