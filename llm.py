from langchain_ollama import OllamaLLM # type: ignore
from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType
import json
from typing import Optional  
from pydantic import BaseModel, Field  # Use native pydantic v2

#tools section
from tools.temp import Arduino

class agent:
    """Agent class to handle the agent initialization and tools"""

    #Tools Input Structures
    class TemperatureCheckInput(BaseModel):
        room: str = Field(..., description="Name of the room to check temperature")

    class WeatherDataInput(BaseModel):
        location: str = Field("chennai", description="Name of the city or location (default: chennai)")

    class SmartHomeInput(BaseModel):
        command: str = Field(..., description="Smart home command in format 'device action' (e.g., 'light on', 'fan off')")

    def __init__(self, model="gemma3:4b", arduino_instance=None):
        self.arduino = arduino_instance
        self.model = self._initalize_model(model)
        self.tools = self._initialize_tools()
        self.agent = self._initialize_agent()

    def _initalize_model(self,model="gemma3:latest"):
        return OllamaLLM(model=model)

    def _initialize_tools(self):
        # Temp tool - no parameters needed but handle if passed
        def temp_check(*args, **kwargs) -> str:
            """Gets the current room temperature"""
            result = self.arduino.temp() if self.arduino else "Arduino not connected"
            return result

        # Weather tool
        def weather_check(*args, **kwargs) -> str:
            """Gets current weather information"""
            from RAG.rag import get_weather_data
            weather_data = get_weather_data()
            return str(weather_data)

        # Light control tool
        def light_control(command: str) -> str:
            """Controls lights - pass 'on' or 'off'"""
            if "on" in command:
                result = self.arduino.light_on() if self.arduino else "Arduino not connected"
                return result
            elif "off" in command:
                result = self.arduino.light_off() if self.arduino else "Arduino not connected" 
                return result
            else:
                return "Please specify 'on' or 'off' for light"

        # Fan control tool  
        def fan_control(command: str) -> str:
            """Controls fan - pass 'on' or 'off'"""
            if "on" in command:
                result = self.arduino.fan_on() if self.arduino else "Arduino not connected"
                return result
            elif "off" in command:
                result = self.arduino.fan_off() if self.arduino else "Arduino not connected"
                return result
            else:
                return "Please specify 'on' or 'off' for fan"

        # Time tool - no parameters but handle if passed
        def time_check(*args, **kwargs) -> str:
            """Gets current date and time"""
            from datetime import datetime
            current_time = datetime.now()
            formatted_time = current_time.strftime("%A, %B %d, %Y at %I:%M %p")
            return f"The current time is {formatted_time}"
        
        # Create tools using Tool class for explicit control
        tools = [
            Tool(
                name="temperature_check",
                description="Gets the current room temperature",
                func=temp_check
            ),
            Tool(
                name="weather_check", 
                description="Gets current weather information",
                func=weather_check
            ),
            Tool(
                name="light_control",
                description="Controls lights - pass 'on' or 'off'",
                func=light_control
            ),
            Tool(
                name="fan_control",
                description="Controls fan - pass 'on' or 'off'", 
                func=fan_control
            ),
            Tool(
                name="time_check",
                description="Gets current date and time",
                func=time_check
            )
        ]
        
        return tools

    def _initialize_agent(self):
        # Use default ReAct prompt for clean formatting - no custom template
        return initialize_agent(
                tools=self.tools,
                llm=self.model,
                agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                verbose=True,
                handle_parsing_errors=True,
                return_intermediate_steps=True
            )

    def get_response(self, input_text: str):
        try:
            print(f"🎯 Agent processing: {input_text}")
            print("=" * 60)
            
            output = self.agent.invoke({"input": input_text})
            
            print("🔧 Raw Agent Output:")
            print(output)
            print("=" * 60)
            
            # Display intermediate steps (shows clean ReAct format)
            if 'intermediate_steps' in output:
                print("📋 Agent Steps:")
                for i, (action, observation) in enumerate(output['intermediate_steps']):
                    print(f"Step {i+1}:")
                    print(f"  Action: {action.tool}")
                    print(f"  Input: {action.tool_input}")
                    print(f"  Output: {observation}")
                    print("-" * 40)
            
            # Parse the output to get the response text
            return output['output']
        except Exception as e:
            print(f"❌ Agent error: {str(e)}")
            return {"response": f"Error processing request: {str(e)}"}