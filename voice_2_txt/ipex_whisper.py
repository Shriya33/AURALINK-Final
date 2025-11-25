import whisper
import torch
import warnings
import os
import subprocess
from pathlib import Path

warnings.filterwarnings("ignore") # disable warnings

def check_ffmpeg():
    try:
        # Try system FFmpeg first (winget installed)
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        print("✅ System FFmpeg found and working")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        try:
            # Try adding common FFmpeg paths to environment
            import os
            possible_paths = [
                "C:\\ffmpeg\\bin",
                "C:\\Program Files\\ffmpeg\\bin",
                "C:\\Program Files (x86)\\ffmpeg\\bin"
            ]
            
            for path in possible_paths:
                if os.path.exists(os.path.join(path, "ffmpeg.exe")):
                    os.environ['PATH'] = os.environ['PATH'] + os.pathsep + path
                    print(f"✅ Found FFmpeg at: {path}")
                    return True
            
            print("❌ FFmpeg not found in common locations")
            return False
            
        except Exception as e:
            print(f"FFmpeg error: {str(e)}")
            return False

class voice2text():
    def __init__(self, MODEL="base"):
        # Automatically detect and use best available device
        if torch.cuda.is_available():
            device = "cuda"
            print("CUDA available - using GPU")
        else:
            device = "cpu"
            print("CUDA not available - using CPU")
            
        self.device = device
        self.model = whisper.load_model(MODEL, device=device)
        print(f"Whisper model loaded successfully on {device}")
        
        # Check ffmpeg availability
        if not check_ffmpeg():
            print("WARNING: ffmpeg not found. Please install ffmpeg for audio processing.")

    def transcribe(self, audio_path):
        try:
            # Verify file exists and is accessible
            if not os.path.exists(audio_path):
                print(f"Looking for file at: {audio_path}")
                print(f"Current working directory: {os.getcwd()}")
                print(f"Directory contents: {os.listdir(os.path.dirname(audio_path))}")
                raise FileNotFoundError(f"Audio file not found: {audio_path}")
            
            # Convert to absolute path
            audio_path = str(Path(audio_path).resolve())
            print(f"Transcribing file: {audio_path}")
            
            # Check file size and permissions
            try:
                size = os.path.getsize(audio_path)
                if size == 0:
                    raise ValueError("Audio file is empty")
                print(f"File size: {size} bytes")
                
                # Check if file is readable
                with open(audio_path, 'rb') as f:
                    f.read(1)
            except PermissionError:
                raise PermissionError(f"Cannot access file {audio_path}. Check file permissions.")
                
            # Attempt transcription
            try:
                result = self.model.transcribe(audio_path)
                if not result or not result.get('text'):
                    return {"text": ""}
                return result
            except Exception as e:
                if "ffmpeg" in str(e).lower():
                    print("\nFFmpeg Error Details:")
                    print("1. Make sure ffmpeg is installed and in your PATH")
                    print("2. Try running 'ffmpeg -version' in a terminal")
                    print("3. If needed, download from: https://github.com/BtbN/FFmpeg-Builds/releases")
                    raise RuntimeError("FFmpeg error - Please ensure FFmpeg is installed correctly")
                raise
            
        except Exception as e:
            print(f"\nTranscription error: {str(e)}")
            print(f"Error type: {type(e).__name__}")
            if "ffmpeg" in str(e).lower():
                print("Please install FFmpeg from: https://github.com/BtbN/FFmpeg-Builds/releases")
                print("And add it to your PATH (C:\\ffmpeg\\bin)")
            return {"text": "Error transcribing audio: " + str(e)}
