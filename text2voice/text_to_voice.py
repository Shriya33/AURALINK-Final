import pyttsx3
import sys
import threading
import time
import subprocess
import os

class text_to_voice:
    def __init__(self):
        print("🔊 Text-to-Speech initialized successfully")
        self.engine = None

    def speak(self, text=None):
        if not text:
            print("🔊 No text provided to speak")
            return
            
        try:
            print(f"🔊 Speaking: '{text}'")
            
            # Method 1: Use Windows PowerShell with SAPI (most reliable)
            try:
                # Escape quotes in text
                safe_text = text.replace('"', '""')
                
                # Use PowerShell with Windows Speech API
                ps_command = f'Add-Type -AssemblyName System.Speech; $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; $synth.Rate = 0; $synth.Volume = 100; $synth.Speak("{safe_text}"); $synth.Dispose()'
                
                result = subprocess.run(
                    ['powershell', '-Command', ps_command],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    print(f"🔊 TTS completed (PowerShell SAPI)")
                    return
                else:
                    print(f"⚠️ PowerShell SAPI failed: {result.stderr}")
                    
            except Exception as ps_error:
                print(f"⚠️ PowerShell method failed: {ps_error}")
            
            # Method 2: Fallback to pyttsx3 with threading
            try:
                def speak_threaded():
                    import pyttsx3
                    engine = pyttsx3.init()
                    engine.setProperty('rate', 150)
                    engine.setProperty('volume', 1.0)
                    
                    voices = engine.getProperty('voices')
                    if voices:
                        engine.setProperty('voice', voices[0].id)
                    
                    engine.say(text)
                    engine.runAndWait()
                    engine.stop()
                
                thread = threading.Thread(target=speak_threaded)
                thread.daemon = True
                thread.start()
                thread.join(timeout=15)
                
                print(f"🔊 TTS completed (pyttsx3 threaded)")
                
            except Exception as pyttsx_error:
                print(f"❌ pyttsx3 method failed: {pyttsx_error}")
                print(f"🔊 Would have said: '{text}'")
            
        except Exception as e:
            print(f"❌ TTS error: {e}")
            print(f"🔊 Would have said: '{text}'")