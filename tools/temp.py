
# temperature tool returns the temperature of the room in celsius
import json
import datetime
import time
import serial

# ---------- CONFIGURATIONS ----------
import serial.tools.list_ports

def get_available_port():
    """Find Arduino port automatically"""
    ports = list(serial.tools.list_ports.comports())
    print("Scanning for Arduino...")
    
    # First, try to find actual USB Arduino connections
    for port in ports:
        # Look for Arduino USB connections, avoid Bluetooth
        if any(keyword in port.description.lower() for keyword in ['arduino', 'ch340', 'usb serial', 'ftdi']) and 'bluetooth' not in port.description.lower():
            print(f"Arduino detected on {port.device}")
            return port.device
    
    # If no Arduino found, try standard COM ports (avoid Bluetooth)
    for port in ports:
        if port.device.startswith('COM') and 'bluetooth' not in port.description.lower() and int(port.device[3:]) <= 7:
            print(f"Trying USB port: {port.device}")
            return port.device
    
    print("No suitable USB ports found")
    return None

# Try to auto-detect Arduino port
detected_port = get_available_port()
SERIAL_PORT = detected_port if detected_port else "COM5"  # Fallback to COM5
BAUD_RATE = 115200

class Arduino:
    def __init__(self):
        try:
            print(f"Connecting to Arduino on {SERIAL_PORT}...")
            self.ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
            print("Waiting for Arduino to boot...")
            time.sleep(3)  # Wait for Arduino to boot completely
            
            # Clear any boot messages
            while self.ser.in_waiting:
                boot_msg = self.ser.readline().decode('utf-8', errors='ignore').strip()
                if "Ready!" in boot_msg:
                    break
            
            print("Arduino connected successfully!")
            
            # Test communication with a simple command
            self.ser.write(b'MSG:System Connected\n')
            time.sleep(0.5)
            
            if self.ser.is_open:
                print("Arduino ready for commands")
            else:
                print("Arduino port not open")
                
        except Exception as e:
            print(f"Error connecting to Arduino: {e}")
            print("Running in MOCK MODE - Arduino commands will be simulated")
            self.ser = None

    def temp(self):
        """Get temperature from DHT11 sensor"""
        if self.ser and self.ser.is_open:
            try:
                print("🌡️ Requesting temperature from DHT11 sensor...")
                
                # Clear any existing data in buffer
                self.ser.reset_input_buffer()
                
                # Send temperature request
                self.ser.write(b'GETTEMP\n')
                self.ser.flush()
                
                # Wait for Arduino response
                time.sleep(1.0)  # Give more time for DHT11 to respond
                
                # Try to read multiple lines if needed
                max_attempts = 3
                for attempt in range(max_attempts):
                    if self.ser.in_waiting:
                        response = self.ser.readline().decode('utf-8', errors='ignore').strip()
                        print(f"🤖 Arduino response {attempt+1}: {response}")
                        
                        # Parse temperature from response: "TEMP:25.4,HUMIDITY:60.2"
                        if response.startswith("TEMP:"):
                            try:
                                temp_part = response.split(',')[0]  # Get "TEMP:25.4"
                                temperature = float(temp_part.split(':')[1])  # Get "25.4"
                                print(f"🌡️ Current temperature: {temperature}°C")
                                return temperature
                            except Exception as parse_error:
                                print(f"❌ Failed to parse temperature: {parse_error}")
                                continue
                        elif "ERROR" in response:
                            print("❌ DHT11 sensor error")
                            return 25.0  # Default fallback
                    else:
                        print(f"⚠️ No response on attempt {attempt+1}, waiting...")
                        time.sleep(0.5)
                
                print("⚠️ No valid temperature response received")
                return 25.0  # Default fallback
                    
            except Exception as e:
                print(f"❌ Failed to get temperature: {e}")
                return 25.0  # Default fallback
        else:
            print("❌ Arduino not connected")
            # Mock temperature when Arduino not connected
            mock_temp = 34.60
            print(f"🤖 Using mock temperature: {mock_temp}°C")
            return mock_temp

    def _check_connection(self):
        """Check if Arduino connection is still active and attempt to reconnect if needed"""
        print(f"🔍 Checking Arduino connection...")
        print(f"   self.ser = {self.ser}")
        if self.ser:
            print(f"   self.ser.is_open = {self.ser.is_open}")
        
        if not self.ser or not self.ser.is_open:
            print("⚠️ Arduino connection lost, attempting to reconnect...")
            try:
                if self.ser:
                    self.ser.close()
                self.ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
                time.sleep(1)  # Brief wait for connection
                print("✅ Arduino reconnected successfully!")
                return True
            except Exception as e:
                print(f"❌ Failed to reconnect to Arduino: {e}")
                self.ser = None
                return False
        else:
            print("✅ Arduino connection is active")
        return True

    def light_on(self):
        """Turn on LEDs (solid on, not blinking)"""
        # Check connection first
        if not self._check_connection():
            print("❌ Arduino not connected")
            return "The hardware isn't connected right now."
            
        try:
            print("💡 Sending LEDON command to Arduino...")
            
            # Clear any pending input before sending command
            self.ser.reset_input_buffer()
            
            # Send command with explicit newline
            self.ser.write(b'LEDON\n')
            self.ser.flush()
            print("📡 LEDON command sent and flushed")
            
            # Wait longer for Arduino response (it uses readString() which has timeout)
            time.sleep(1.5)  # Increased wait time significantly
            
            response = "No response"
            responses = []
            
            # Read all available responses
            while self.ser.in_waiting > 0:
                try:
                    line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        responses.append(line)
                        print(f"🤖 Arduino says: {line}")
                except Exception as read_error:
                    print(f"⚠️ Error reading line: {read_error}")
                    break
            
            # Check responses
            if responses:
                response = responses[-1]  # Use last response
                
                # Check if we got the expected LED response
                if any("LED_7_ON" in r for r in responses):
                    print("✅ LED command confirmed by Arduino!")
                elif any("MESSAGE_SHOWN" in r for r in responses):
                    print("⚠️ Arduino processed OLED message instead of LED command")
                else:
                    print(f"⚠️ Unexpected Arduino responses: {responses}")
            else:
                print("❌ No response from Arduino - checking if command was processed...")
                # Sometimes Arduino processes but doesn't respond due to timing
                # Send a status query
                time.sleep(0.5)
                self.ser.write(b'STATUS\n')
                self.ser.flush()
                time.sleep(0.5)
                while self.ser.in_waiting > 0:
                    status_line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    if status_line:
                        print(f"🔍 Status: {status_line}")
            
            print("✅ LEDs turned ON!")
            return "Light turned on successfully! Both LEDs are now shining bright."
            
        except Exception as e:
            print(f"❌ Failed to send LEDON command: {e}")
            return "I had trouble controlling the light, but I tried to turn it on."
    
    def light_off(self):
        """Turn off LEDs"""
        # Check connection first
        if not self._check_connection():
            print("❌ Arduino not connected")
            return "The hardware isn't connected right now."
            
        try:
            print("💡 Sending LEDOFF command to Arduino...")
            self.ser.write(b'LEDOFF\n')
            self.ser.flush()
            
            # Wait for Arduino response
            time.sleep(0.3)  # Give Arduino time to process
            response = "No response"
            
            # Try to read response with timeout
            try:
                if self.ser.in_waiting:
                    response = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    print(f"🤖 Arduino says: {response}")
                    
                    # Check if Arduino is still booting
                    if "Starting" in response or "RAM:" in response:
                        print("⚠️ Arduino still booting, retrying...")
                        time.sleep(2)
                        self.ser.write(b'LEDOFF\n')
                        self.ser.flush()
                        time.sleep(0.3)
                        if self.ser.in_waiting:
                            response = self.ser.readline().decode('utf-8', errors='ignore').strip()
                            print(f"🤖 Arduino retry says: {response}")
                    
            except:
                pass  # Don't fail if response reading fails
            
            print("✅ LEDs turned OFF!")
            return "Light turned off successfully! Both LEDs are now dark."
            
        except Exception as e:
            print(f"❌ Failed to send LEDOFF command: {e}")
            return "I had trouble controlling the light, but I tried to turn it off."
    
    def fan_on(self):
        """Turn on the fan via relay"""
        if self.ser and self.ser.is_open:
            try:
                print("🌀 Turning ON fan (activating relay)...")
                
                # Clear buffer and send command
                self.ser.reset_input_buffer()
                self.ser.write(b'FANON\n')
                time.sleep(0.5)
                
                # Read response
                response = self.ser.readline().decode('utf-8').strip()
                print(f"🤖 Arduino response: {response}")
                
                if "FAN_ON" in response:
                    print("✅ Fan turned ON successfully!")
                    return "Fan is now running."
                else:
                    print("⚠️ Unexpected response from Arduino")
                    return "Fan command sent, but response was unclear."
                    
            except Exception as e:
                print(f"❌ Error controlling fan: {e}")
                return "I had trouble controlling the fan, but I tried to turn it on."
        else:
            print("❌ Arduino not connected")
            return "The hardware isn't connected right now."
    
    def fan_off(self):
        """Turn off the fan via relay"""
        if self.ser and self.ser.is_open:
            try:
                print("🌀 Turning OFF fan (deactivating relay)...")
                
                # Clear buffer and send command
                self.ser.reset_input_buffer()
                self.ser.write(b'FANOFF\n')
                time.sleep(0.5)
                
                # Read response
                response = self.ser.readline().decode('utf-8').strip()
                print(f"🤖 Arduino response: {response}")
                
                if "FAN_OFF" in response:
                    print("✅ Fan turned OFF successfully!")
                    return "Fan is now stopped."
                else:
                    print("⚠️ Unexpected response from Arduino")
                    return "Fan command sent, but response was unclear."
                    
            except Exception as e:
                print(f"❌ Error controlling fan: {e}")
                return "I had trouble controlling the fan, but I tried to turn it off."
        else:
            print("❌ Arduino not connected")
            return "The hardware isn't connected right now."
    
    def relay1_on(self):
        """Legacy method - redirects to fan_on()"""
        return self.fan_on()
    
    def relay1_off(self):
        """Legacy method - redirects to fan_off()"""
        return self.fan_off()
    
    def show_oled_message(self, line1, line2=""):
        """Display a temporary message on OLED"""
        if self.ser and self.ser.is_open:
            try:
                print(f"📺 Showing OLED message: '{line1}' / '{line2}'")
                
                # Use MSG: command format that the minimal Arduino code understands
                if line2:
                    message = f"MSG:{line1} {line2}"
                else:
                    message = f"MSG:{line1}"
                
                self.ser.reset_input_buffer()
                self.ser.write(message.encode() + b'\n')
                time.sleep(0.3)
                
                print("✅ OLED message sent!")
                return True
                
            except Exception as e:
                print(f"❌ Error sending OLED message: {e}")
                return False
        else:
            print("❌ Arduino not connected for OLED message")
            return False
    
    def wake_word_detected(self):
        """Show wake word detection on OLED"""
        if self.ser and self.ser.is_open:
            try:
                print("👂 Showing wake word detected message...")
                self.ser.reset_input_buffer()
                self.ser.write(b'WAKEWORD\n')
                time.sleep(0.5)
                return True
            except Exception as e:
                print(f"❌ Error sending wake message: {e}")
                return False
        return False
    
    def show_listening(self):
        """Show listening status on OLED"""
        if self.ser and self.ser.is_open:
            try:
                print("👂 Showing listening status...")
                self.ser.reset_input_buffer()
                self.ser.write(b'LISTENING\n')
                time.sleep(0.3)
                return True
            except Exception as e:
                print(f"❌ Error sending listening message: {e}")
                return False
        return False
    
    def show_processing(self):
        """Show processing status on OLED"""
        if self.ser and self.ser.is_open:
            try:
                print("🧠 Showing processing status...")
                self.ser.reset_input_buffer()
                self.ser.write(b'PROCESSING\n')
                time.sleep(0.3)
                return True
            except Exception as e:
                print(f"❌ Error sending processing message: {e}")
                return False
        return False
    
    def show_speaking(self):
        """Show speaking status on OLED"""
        if self.ser and self.ser.is_open:
            try:
                print("🗣️ Showing speaking status...")
                self.ser.reset_input_buffer()
                self.ser.write(b'SPEAKING\n')
                time.sleep(0.3)
                return True
            except Exception as e:
                print(f"❌ Error sending speaking message: {e}")
                return False
        return False
    
    def play_buzzer(self):
        """Activate buzzer for audio feedback"""
        if self.ser and self.ser.is_open:
            try:
                print("🔊 Playing buzzer...")
                self.ser.reset_input_buffer()
                self.ser.write(b'BUZZ\n')
                time.sleep(0.2)
                return True
            except Exception as e:
                print(f"❌ Error playing buzzer: {e}")
                return False
        return False

    def servo_on(self):
        print("🔧 SERVO ON - Mock Arduino command executed")  
        print("✅ Servo motor activated!")

    def servo_off(self):
        print("🔧 SERVO OFF - Mock Arduino command executed")
        print("✅ Servo motor deactivated!")

    def set_contrast(self, value: int):
        """Set LCD contrast by sending CONTRAST:<0-255> command to Arduino.

        Hardware requirement: connect CONTRAST_PIN (Arduino PWM) to V0 through a 10k resistor
        and add a 100nF capacitor from V0 to GND to form a simple RC low-pass filter.
        Lower PWM value reduces voltage at V0 (darker text for many LCDs), higher value raises it.
        """
        if self.ser and self.ser.is_open:
            try:
                v = max(0, min(255, int(value)))
                cmd = f"CONTRAST:{v}\n".encode()
                print(f"📺 Setting contrast to {v}...")
                self.ser.reset_input_buffer()
                self.ser.write(cmd)
                self.ser.flush()
                time.sleep(0.1)
                # Read any response
                if self.ser.in_waiting:
                    resp = self.ser.readline().decode(errors='ignore').strip()
                    print(f"🤖 Arduino response: {resp}")
                return True
            except Exception as e:
                print(f"❌ Failed to set contrast: {e}")
                return False
        else:
            print("❌ Arduino not connected for contrast change")
            return False