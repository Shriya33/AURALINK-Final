#!/usr/bin/env python3
"""
Alternative voice processing without FFmpeg dependency
"""
import whisper
import torch
import warnings
import os
import numpy as np

warnings.filterwarnings("ignore")

class voice2text_simple():
    def __init__(self, MODEL="tiny"):  # Use tiny model for faster loading
        # Auto-detect device
        if torch.cuda.is_available():
            device = "cuda"
            print("CUDA available - using GPU")
        else:
            device = "cpu"
            print("CUDA not available - using CPU")
            
        self.device = device
        print(f"Loading Whisper {MODEL} model...")
        self.model = whisper.load_model(MODEL, device=device)
        print(f"✅ Whisper model loaded successfully on {device}")

    def transcribe(self, audio_path):
        try:
            print(f"Transcribing file: {audio_path}")
            
            # Check if file exists
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"Audio file not found: {audio_path}")
            
            # Load audio directly (Whisper can handle WAV files without FFmpeg)
            try:
                result = self.model.transcribe(audio_path, fp16=False)
                if not result or not result.get('text'):
                    return {"text": ""}
                return result
                
            except Exception as e:
                print(f"Transcription error: {e}")
                # If direct transcription fails, try loading the audio manually
                import scipy.io.wavfile as wav
                sample_rate, audio_data = wav.read(audio_path)
                
                # Convert to float and normalize
                if audio_data.dtype == np.int16:
                    audio_data = audio_data.astype(np.float32) / 32768.0
                elif audio_data.dtype == np.int32:
                    audio_data = audio_data.astype(np.float32) / 2147483648.0
                
                # Whisper expects 16kHz mono
                if len(audio_data.shape) > 1:
                    audio_data = np.mean(audio_data, axis=1)
                
                if sample_rate != 16000:
                    # Simple resampling (not perfect but works)
                    import scipy.signal
                    audio_data = scipy.signal.resample(audio_data, int(len(audio_data) * 16000 / sample_rate))
                
                result = self.model.transcribe(audio_data, fp16=False)
                return result if result else {"text": ""}
                
        except Exception as e:
            print(f"Complete transcription failure: {str(e)}")
            return {"text": f"Error transcribing audio: {str(e)}"}
