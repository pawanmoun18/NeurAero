import os
import urllib.request
import urllib.error
import json
import time
from abc import ABC, abstractmethod

class LLMClient(ABC):
    """Abstract interface for LLM interactions."""
    
    @abstractmethod
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """Sends a prompt to the LLM and returns the text response."""
        pass

class GeminiLLMClient(LLMClient):
    """Client for Google Gemini API."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
        
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        headers = {'Content-Type': 'application/json'}
        # Gemini 1.5 style
        data = {
            "contents": [{
                "parts": [{"text": system_prompt + "\n\n" + user_prompt}]
            }],
            "generationConfig": {
                "response_mime_type": "application/json"
            }
        }
        
        try:
            req = urllib.request.Request(self.url, data=json.dumps(data).encode('utf-8'), headers=headers)
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                # Extract text from Gemini response structure
                return result['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            print(f"[GeminiLLMClient] Error: {e}")
            return json.dumps({"reasoning": "API Error", "command": "HOVER"})

class OpenAILLMClient(LLMClient):
    """Client for OpenAI API (GPT-4/3.5)."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.url = "https://api.openai.com/v1/chat/completions"
        
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        data = {
            "model": "gpt-4o", # Or gpt-3.5-turbo
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"}
        }
        
        try:
            req = urllib.request.Request(self.url, data=json.dumps(data).encode('utf-8'), headers=headers)
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['choices'][0]['message']['content']
        except Exception as e:
            print(f"[OpenAILLMClient] Error: {e}")
            return json.dumps({"reasoning": "API Error", "command": "HOVER"})

class MockLLMClient(LLMClient):
    """
    Simulates an LLM for testing purposes without API costs.
    It returns structured JSON responses based on logic.
    """
    
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        # Simulate network latency
        time.sleep(0.3)
        
        try:
            # Parse Context: "Current Context: {...}"
            json_start = user_prompt.find("{")
            json_end = user_prompt.rfind("}") + 1
            json_str = user_prompt[json_start:json_end]
            context = json.loads(json_str)
            
            telemetry = context.get("telemetry", {})
            mission = context.get("mission", {})
            environment = context.get("environment", {})
            sys_health = context.get("system_health", {})
            
            # Telemetry Fields
            alt = telemetry.get("altitude", 0)
            heading = telemetry.get("heading", 0)
            px = telemetry.get("position_x", 0)
            py = telemetry.get("position_y", 0)
            battery = telemetry.get("battery", 100)
            motor_health = sys_health.get("motor_health", 1.0)
            
            # Mission Fields
            wp = mission.get("current_waypoint")

            reasoning = "Hovering."
            command = "HOVER"

            # 1. Safety Checks (Critical)
            if battery < 20.0:
                reasoning = "Battery Low (<20%). Landing immediately."
                command = "LAND"
            elif motor_health < 0.5:
                reasoning = "Motor Failure Detected! Emergency Landing."
                command = "LAND"
            
            # 2. Obstacle Avoidance (High Priority)
            elif environment.get("obstacles"):
                # Simple Logic: If any obstacle is within 3m, TURN_LEFT
                closest_dist = 999
                for obs in environment["obstacles"]:
                    # dist is roughly calculated in agent, but let's re-verify or assume agent filtered close ones
                    # Agent sends "visible_obstacles"
                     import math
                     dx = obs['x'] - px
                     dy = obs['y'] - py
                     dist = math.sqrt(dx**2 + dy**2) - obs['radius']
                     closest_dist = min(closest_dist, dist)
                
                if closest_dist < 5.0:
                     reasoning = f"Obstacle detected {closest_dist:.1f}m ahead! Taking evasive action (Turn Left)."
                     command = "TURN_LEFT"
            
            # 3. Mission Navigation
            if command == "HOVER" and wp: # Only proceed if no safety overrides
                # Altitude Check
                alt_diff = wp['z'] - alt
                if abs(alt_diff) > 2.0:
                    if alt_diff > 0:
                         reasoning = f"Climbing to waypoint altitude {wp['z']}m (Curr: {alt:.1f}m)."
                         command = "THROTTLE_UP"
                    else:
                         reasoning = f"Descending to waypoint altitude {wp['z']}m (Curr: {alt:.1f}m)."
                         command = "THROTTLE_DOWN"
                else:
                    # Navigation Logic (Horizontal)
                    import math
                    dx = wp['x'] - px
                    dy = wp['y'] - py
                    dist_xy = math.sqrt(dx**2+dy**2)
                    
                    if dist_xy < 2.0:
                         reasoning = "Arrived at waypoint coordinates. Stabilizing."
                         command = "HOVER"
                    else:
                        target_heading = math.degrees(math.atan2(dx, dy)) % 360
                        
                        # Heading check
                        diff = (target_heading - heading + 180) % 360 - 180
                        
                        if abs(diff) > 20:
                            if diff < 0:
                                reasoning = f"Turning Left to {target_heading:.1f}"
                                command = "TURN_LEFT"
                            else:
                                reasoning = f"Turning Right to {target_heading:.1f}"
                                command = "TURN_RIGHT"
                        elif abs(diff) > 5:
                             if diff < 0: command = "TURN_LEFT"
                             else: command = "TURN_RIGHT"
                             reasoning = f"Fine heading adjustment to {target_heading:.1f}."
                        else:
                            reasoning = f"Moving towards waypoint. Dist: {dist_xy:.1f}m"
                            command = "MOVE_FORWARD"
                    
            elif alt < 5.0 and command not in ["LAND", "THROTTLE_UP"]:
                # Fallback Safety
                reasoning = f"Altitude {alt:.1f}m too low. Climbing."
                command = "THROTTLE_UP"
            elif alt > 50.0 and command != "THROTTLE_DOWN":
                reasoning = f"Altitude {alt:.1f}m too high. Descending."
                command = "THROTTLE_DOWN"
            elif not wp and command == "HOVER":
                reasoning = "No active waypoint. Loitering."
                command = "HOVER"

        except Exception as e:
            reasoning = f"Error parsing context: {e}"
            command = "HOVER"
            
        return json.dumps({
            "reasoning": reasoning,
            "command": command
        })

def get_llm_client() -> LLMClient:
    """Factory function to get the appropriate LLM client."""
    google_key = os.environ.get("GOOGLE_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")
    
    if google_key:
        print("[System] Using Google Gemini API")
        return GeminiLLMClient(google_key)
    elif openai_key:
        print("[System] Using OpenAI API")
        return OpenAILLMClient(openai_key)
    else:
        print("[System] No API keys found. Using Mock Simulation.")
        return MockLLMClient()
