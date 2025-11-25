import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
import time
import serial
from typing import Dict, List
import numpy as np

# Configure page
st.set_page_config(
    page_title="VESA Dashboard",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Power consumption constants (in watts)
DEVICE_POWER = {
    "LED_7": 10,      # 10W LED bulb
    "LED_13": 10,     # 10W LED bulb  
    "RELAY": 50,      # 50W Fan
    "BUZZER": 1,      # 1W Buzzer
    "DHT11": 0.5,     # 0.5W Sensor
    "OLED": 2         # 2W Display
}

COST_PER_UNIT = 4.50  # ₹4.50 per kWh

class DeviceController:
    """Handle Arduino communication"""
    
    def __init__(self):
        self.ser = None
        self.connected = False
        # Don't try to connect if Arduino not available
        # self.connect_arduino()
    
    def connect_arduino(self):
        """Connect to Arduino"""
        ports = ['COM5', 'COM4', 'COM3', 'COM6', 'COM7']
        
        for port in ports:
            try:
                self.ser = serial.Serial(port, 115200, timeout=1)
                time.sleep(2)
                self.connected = True
                return True
            except:
                continue
        self.connected = False
        return False
    
    def send_command(self, command: str) -> str:
        """Send command to Arduino"""
        if not self.connected or not self.ser:
            return f"Simulated: {command} executed"
        
        try:
            self.ser.write(f"{command}\n".encode())
            time.sleep(0.5)
            
            if self.ser.in_waiting > 0:
                response = self.ser.readline().decode('utf-8', errors='ignore').strip()
                return response
            return "No response"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def get_status(self) -> Dict:
        """Get device status"""
        if not self.connected:
            # Return simulated status
            return {
                "LED_7": False,
                "LED_13": False,
                "TEMP": 24.5 + np.random.normal(0, 1),
                "HUM": 55.0 + np.random.normal(0, 5),
                "RELAY": False
            }
        
        response = self.send_command("STATUS")
        
        # Parse response: LED7:ON,LED13:OFF,TEMP:25.5,HUM:60.2
        status = {
            "LED_7": False,
            "LED_13": False,
            "TEMP": 25.0,
            "HUM": 60.0,
            "RELAY": False
        }
        
        if "LED7:ON" in response:
            status["LED_7"] = True
        if "LED13:ON" in response:
            status["LED_13"] = True
        if "FAN_ON" in response:
            status["RELAY"] = True
            
        try:
            if "TEMP:" in response:
                temp_str = response.split("TEMP:")[1].split(",")[0]
                status["TEMP"] = float(temp_str)
            if "HUM:" in response:
                hum_str = response.split("HUM:")[1].split(",")[0]
                status["HUM"] = float(hum_str)
        except:
            pass
            
        return status

class DataManager:
    """Handle device usage data and calculations"""
    
    def __init__(self):
        self.data_file = "device_usage.json"
        self.load_data()
    
    def load_data(self):
        """Load existing usage data"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {
                "device_logs": [],
                "temperature_logs": [],
                "usage_summary": {}
            }
    
    def save_data(self):
        """Save usage data"""
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2, default=str)
    
    def log_device_action(self, device: str, action: str, timestamp: datetime = None):
        """Log device on/off action"""
        if not timestamp:
            timestamp = datetime.now()
            
        log_entry = {
            "device": device,
            "action": action,  # "ON" or "OFF"
            "timestamp": timestamp.isoformat(),
            "power_watts": DEVICE_POWER.get(device, 0)
        }
        
        self.data["device_logs"].append(log_entry)
        self.save_data()
    
    def log_temperature(self, temp: float, humidity: float, timestamp: datetime = None):
        """Log temperature and humidity"""
        if not timestamp:
            timestamp = datetime.now()
            
        log_entry = {
            "temperature": temp,
            "humidity": humidity,
            "timestamp": timestamp.isoformat()
        }
        
        self.data["temperature_logs"].append(log_entry)
        self.save_data()
    
    def calculate_device_usage(self) -> Dict:
        """Calculate energy usage and cost for each device"""
        usage_summary = {}
        
        for device in DEVICE_POWER.keys():
            device_logs = [log for log in self.data["device_logs"] if log["device"] == device]
            
            total_hours = 0
            current_on_time = None
            
            for log in sorted(device_logs, key=lambda x: x["timestamp"]):
                if log["action"] == "ON":
                    current_on_time = datetime.fromisoformat(log["timestamp"])
                elif log["action"] == "OFF" and current_on_time:
                    off_time = datetime.fromisoformat(log["timestamp"])
                    duration = (off_time - current_on_time).total_seconds() / 3600
                    total_hours += duration
                    current_on_time = None
            
            # If device is currently on, add time until now
            if current_on_time:
                duration = (datetime.now() - current_on_time).total_seconds() / 3600
                total_hours += duration
            
            power_watts = DEVICE_POWER.get(device, 0)
            energy_kwh = (power_watts * total_hours) / 1000
            cost = energy_kwh * COST_PER_UNIT
            
            usage_summary[device] = {
                "total_hours": round(total_hours, 2),
                "energy_kwh": round(energy_kwh, 4),
                "cost_rupees": round(cost, 2),
                "power_watts": power_watts
            }
        
        return usage_summary
    
    def get_temperature_data(self) -> pd.DataFrame:
        """Get temperature data as DataFrame"""
        if not self.data["temperature_logs"]:
            return pd.DataFrame()
            
        df = pd.DataFrame(self.data["temperature_logs"])
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    
    def generate_sample_data(self):
        """Generate sample data for demonstration"""
        now = datetime.now()
        
        # Clear existing data first
        self.data = {
            "device_logs": [],
            "temperature_logs": [],
            "usage_summary": {}
        }
        
        # Generate sample device logs for the last 24 hours
        for i in range(48):  # Every 30 minutes
            timestamp = now - timedelta(hours=24) + timedelta(minutes=i*30)
            
            # Simulate LED usage patterns (evening/night usage)
            if 18 <= timestamp.hour <= 23:  # Evening lights
                if i % 8 == 0:  # Turn on every 4 hours
                    self.log_device_action("LED_7", "ON", timestamp)
                    self.log_device_action("LED_13", "ON", timestamp + timedelta(minutes=5))
                elif i % 8 == 6:  # Turn off after some time
                    self.log_device_action("LED_7", "OFF", timestamp)
                    self.log_device_action("LED_13", "OFF", timestamp + timedelta(minutes=2))
            
            # Morning lights
            elif 6 <= timestamp.hour <= 8:  # Morning routine
                if i % 12 == 0:
                    self.log_device_action("LED_7", "ON", timestamp)
                elif i % 12 == 4:
                    self.log_device_action("LED_7", "OFF", timestamp)
            
            # Simulate fan usage (afternoon when hot)
            if 12 <= timestamp.hour <= 18 and timestamp.day % 2 == 0:  # Alternate days
                if i % 10 == 0:
                    self.log_device_action("RELAY", "ON", timestamp)
                elif i % 10 == 6:
                    self.log_device_action("RELAY", "OFF", timestamp)
        
        # Generate sample temperature data (every 10 minutes for 24 hours)
        for i in range(144):
            timestamp = now - timedelta(hours=24) + timedelta(minutes=i*10)
            
            # Realistic temperature variation throughout the day
            hour_factor = timestamp.hour
            base_temp = 22 + 8 * np.sin((hour_factor - 6) * np.pi / 12)  # Peak at 2 PM
            temp = base_temp + np.random.normal(0, 1.5)
            
            # Humidity inversely related to temperature
            base_humidity = 70 - 15 * np.sin((hour_factor - 6) * np.pi / 12)
            humidity = base_humidity + np.random.normal(0, 5)
            humidity = max(30, min(90, humidity))  # Keep realistic range
            
            self.log_temperature(temp, humidity, timestamp)
        
        print(f"Generated {len(self.data['device_logs'])} device logs and {len(self.data['temperature_logs'])} temperature readings")

# Initialize components
def get_device_controller():
    return DeviceController()

def get_data_manager():
    return DataManager()

def main():
    # Initialize fresh instances each time
    if 'controller' not in st.session_state:
        st.session_state.controller = get_device_controller()
    if 'data_manager' not in st.session_state:
        st.session_state.data_manager = get_data_manager()
    
    controller = st.session_state.controller
    data_manager = st.session_state.data_manager
    
    # Header
    st.title("🏠 VESA Smart Home Dashboard")
    st.markdown("**Voice Enabled Smart Assistant - Real-time Monitoring & Control**")
    
    # Connection status
    if controller.connected:
        st.success("🟢 Arduino Connected")
    else:
        st.warning("🟡 Arduino Disconnected - Using Simulation Mode")
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🎛️ Device Controls")
        
        # Connection controls
        if st.button("🔌 Try Connect Arduino"):
            if controller.connect_arduino():
                st.success("✅ Arduino Connected!")
                st.rerun()
            else:
                st.error("❌ Arduino Not Found")
        
        st.divider()
        
        # Manual device controls
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("💡 LED 7 ON", key="led7_on"):
                response = controller.send_command("LED7ON")
                data_manager.log_device_action("LED_7", "ON")
                st.success(f"LED 7: {response}")
                st.rerun()
            
            if st.button("💡 LED 13 ON", key="led13_on"):
                response = controller.send_command("LED13ON")
                data_manager.log_device_action("LED_13", "ON")
                st.success(f"LED 13: {response}")
                st.rerun()
                
            if st.button("🌪️ Fan ON", key="fan_on"):
                response = controller.send_command("FANON")
                data_manager.log_device_action("RELAY", "ON")
                st.success(f"Fan: {response}")
                st.rerun()
        
        with col2:
            if st.button("💡 LED 7 OFF", key="led7_off"):
                response = controller.send_command("LED7OFF")
                data_manager.log_device_action("LED_7", "OFF")
                st.success(f"LED 7: {response}")
                st.rerun()
            
            if st.button("💡 LED 13 OFF", key="led13_off"):
                response = controller.send_command("LED13OFF")
                data_manager.log_device_action("LED_13", "OFF")
                st.success(f"LED 13: {response}")
                st.rerun()
                
            if st.button("🌪️ Fan OFF", key="fan_off"):
                response = controller.send_command("FANOFF")
                data_manager.log_device_action("RELAY", "OFF")
                st.success(f"Fan: {response}")
                st.rerun()
        
        st.divider()
        
        # Sample data generator
        if st.button("📊 Generate Sample Data", key="gen_sample"):
            with st.spinner("Generating realistic sample data..."):
                data_manager.generate_sample_data()
            st.success("✅ Sample data generated!")
            st.rerun()
        
        # Refresh button
        if st.button("🔄 Refresh Data", key="refresh"):
            st.rerun()
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox("🔄 Auto-refresh (5s)", value=True)
    
    # Auto-refresh mechanism
    if auto_refresh:
        placeholder = st.empty()
        with placeholder.container():
            st.info("🔄 Auto-refreshing in 5 seconds...")
        time.sleep(5)
        placeholder.empty()
        st.rerun()
    
    # Main dashboard content
    # Get current status
    current_status = controller.get_status()
    data_manager.log_temperature(current_status["TEMP"], current_status["HUM"])
    
    # Device Status Cards
    st.header("📊 Device Status")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        led7_status = "🟢 ON" if current_status["LED_7"] else "🔴 OFF"
        st.metric("LED 7", led7_status, f"{DEVICE_POWER['LED_7']}W")
    
    with col2:
        led13_status = "🟢 ON" if current_status["LED_13"] else "🔴 OFF"
        st.metric("LED 13", led13_status, f"{DEVICE_POWER['LED_13']}W")
    
    with col3:
        fan_status = "🟢 ON" if current_status["RELAY"] else "🔴 OFF"
        st.metric("Fan/Relay", fan_status, f"{DEVICE_POWER['RELAY']}W")
    
    with col4:
        st.metric("Temperature", f"{current_status['TEMP']:.1f}°C", f"{current_status['HUM']:.1f}% RH")
    
    # Charts Section
    st.header("📈 Analytics")
    
    # Get usage data
    usage_data = data_manager.calculate_device_usage()
    temp_data = data_manager.get_temperature_data()
    
    # Chart 1: Energy Usage
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("⚡ Energy Consumption")
        
        if usage_data:
            devices = list(usage_data.keys())
            energy_values = [usage_data[device]['energy_kwh'] for device in devices]
            
            fig_energy = px.bar(
                x=devices,
                y=energy_values,
                title="Energy Usage (kWh)",
                labels={'x': 'Device', 'y': 'Energy (kWh)'}
            )
            fig_energy.update_layout(height=300)
            st.plotly_chart(fig_energy, use_container_width=True)
        else:
            st.info("No energy data available")
    
    with col2:
        st.subheader("💰 Cost Analysis")
        
        if usage_data:
            devices = list(usage_data.keys())
            cost_values = [usage_data[device]['cost_rupees'] for device in devices]
            
            fig_cost = px.pie(
                values=cost_values,
                names=devices,
                title="Cost Distribution (₹)"
            )
            fig_cost.update_layout(height=300)
            st.plotly_chart(fig_cost, use_container_width=True)
        else:
            st.info("No cost data available")
    
    # Chart 2: Temperature Over Time
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🌡️ Temperature Trends")
        
        if not temp_data.empty:
            fig_temp = px.line(
                temp_data,
                x='timestamp',
                y='temperature',
                title="Temperature Over Time"
            )
            fig_temp.update_layout(height=300)
            st.plotly_chart(fig_temp, use_container_width=True)
        else:
            st.info("No temperature data available")
    
    with col2:
        st.subheader("⏱️ Device Runtime")
        
        if usage_data:
            devices = list(usage_data.keys())
            runtime_hours = [usage_data[device]['total_hours'] for device in devices]
            
            fig_runtime = px.bar(
                x=devices,
                y=runtime_hours,
                title="Total Runtime (Hours)",
                labels={'x': 'Device', 'y': 'Hours'}
            )
            fig_runtime.update_layout(height=300)
            st.plotly_chart(fig_runtime, use_container_width=True)
        else:
            st.info("No runtime data available")
    
    # Summary Table
    st.header("📋 Usage Summary")
    
    if usage_data:
        summary_df = pd.DataFrame(usage_data).T
        summary_df = summary_df.round(2)
        summary_df.columns = ['Runtime (hrs)', 'Energy (kWh)', 'Cost (₹)', 'Power (W)']
        
        st.dataframe(summary_df, use_container_width=True)
        
        total_cost = sum([data['cost_rupees'] for data in usage_data.values()])
        total_energy = sum([data['energy_kwh'] for data in usage_data.values()])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Energy", f"{total_energy:.3f} kWh")
        with col2:
            st.metric("Total Cost", f"₹{total_cost:.2f}")
        with col3:
            st.metric("Avg Cost/Day", f"₹{total_cost:.2f}")
    else:
        st.info("No usage data available. Use device controls or generate sample data.")
    
    # DETAILED DEVICE SECTIONS
    st.header("🔍 Detailed Device Analytics")
    
    # Create tabs for each device category
    tab1, tab2, tab3, tab4 = st.tabs(["💡 LED Controls", "🌪️ Fan/Relay", "🌡️ Environment", "📊 Real-time Status"])
    
    with tab1:
        st.subheader("LED Analytics")
        
        if usage_data and ('LED_7' in usage_data or 'LED_13' in usage_data):
            col1, col2 = st.columns(2)
            
            with col1:
                # LED 7 detailed stats
                if 'LED_7' in usage_data:
                    led7_data = usage_data['LED_7']
                    st.metric("LED 7 Runtime", f"{led7_data['total_hours']:.1f} hrs")
                    st.metric("LED 7 Energy", f"{led7_data['energy_kwh']:.3f} kWh")
                    st.metric("LED 7 Cost", f"₹{led7_data['cost_rupees']:.2f}")
                
                # LED usage timeline
                led7_logs = [log for log in data_manager.data['device_logs'] if log['device'] == 'LED_7']
                if led7_logs:
                    led7_df = pd.DataFrame(led7_logs)
                    led7_df['timestamp'] = pd.to_datetime(led7_df['timestamp'])
                    led7_df['status'] = led7_df['action'].map({'ON': 1, 'OFF': 0})
                    
                    fig_led7 = px.line(led7_df, x='timestamp', y='status', 
                                     title='LED 7 Usage Timeline',
                                     labels={'status': 'Status (1=ON, 0=OFF)'})
                    fig_led7.update_layout(height=250)
                    st.plotly_chart(fig_led7, use_container_width=True)
            
            with col2:
                # LED 13 detailed stats
                if 'LED_13' in usage_data:
                    led13_data = usage_data['LED_13']
                    st.metric("LED 13 Runtime", f"{led13_data['total_hours']:.1f} hrs")
                    st.metric("LED 13 Energy", f"{led13_data['energy_kwh']:.3f} kWh")
                    st.metric("LED 13 Cost", f"₹{led13_data['cost_rupees']:.2f}")
                
                # LED 13 usage timeline
                led13_logs = [log for log in data_manager.data['device_logs'] if log['device'] == 'LED_13']
                if led13_logs:
                    led13_df = pd.DataFrame(led13_logs)
                    led13_df['timestamp'] = pd.to_datetime(led13_df['timestamp'])
                    led13_df['status'] = led13_df['action'].map({'ON': 1, 'OFF': 0})
                    
                    fig_led13 = px.line(led13_df, x='timestamp', y='status', 
                                      title='LED 13 Usage Timeline',
                                      labels={'status': 'Status (1=ON, 0=OFF)'})
                    fig_led13.update_layout(height=250)
                    st.plotly_chart(fig_led13, use_container_width=True)
        else:
            st.info("No LED usage data. Generate sample data or use device controls.")
    
    with tab2:
        st.subheader("Fan/Relay Analytics")
        
        if usage_data and 'RELAY' in usage_data:
            relay_data = usage_data['RELAY']
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Fan Runtime", f"{relay_data['total_hours']:.1f} hrs")
                st.metric("Fan Energy", f"{relay_data['energy_kwh']:.3f} kWh")
                st.metric("Fan Cost", f"₹{relay_data['cost_rupees']:.2f}")
                st.metric("Power Rating", f"{relay_data['power_watts']}W")
            
            with col2:
                # Fan usage timeline
                relay_logs = [log for log in data_manager.data['device_logs'] if log['device'] == 'RELAY']
                if relay_logs:
                    relay_df = pd.DataFrame(relay_logs)
                    relay_df['timestamp'] = pd.to_datetime(relay_df['timestamp'])
                    relay_df['status'] = relay_df['action'].map({'ON': 1, 'OFF': 0})
                    
                    fig_relay = px.line(relay_df, x='timestamp', y='status', 
                                      title='Fan Usage Timeline',
                                      labels={'status': 'Status (1=ON, 0=OFF)'})
                    fig_relay.update_layout(height=300)
                    st.plotly_chart(fig_relay, use_container_width=True)
            
            # Fan vs Temperature correlation
            if not temp_data.empty:
                # Get temperature during fan operation times
                st.subheader("🌡️ Fan Usage vs Temperature")
                
                # Create hourly temperature averages
                temp_hourly = temp_data.groupby(temp_data['timestamp'].dt.hour).agg({
                    'temperature': 'mean'
                }).reset_index()
                temp_hourly.columns = ['hour', 'avg_temp']
                
                fig_temp_fan = px.bar(temp_hourly, x='hour', y='avg_temp',
                                    title='Average Temperature by Hour of Day')
                fig_temp_fan.update_layout(height=300)
                st.plotly_chart(fig_temp_fan, use_container_width=True)
        else:
            st.info("No fan usage data. Generate sample data or use device controls.")
    
    with tab3:
        st.subheader("Environmental Monitoring")
        
        if not temp_data.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Temperature statistics
                current_temp = temp_data.iloc[-1]['temperature'] if not temp_data.empty else 25.0
                avg_temp = temp_data['temperature'].mean()
                max_temp = temp_data['temperature'].max()
                min_temp = temp_data['temperature'].min()
                
                st.metric("Current Temperature", f"{current_temp:.1f}°C")
                st.metric("24h Average", f"{avg_temp:.1f}°C")
                st.metric("24h High", f"{max_temp:.1f}°C")
                st.metric("24h Low", f"{min_temp:.1f}°C")
            
            with col2:
                # Humidity statistics
                current_hum = temp_data.iloc[-1]['humidity'] if not temp_data.empty else 60.0
                avg_hum = temp_data['humidity'].mean()
                max_hum = temp_data['humidity'].max()
                min_hum = temp_data['humidity'].min()
                
                st.metric("Current Humidity", f"{current_hum:.1f}%")
                st.metric("24h Average", f"{avg_hum:.1f}%")
                st.metric("24h High", f"{max_hum:.1f}%")
                st.metric("24h Low", f"{min_hum:.1f}%")
            
            # Combined temperature and humidity chart
            st.subheader("🌡️💧 Temperature & Humidity Trends")
            
            fig_env = go.Figure()
            fig_env.add_trace(go.Scatter(x=temp_data['timestamp'], y=temp_data['temperature'], 
                                       name='Temperature (°C)', line=dict(color='red')))
            
            # Add secondary y-axis for humidity
            fig_env.add_trace(go.Scatter(x=temp_data['timestamp'], y=temp_data['humidity'], 
                                       name='Humidity (%)', yaxis='y2', line=dict(color='blue')))
            
            fig_env.update_layout(
                title='Environmental Conditions Over Time',
                xaxis_title='Time',
                yaxis=dict(title='Temperature (°C)', side='left'),
                yaxis2=dict(title='Humidity (%)', side='right', overlaying='y'),
                height=400
            )
            
            st.plotly_chart(fig_env, use_container_width=True)
        else:
            st.info("No environmental data. Generate sample data to see charts.")
    
    with tab4:
        st.subheader("🔴 Live Status Monitor")
        
        # Real-time device status
        current_status = controller.get_status()
        data_manager.log_temperature(current_status["TEMP"], current_status["HUM"])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # LED Status
            st.write("**💡 LED Status**")
            led7_indicator = "🟢 ON" if current_status["LED_7"] else "🔴 OFF"
            led13_indicator = "🟢 ON" if current_status["LED_13"] else "🔴 OFF"
            st.write(f"LED 7: {led7_indicator}")
            st.write(f"LED 13: {led13_indicator}")
        
        with col2:
            # Fan Status
            st.write("**🌪️ Fan Status**")
            fan_indicator = "🟢 ON" if current_status["RELAY"] else "🔴 OFF"
            st.write(f"Fan/Relay: {fan_indicator}")
            st.write(f"Power: {DEVICE_POWER['RELAY']}W")
        
        with col3:
            # Environment Status
            st.write("**🌡️ Environment**")
            st.write(f"Temperature: {current_status['TEMP']:.1f}°C")
            st.write(f"Humidity: {current_status['HUM']:.1f}%")
            
            # Comfort level
            temp = current_status['TEMP']
            if temp < 20:
                comfort = "🥶 Cold"
            elif temp < 24:
                comfort = "😊 Comfortable"
            elif temp < 28:
                comfort = "😅 Warm"
            else:
                comfort = "🥵 Hot"
            st.write(f"Comfort: {comfort}")
        
        # Real-time power consumption
        st.subheader("⚡ Current Power Draw")
        
        current_power = 0
        active_devices = []
        
        if current_status["LED_7"]:
            current_power += DEVICE_POWER["LED_7"]
            active_devices.append("LED 7")
        if current_status["LED_13"]:
            current_power += DEVICE_POWER["LED_13"] 
            active_devices.append("LED 13")
        if current_status["RELAY"]:
            current_power += DEVICE_POWER["RELAY"]
            active_devices.append("Fan")
        
        # Always count DHT11 and OLED as active
        current_power += DEVICE_POWER["DHT11"] + DEVICE_POWER["OLED"]
        active_devices.extend(["DHT11", "OLED"])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Current Power", f"{current_power:.1f}W")
        with col2:
            current_cost_per_hour = (current_power / 1000) * COST_PER_UNIT
            st.metric("Cost/Hour", f"₹{current_cost_per_hour:.3f}")
        with col3:
            st.metric("Active Devices", len(active_devices))
        
        if active_devices:
            st.write("**Active Devices:**", ", ".join(active_devices))

if __name__ == "__main__":
    main()