import json
from .flight_system import TelemetryData
from typing import List, Dict

class FlightRecorder:
    """Records telemetry data for post-flight analysis."""

    def __init__(self):
        self.history: List[TelemetryData] = []

    def log(self, telemetry: TelemetryData):
        """Append a telemetry reading to the history."""
        self.history.append(telemetry)

    def get_history(self) -> List[TelemetryData]:
        return self.history

    def save_to_json(self, filename: str):
        """Saves the flight history to a JSON file."""
        data = []
        for t in self.history:
            data.append({
                "timestamp": t.timestamp,
                "altitude": t.altitude,
                "speed": t.speed,
                "battery": t.battery,
                "heading": t.heading,
                "position_x": t.position_x,
                "position_y": t.position_y,
                "wind_speed": t.wind_speed,
                "wind_direction": t.wind_direction
            })
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        print(f"[RECORDER] Flight data saved to {filename}")


