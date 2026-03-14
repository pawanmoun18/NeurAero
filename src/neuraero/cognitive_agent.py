from .flight_system import TelemetryData, FlightCommand
from .llm_client import LLMClient, get_llm_client
from .prompts import SYSTEM_PROMPT
from .mission import Mission
from .environment import Environment
import json

class NeuraeroAgent:
    """Cognitive agent for autonomous flight decisions using an LLM."""

    def __init__(self, name: str = "Neuraero Alpha", llm_client: LLMClient = None, mission: Mission = None, environment: Environment = None):
        self.name = name
        self.log = []
        self.mission = mission
        self.environment = environment
        self.latest_reasoning = "Initializing..."
        # Default to factory client if none provided
        self.llm_client = llm_client if llm_client else get_llm_client()

    def process_telemetry(self, telemetry: TelemetryData) -> FlightCommand:
        """
        Analyzes telemetry data and decides on the next flight command using the LLM.
        """
        self.log.append(telemetry)
        
        # Check mission status if active
        current_wp_dict = None
        if self.mission:
            # Check if we reached the waypoint
            if self.mission.check_waypoint_reached(telemetry.position_x, telemetry.position_y, telemetry.altitude):
                print(f"[{self.name}] Waypoint Reached! Moving to next.")
            
            if self.mission.is_complete:
                 print(f"[{self.name}] Mission Complete! Landing.")
                 return FlightCommand.LAND
            
            wp = self.mission.current_waypoint
            if wp:
                current_wp_dict = {"x": wp.x, "y": wp.y, "z": wp.z}

        # Scan for Obstacles
        visible_obstacles = []
        if self.environment:
            obstacles = self.environment.get_visible_obstacles(telemetry.position_x, telemetry.position_y, telemetry.altitude)
            for obs in obstacles:
                visible_obstacles.append({
                    "x": obs.x, "y": obs.y, "radius": obs.radius, "height": obs.height
                })

        # 1. Format Context for the LLM
        context = {
            "telemetry": {
                "altitude": telemetry.altitude,
                "speed": telemetry.speed,
                "battery": telemetry.battery,
                "heading": telemetry.heading,
                "position_x": telemetry.position_x,
                "position_y": telemetry.position_y,
                "wind_speed": telemetry.wind_speed,
                "wind_direction": telemetry.wind_direction
            },
            "mission": {
                "current_waypoint": current_wp_dict
            },
            "environment": {
                "obstacles": visible_obstacles
            },
            "system_health": {
                "motor_health": telemetry.motor_health
            }
        }
        user_prompt = f"Current Context: {json.dumps(context)}"

        # 2. Get Decision from LLM
        try:
            response_str = self.llm_client.generate_response(SYSTEM_PROMPT, user_prompt)
            response_json = json.loads(response_str)
            
            reasoning = response_json.get("reasoning", "No reasoning provided.")
            command_str = response_json.get("command", "HOVER")
            
            self.latest_reasoning = reasoning
            print(f"[{self.name}] Reasoning: {reasoning}")
            
            # Map string command to Enum
            return FlightCommand[command_str]
            
        except Exception as e:
            print(f"[{self.name}] LLM Error: {e}. Defaulting to HOVER.")
            return FlightCommand.HOVER
