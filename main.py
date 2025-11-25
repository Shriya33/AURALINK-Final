import queue
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
from vosk import Model, KaldiRecognizer
import json
import os
import sys
import time
import re

from voice_2_txt.simple_whisper import voice2text_simple as v2txt
from RAG.query_classifier_simple import QueryClassifier
from llm import agent
from text2voice.text_to_voice import text_to_voice
from tools.temp import Arduino  # Import Arduino OLED integration

# Initialize components
arduino = Arduino()  # Arduino OLED controller
assistant = agent(model="gemma3:4b", arduino_instance=arduino)  # Agent with Arduino integration
robot = text_to_voice()  # Text-to-speech
# classifier = QueryClassifier()  # Query classification
whisper = v2txt()  # Whisper for speech-to-text

# Wake word detection components
model_path = "models/vosk-model-small-en-us-0.15"
model = Model(model_path)
recognizer = KaldiRecognizer(model, 16000)

# load the whisper mode (needs to change)
whisper = v2txt()

# queue to hold audio data
audio_queue = queue.Queue()
# callback function to process audio data
def callback(indata, frames, time, status):
    try:
        if status:
            print(f"Status: {status}", file=sys.stderr)
            if "Input overflow" in str(status):
                print("Input overflow detected, clearing queue...")
                while not audio_queue.empty():
                    audio_queue.get()
                return
        audio_queue.put(bytes(indata))
    except Exception as e:
        print(f"Error in callback: {e}", file=sys.stderr)

def listen_for_keyword(keyword = "adam",record_seconds=5):
    print("Listening.......")
    # Start the audio stream
    with sd.RawInputStream(samplerate=16000,blocksize=8000,dtype='int16',channels=1,callback=callback):
        while True:
            data = audio_queue.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                detected_text = result.get('text', '')
                
                if keyword in detected_text:
                    print("Wake word detected")
                    
                    # Show wake word detection on OLED with what was detected
                    arduino.wake_word_detected()
                    time.sleep(1)
                    arduino.show_oled_message("Detected:", detected_text[:15] + "...")
                    break
    record_wav(record_seconds)

def record_wav(record_seconds):
    try:
        # Show listening status on OLED
        arduino.show_listening()
        robot.speak("Hello! What can I do for you?")
        print("Hello! What can I do for you?")
        arduino.play_buzzer()  # Beep when greeting appears
        
        # Give user time to prepare
        time.sleep(2)
        
        # Create output directory if it doesn't exist
        output_dir = os.path.join(os.getcwd(), "recordings")
        os.makedirs(output_dir, exist_ok=True)
        
        # Set output path
        output_path = os.path.join(output_dir, "output.wav")
        
        # Record audio
        print("🔊 Recording.....")
        recording = sd.rec(int(record_seconds * 16000), samplerate=16000, channels=1, dtype='int16')
        
        # Wait for recording to complete
        sd.wait()  # Wait until recording is finished
        print("Processing.....")
        wav.write(output_path, 16000, recording)
        
        # Process the recording
        convert_voice_to_txt(output_path)
        
    except Exception as e:
        print(f"Error in recording: {str(e)}")
        robot.speak("Sorry, there was an error recording. Please try again.")

def process_query(text):
    """Process the query with LLM agent first, then pattern matching as fallback"""
    
    text_lower = text.lower().strip()
    
    # FIRST try LLM agent
    try:
        response_data = assistant.get_response(text)
        
        # Handle JSON response from agent
        if isinstance(response_data, dict):
            return response_data.get('output', 'I processed your request.')
        elif isinstance(response_data, str):
            # Try to parse JSON string
            try:
                parsed = json.loads(response_data)
                return parsed.get('output', response_data)
            except:
                return response_data
        else:
            return str(response_data)
            
    except Exception as e:
        # FALLBACK: Use pattern matching if agent fails
        
        # Light control patterns - more flexible matching
        if re.search(r'\b(turn|switch|put)\b.*\b(on|up)\b.*\b(light|lights|lamp|led)\b', text_lower) or \
           re.search(r'\b(light|lights|lamp|led)\b.*\b(on|up)\b', text_lower) or \
           re.search(r'\b(on)\b.*\b(light|lights|lamp|led)\b', text_lower):
            result = arduino.light_on()
            return f"Turning on the lights. {result}"
        
        elif re.search(r'\b(turn|switch|put)\b.*\b(off|down)\b.*\b(light|lights|lamp|led)\b', text_lower) or \
             re.search(r'\b(light|lights|lamp|led)\b.*\b(off|down)\b', text_lower) or \
             re.search(r'\b(off)\b.*\b(light|lights|lamp|led)\b', text_lower):
            result = arduino.light_off()  
            return f"Turning off the lights. {result}"
        
        # Fan control patterns
        elif re.search(r'\b(turn|switch)\b.*\b(on)\b.*\b(fan)\b', text_lower) or \
             re.search(r'\b(fan)\b.*\b(on)\b', text_lower) or \
             re.search(r'\b(start)\b.*\b(fan)\b', text_lower):
            result = arduino.fan_on()
            return f"Turning on the fan. {result}"
        
        elif re.search(r'\b(turn|switch)\b.*\b(off)\b.*\b(fan)\b', text_lower) or \
             re.search(r'\b(fan)\b.*\b(off)\b', text_lower) or \
             re.search(r'\b(stop)\b.*\b(fan)\b', text_lower):
            result = arduino.fan_off()
            return f"Turning off the fan. {result}"
        
        # Temperature queries
        elif re.search(r'\b(temperature|temp|how\s+hot|how\s+warm)\b', text_lower):
            temp = arduino.temp()
            return f"The current temperature is {temp} degrees Celsius."
        
        # General greetings
        elif re.search(r'\b(hello|hi|hey|good\s+morning|good\s+afternoon|good\s+evening)\b', text_lower):
            return "Hello! I'm ADAM, your voice assistant. I can control lights, fans, and check temperature."
        
        # Time queries
        elif re.search(r'\b(time|what\s+time|clock)\b', text_lower):
            import datetime
            now = datetime.datetime.now()
            return f"The current time is {now.strftime('%I:%M %p')}."
        
        else:
            return "I understand you said something, but I'm not sure how to help with that. I can control lights, fans, or check temperature."

def convert_voice_to_txt(path='output.wav'):
    # Step 1: Speech-to-Text (Automatic Whisper transcription)
    arduino.show_processing()  # Show processing on OLED
    r = whisper.transcribe(path)
    
    # Validate transcription
    if not r['text'] or 'Error transcribing audio' in r['text']:
        error_msg = "I'm sorry, I couldn't understand that. Could you please repeat?"
        arduino.show_oled_message("Sorry", "Couldn't understand")
        robot.speak(error_msg)
        return

    # Show what was understood
    user_text = r['text']
    arduino.show_oled_message("You said:", user_text[:18] + "..." if len(user_text) > 18 else user_text)
    print(f"You said: '{user_text}'")
    time.sleep(2)
    
    # Step 2: Process query and generate response
    robot.speak("Let me think about that...")
    arduino.show_oled_message("Thinking...", "Please wait")
    time.sleep(1)  # Give thinking time
    response = process_query(user_text)
    
    # Step 3: Text-to-Speech output
    print(f"Response: {response}")
    arduino.show_speaking()
    time.sleep(0.5)  # Brief pause before speaking
    robot.speak(response)
    arduino.play_buzzer()  # Beep after final answer
    
    # Show completion
    time.sleep(2)  # Give time to hear the response
    arduino.show_oled_message("Complete!", "Ready for next")

def main():
    print("VESA (Voice Enabled Smart Assistant) Starting...")
    print("Arduino OLED Integration Active")
    print("LLM Agent Ready (Gemma3:4b)")
    print("Text-to-Speech Ready")
    print("Voice Recognition Ready")
    print("="*50)
    print("Say 'adam' to wake up the assistant!")
    print("You'll have 5 seconds to speak after greeting")
    print("="*50)
    
    while True:
        try:
            listen_for_keyword()
            # Give some time before returning to listening
            print("\nWaiting 3 seconds before listening again...")
            time.sleep(3)
            print("Ready to listen again...\n")
        except Exception as e:
            print(f"Error occurred: {e}")
            print("Restarting...")
            # Clear the audio queue
            while not audio_queue.empty():
                audio_queue.get()
            # Wait a bit before restarting
            time.sleep(2)
            continue

if __name__ == "__main__":
    main()
