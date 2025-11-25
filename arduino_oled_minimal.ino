/*
VESA Arduino Control - Ultra Minimal OLED Version
Absolute minimum memory usage while keeping functionality
*/

#include "DHT.h"
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// OLED display settings
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define SCREEN_ADDRESS 0x3C

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// Pin definitions
const int LED_PIN_7 = 7;
const int LED_PIN_13 = 13;
const int DHT_PIN = 10;
const int RELAY_PIN = 9;
const int BUZZER_PIN = 8;

// DHT sensor
#define DHT_TYPE DHT11
DHT dht(DHT_PIN, DHT_TYPE);

// Minimal variables
unsigned long lastUpdate = 0;
int screen = 0;
bool msgShow = false;
unsigned long msgTime = 0;
float temp = 0;
float hum = 0;

// Memory check
int freeRam() {
  extern int __heap_start, *__brkval; 
  int v; 
  return (int) &v - (__brkval == 0 ? (int) &__heap_start : (int) __brkval); 
}

void setup() {
  Serial.begin(115200);
  Serial.println(F("VESA Starting..."));
  Serial.print(F("RAM: "));
  Serial.println(freeRam());
  
  // Init pins
  pinMode(LED_PIN_7, OUTPUT);
  pinMode(LED_PIN_13, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  
  dht.begin();
  
  // Init OLED with error handling
  if(!display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS)) {
    Serial.println(F("OLED FAILED"));
    // Try to continue without OLED
    while(1) {
      // Blink LED to show system is running
      digitalWrite(LED_PIN_13, HIGH);
      delay(500);
      digitalWrite(LED_PIN_13, LOW);
      delay(500);
      
      // Still process serial commands
      if (Serial.available() > 0) {
        String cmd = Serial.readString();
        cmd.trim();
        processCommand(cmd);
      }
    }
  }
  
  Serial.println(F("OLED OK"));
  beep(); // Boot beep
  Serial.print(F("RAM: "));
  Serial.println(freeRam());
  
  // Simple boot screen
  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(15, 20);
  display.print(F("AURALINK"));
  display.display();
  delay(2000);
  
  Serial.println(F("Ready!"));
}

void loop() {
  // Process commands
  if (Serial.available() > 0) {
    String cmd = Serial.readString();
    cmd.trim();
    processCommand(cmd);
  }
  
  // Update temp every 5 seconds
  if (millis() - lastUpdate > 5000) {
    hum = dht.readHumidity();
    temp = dht.readTemperature();
    if (isnan(hum) || isnan(temp)) {
      temp = 0;
      hum = 0;
    }
    
    // Update display only if no message showing
    if (!msgShow) {
      updateScreen();
    }
    
    lastUpdate = millis();
    screen = (screen + 1) % 2; // Only 2 screens
  }
  
  // Clear message
  if (msgShow && millis() - msgTime > 3000) {
    msgShow = false;
  }
}

void updateScreen() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  
  if (screen == 0) {
    // Temperature screen
    display.setCursor(0, 6);
    display.println(F("====== SENSOR ======="));

    display.setCursor(0, 17);
    display.print(F("TEMP: "));
    display.print(temp, 1);
    display.println(F(" C"));
    
    display.setCursor(0, 26);
    display.print(F("HUM:  "));
    display.print(hum, 1);
    display.println(F(" %"));

    display.setCursor(0, 35);
    display.println(F("====== SYSTEM ======"));
    
    display.setCursor(0, 45);
    display.print(F("RAM:  "));
    display.println(freeRam());
    
    display.setCursor(0, 55);
    display.print(F("Time: "));
    display.println(millis()/1000);
  } else {
    // Status screen
    display.setCursor(0, 8);
    display.println(F("====== STATUS ======"));
    
    display.setCursor(0, 17);
    display.print(F("LED7:  "));
    display.println(digitalRead(LED_PIN_7) ? F("ON") : F("OFF"));
    
    display.setCursor(0, 26);
    display.print(F("LED13: "));
    display.println(digitalRead(LED_PIN_13) ? F("ON") : F("OFF"));
    
    display.setCursor(0, 35);
    display.print(F("FAN:   "));
    display.println(digitalRead(RELAY_PIN) ? F("ON") : F("OFF"));
    
    display.setCursor(0, 55);
    display.println(F("Voice: Ready"));
  }
  
  display.display();
}

void processCommand(String cmd) {
  msgShow = true;
  msgTime = millis();
  
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println(F("CMD:"));
  display.setCursor(0, 15);
  
  if (cmd == "LEDON") {
    digitalWrite(LED_PIN_7, HIGH);
    display.println(F("LED7 ON"));
    Serial.println(F("LED_7_ON"));
  }
  else if (cmd == "LEDOFF") {
    digitalWrite(LED_PIN_7, LOW);
    display.println(F("LED7 OFF"));
    Serial.println(F("LED_7_OFF"));
  }
  else if (cmd == "LED13ON") {
    digitalWrite(LED_PIN_13, HIGH);
    display.println(F("LED13 ON"));
    Serial.println(F("LED_13_ON"));
  }
  else if (cmd == "LED13OFF") {
    digitalWrite(LED_PIN_13, LOW);
    display.println(F("LED13 OFF"));
    Serial.println(F("LED_13_OFF"));
  }
  else if (cmd == "FANON") {
    digitalWrite(RELAY_PIN, HIGH);
    display.println(F("FAN ON"));
    beep();
    Serial.println(F("FAN_ON"));
  }
  else if (cmd == "FANOFF") {
    digitalWrite(RELAY_PIN, LOW);
    display.println(F("FAN OFF"));
    beep();
    Serial.println(F("FAN_OFF"));
  }
  else if (cmd == "GETTEMP") {
    display.print(F("T:"));
    display.print(temp, 1);
    display.print(F(" H:"));
    display.println(hum, 1);
    Serial.print(F("TEMP:"));
    Serial.print(temp, 1);
    Serial.print(F(",HUMIDITY:"));
    Serial.println(hum, 1);
  }
  else if (cmd == "BUZZ" || cmd == "BEEP") {
    display.println(F("BEEP"));
    beep();
    Serial.println(F("BUZZER_ON"));
  }
  else if (cmd.startsWith("MSG:")) {
    String msg = cmd.substring(4);
    display.println(F("MSG:"));
    display.setCursor(0, 25);
    display.println(msg);
    Serial.println(F("MESSAGE_SHOWN"));
  }
  else if (cmd == "WAKEWORD") {
    display.println(F("WAKE WORD"));
    display.setCursor(0, 25);
    display.println(F("DETECTED!"));
    display.setCursor(0, 40);
    display.println(F("Listening..."));
    beep(); // Audio feedback
    Serial.println(F("WAKEWORD_SHOWN"));
  }
  else if (cmd == "LISTENING") {
    display.println(F("LISTENING"));
    display.setCursor(0, 25);
    display.println(F("Speak now..."));
    display.setCursor(0, 40);
    display.println(F("Recording..."));
    Serial.println(F("LISTENING_SHOWN"));
  }
  else if (cmd == "PROCESSING") {
    display.println(F("PROCESSING"));
    display.setCursor(0, 25);
    display.println(F("Thinking..."));
    display.setCursor(0, 40);
    display.println(F("Please wait"));
    Serial.println(F("PROCESSING_SHOWN"));
  }
  else if (cmd == "SPEAKING") {
    display.println(F("SPEAKING"));
    display.setCursor(0, 25);
    display.println(F("Response"));
    display.setCursor(0, 40);
    display.println(F("Ready!"));
    Serial.println(F("SPEAKING_SHOWN"));
  }
  else {
    display.println(F("UNKNOWN"));
    Serial.println(F("UNKNOWN_COMMAND"));
  }
  
  display.display();
}

void beep() {
  // Test pin 8 with digital write instead of tone
  digitalWrite(BUZZER_PIN, HIGH);
  delay(100);
  digitalWrite(BUZZER_PIN, LOW);
  delay(50);
  digitalWrite(BUZZER_PIN, HIGH);
  delay(100);
  digitalWrite(BUZZER_PIN, LOW);
}