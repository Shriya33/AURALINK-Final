# AuraLink
*Voice Enabled Smart Assistant - Offline AI-Powered Home Automation*

[![GitHub](https://img.shields.io/badge/GitHub-Shriya33/AuraLink-blue)](https://github.com/Shriya33/AuraLink)
[![Python](https://img.shields.io/badge/Python-3.8+-green)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Hardware Requirements](#hardware-requirements)
- [IoT Hardware Setup](#iot-hardware-setup)
- [Software Installation](#software-installation)
- [Model Setup](#model-setup)
- [Project Structure](#project-structure)
- [Quick Start Guide](#quick-start-guide)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)

## 🌟 Overview

AuraLink is a revolutionary offline voice-enabled smart home automation system that brings cloud-level AI intelligence to your home without sacrificing privacy. Running entirely locally using advanced Large Language Models (LLMs), intelligent agents, and IoT device control, AuraLink eliminates the need for cloud dependencies while providing sophisticated natural language understanding and context-aware automation.

**Key Innovation:** Complete local deployment of conversational AI with Arduino-based IoT control, ensuring all voice data and automation decisions remain within your premises.

## ✨ Features

- **🔒 Complete Privacy:** All voice processing, AI reasoning, and automation occurs locally - zero cloud dependency
- **🤖 Local LLM Integration:** Gemma3:4b language model runs entirely on your hardware for natural conversation
- **🎙️ Offline Voice Recognition:** Wake word detection via Vosk, speech-to-text via Whisper, all local
- **🏠 Intelligent Device Control:** LangChain-based agents for coordinated IoT device management
- **📊 Environmental Monitoring:** Real-time temperature and humidity sensing with context-aware decisions
- **⚡ Energy Awareness:** Power consumption tracking and cost optimization
- **💻 Multi-Modal Feedback:** OLED display, audio notifications, and text-to-speech responses
- **🔌 Arduino Integration:** Control LEDs, relays, fans, and other IoT devices
- **🚀 Works Offline:** Full functionality during internet outages

## 🛠️ Hardware Requirements

### Essential Components

**Microcontroller & Sensors:**
- Arduino Uno R3 (or compatible)
- DHT11 Temperature & Humidity Sensor
- 128x64 OLED Display (SSD1306 I2C)
- Passive Buzzer (5V)

**Control & Automation:**
- 2x LED (preferably 5mm, 3.3V-5V compatible)
- 1x 5V Relay Module (for appliance control)
- Jumper wires (M-M and M-F)
- USB cable for Arduino connection

**Audio & Computing:**
- USB Microphone (any standard USB microphone)
- Computer/PC with Python 3.8+ (Windows/Linux/macOS)
- Speaker/Headphone for audio feedback (optional but recommended)

### Hardware Specifications Summary

| Component | Model | Pin/Connection | Purpose |
|-----------|-------|-----------------|---------|
| Microcontroller | Arduino Uno | USB | Main control hub |
| Temperature Sensor | DHT11 | Pin 10 | Environmental monitoring |
| Display | OLED SSD1306 | I2C (A4, A5) | Visual feedback |
| LED 1 | Standard LED | Pin 7 | Device control indicator |
| LED 2 | Standard LED | Pin 13 | Status indicator |
| Relay Module | 5V Single Channel | Pin 9 | Appliance control (fan) |
| Buzzer | Passive Buzzer | Pin 8 | Audio notifications |
| Microphone | USB Standard | USB Port | Voice input |

## 🔧 IoT Hardware Setup

### Circuit Diagram & Connections

```
ARDUINO UNO PINOUT:
┌─────────────────────────────────────┐
│         Arduino Uno                 │
├─────────────────────────────────────┤
│ GND  ──────────────────────────┐    │
│ 5V   ──────────────────────────┼─┐  │
│ Pin 8  (Buzzer)                │ │  │
│ Pin 9  (Relay Control)         │ │  │
│ Pin 10 (DHT11 Data)            │ │  │
│ Pin 13 (LED Status)            │ │  │
│ Pin 7  (LED Control)           │ │  │
│ A4 (SDA - OLED)    ────────┐   │ │  │
│ A5 (SCL - OLED)    ────────┤───┴─┴──┤
└─────────────────────────────┴────────┘

SENSOR CONNECTIONS:
1. DHT11:
   - VCC → 5V
   - GND → GND
   - DATA → Pin 10

2. OLED Display (I2C):
   - VCC → 5V
   - GND → GND
   - SDA → A4
   - SCL → A5

3. LED Pin 7:
   - Anode → Pin 7 (via 220Ω resistor)
   - Cathode → GND

4. LED Pin 13:
   - Anode → Pin 13 (via 220Ω resistor)
   - Cathode → GND

5. Buzzer Pin 8:
   - Positive → Pin 8
   - Negative → GND

6. Relay Module Pin 9:
   - VCC → 5V
   - GND → GND
   - IN → Pin 9
   - NO/COM → Appliance wiring
```

### Step-by-Step Hardware Assembly

1. **Connect DHT11 Sensor:**
   - Attach power (5V, GND)
   - Connect data pin to Arduino Pin 10
   - Keep sensor away from direct heat sources

2. **Connect OLED Display:**
   - Use I2C protocol (SDA→A4, SCL→A5)
   - Add 4.7kΩ pull-up resistors if needed
   - Verify I2C address (typically 0x3C)

3. **Install LEDs:**
   - Use 220Ω current-limiting resistors
   - Pin 7: Device control indicator
   - Pin 13: System status indicator

4. **Connect Relay Module:**
   - Control pin to Arduino Pin 9
   - Use for fan or other high-power devices
   - Ensure proper isolation from Arduino

5. **Attach Buzzer:**
   - Connect to Pin 8
   - Provides audio feedback during operations

6. **USB Microphone:**
   - Connect to PC USB port
   - Install drivers if needed
   - Test with system audio settings

## 💾 Software Installation

### Step 1: System Requirements

Before installation, ensure you have:
- **Python 3.8 or higher** ([Download](https://www.python.org/downloads/))
- **Git** ([Download](https://git-scm.com/))
- **Ollama** ([Download](https://ollama.com/)) - For local LLM
- **Arduino IDE** ([Download](https://www.arduino.cc/en/software)) - For uploading firmware (optional if code already flashed)

### Step 2: Clone Repository

```bash
git clone https://github.com/Shriya33/AuraLink.git
cd AuraLink
```

### Step 3: Create Python Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Required packages in requirements.txt:**
```
sounddevice==0.4.5
scipy==1.11.0
pyserial==3.5
ollama==0.0.11
vosk==0.3.45
requests==2.31.0
numpy==1.24.0
pyttsx3==2.90
streamlit==1.28.0
langchain==0.0.350
transformers==4.35.0
torch==2.1.0
```

### Step 5: Install Ollama

Download and install Ollama from [https://ollama.com/](https://ollama.com/)

**Verify installation:**
```bash
ollama --version
ollama serve  # This starts the Ollama service (keep running in background)
```

## 🤖 Model Setup

### Option 1: Standard Setup (Gemma3:4b)

**File Size:** ~2.3GB

1. Start Ollama service:
```bash
ollama serve
```

2. Pull Gemma3:4b model (in another terminal):
```bash
ollama pull gemma3:4b
```

3. Update `agent.py` to use gemma3:4b (already configured by default)

### Option 2: Lightweight Setup (For Low-End Systems)

If your system has limited resources, use TinyLLaMA:

1. Pull TinyLLaMA:
```bash
ollama pull tinyllama:1.1b
```

2. Edit `agent.py` and change:
```python
# Line in agent.py - change from:
response = ollama.chat(model='gemma3:4b', messages=...)

# To:
response = ollama.chat(model='tinyllama:1.1b', messages=...)
```

### Option 3: Alternative Lightweight Models

Other recommended lightweight models:

```bash
# Phi model (3.8GB)
ollama pull phi3.5

# Mistral (4.1GB)
ollama pull mistral

# Neural Chat (4.1GB)
ollama pull neural-chat
```

**Model Download Links (Manual Download):**
- [Gemma3:4b](https://huggingface.co/google/gemma-3-4b)
- [TinyLLaMA](https://huggingface.co/TinyLlama/TinyLlama-1.1B)
- [Phi](https://huggingface.co/microsoft/phi-3.5-mini)

### Verify Model Installation

```bash
ollama list  # Should show your installed models
```

## 📁 Project Structure

```
AuraLink/
│
├── arduino_oled_minimal.ino      # Arduino firmware (upload to microcontroller)
├── main.py                        # Main application entry point
├── requirements.txt               # Python dependencies
├── README.md                      # This file
│
├── RAG/                           # Retrieval-Augmented Generation
│   ├── rag.py                    # RAG implementation
│   ├── enhanced_rag.json         # RAG knowledge base
│   ├── query_classifier.py       # Query classification
│   └── data.json                 # RAG data
│
├── voice_2_txt/                   # Speech Recognition
│   ├── ipex_whisper.py           # Intel optimized Whisper
│   └── simple_whisper.py         # Basic Whisper implementation
│
├── text2voice/                    # Text-to-Speech
│   ├── text_to_voice_fixed.py    # TTS implementation
│   └── text_to_voice.py          # Alternative TTS
│
├── tools/                         # Utility Tools
│   ├── send_msg.py               # Message utilities
│   ├── shared_states.py          # Shared state management
│   └── temp.py                   # Temporary utilities
│
├── models/                        # Pre-trained Models
│   └── vosk-model-small-en-us-0.15/  # Wake word detection model
│
├── llm.py                         # LLM agent implementation
├── dashboard.py                   # Web dashboard (Streamlit)
├── device_usage.json              # Device usage tracking
├── shared/                        # Shared resources
│
├── embeddings_cache/              # Cached embeddings
├── query_index/                   # Query indexing
├── recordings/                    # Recorded audio files
└── __pycache__/                   # Python cache

KEY FILES EXPLAINED:

1. arduino_oled_minimal.ino
   - Arduino sketch for microcontroller
   - Manages GPIO pins, sensors, and display
   - Upload using Arduino IDE

2. main.py
   - Entry point for AuraLink
   - Orchestrates wake word detection, speech recognition, LLM processing
   - Manages Arduino communication

3. llm.py
   - LLM agent implementation using LangChain
   - Handles natural language processing
   - Manages device control decisions

4. voice_2_txt/simple_whisper.py
   - Offline speech-to-text conversion
   - Uses OpenAI Whisper model

5. text2voice/text_to_voice_fixed.py
   - Text-to-speech for system responses
   - Provides audio feedback
```

## 🚀 Quick Start Guide

### Step 1: Flash Arduino Firmware

1. Open Arduino IDE
2. Go to File → Open
3. Select `arduino_oled_minimal.ino`
4. Install required libraries (if needed):
   - DHT sensor library by Adafruit
   - OLED display library (SSD1306)
5. Connect Arduino via USB
6. Select Board: Arduino Uno
7. Select appropriate COM port
8. Click Upload

### Step 2: Connect Hardware

- Connect all sensors and devices as per the circuit diagram
- Verify all connections using a multimeter if possible
- Connect Arduino to PC via USB

### Step 3: Verify Connections

```bash
# Test Arduino connection
python
>>> import serial
>>> ports = serial.tools.list_ports.comports()
>>> for p in ports: print(p.device, p.description)
# You should see your Arduino port listed
```

### Step 4: Start Ollama Service

In a terminal:
```bash
ollama serve
```

Keep this terminal open (service runs in background)

### Step 5: Run AuraLink

```bash
python main.py
```

**Expected Output:**
```
AuraLink Starting...
Connecting to Arduino on COM3...
✓ Arduino Connected
Loading Vosk model...
✓ Model loaded
Listening for wake word 'adam'...
```

### Step 6: Test Voice Commands

Once running, say "adam" to wake the system, then try:
- "Turn on the light"
- "Turn on the fan"
- "What's the temperature?"
- "Turn off everything"

## ⚙️ Configuration

### Arduino Port Configuration

Edit `main.py` to match your Arduino's COM port:

```python
# Line ~20 in main.py
arduino = ArduinoController(port='COM3', baudrate=115200)  # Change COM3 to your port
```

**Find your Arduino port:**
- Windows: Device Manager → Ports (COM & LPT)
- Linux: `ls /dev/ttyUSB*` or `ls /dev/ttyACM*`
- macOS: `ls /dev/tty.usbmodem*`

### Audio Input Configuration

Configure microphone in `main.py`:

```python
# Line ~35 in main.py
sd.default.device = None  # Change to your microphone device ID if multiple inputs
```

**List available audio devices:**
```bash
python -c "import sounddevice as sd; print(sd.query_devices())"
```

### LLM Model Configuration

Change model in `agent.py`:

```python
# Line ~15 in agent.py
model_name = 'gemma3:4b'  # Change to your preferred model
```

### Environmental Sensor Calibration

If DHT11 readings seem off, adjust in `arduino_oled_minimal.ino`:

```cpp
// Calibration values (around line 45)
float temp_offset = 0;      // Add/subtract from readings
float humidity_offset = 0;
```

## 🐛 Troubleshooting

### Issue: Arduino Not Detected

**Solutions:**
1. Install CH340 driver if using clone boards
2. Verify USB cable (data cable, not power-only)
3. Check Device Manager for COM port
4. Update Arduino port in `main.py`

```bash
# Linux/macOS: Give serial permissions
sudo usermod -a -G dialout $USER
```

### Issue: Vosk Model Not Loading

**Solutions:**
1. Verify model path in `main.py`
2. Extract vosk model zip file properly
3. Check folder structure: `models/vosk-model-small-en-us-0.15/`

### Issue: Ollama Not Responding

**Solutions:**
1. Ensure Ollama service is running: `ollama serve`
2. Test Ollama: `ollama pull tinyllama:1.1b`
3. Check firewall settings (Ollama uses port 11434)
4. Restart Ollama service

```bash
# Verify Ollama is running
curl http://localhost:11434/api/tags
```

### Issue: OLED Display Not Working

**Solutions:**
1. Check I2C address (usually 0x3C or 0x3D)
2. Verify SDA/SCL connections to A4/A5
3. Use I2C scanner sketch to find address

```cpp
// Upload I2C Scanner sketch to Arduino
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(115200);
  Serial.println("I2C Scanner");
}

void loop() {
  byte error, address;
  int nDevices;
  Serial.println("Scanning...");
  nDevices = 0;
  for(address = 1; address < 127; address++ ) {
    Wire.beginTransmission(address);
    error = Wire.endTransmission();
    if (error == 0) {
      Serial.print("I2C device found at 0x");
      Serial.println(address, HEX);
      nDevices++;
    }
  }
  delay(5000);
}
```

### Issue: High Memory Usage / System Slow

**Solutions:**
1. Use lightweight model (tinyllama instead of gemma)
2. Reduce audio blocksize in configuration
3. Close other applications
4. Increase virtual memory/swap space

### Issue: Poor Speech Recognition

**Solutions:**
1. Check microphone levels
2. Reduce background noise
3. Speak clearly near microphone
4. Verify Whisper model is downloaded correctly

## 📚 Additional Resources

- **Arduino Documentation:** https://docs.arduino.cc/
- **Ollama Models:** https://ollama.com/library
- **Vosk Models:** https://alphacephei.com/vosk/models
- **LangChain Docs:** https://python.langchain.com/

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Shriya Sharma** - [GitHub Profile](https://github.com/Shriya33)

## ⭐ Acknowledgments

- Vosk for offline speech recognition
- OpenAI Whisper for speech-to-text
- Google Gemma team for LLM models
- LangChain for agent framework
- Arduino community for microcontroller support

---

**Last Updated:** November 2025
**Status:** Active Development
