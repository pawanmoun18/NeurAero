from dataclasses import dataclass, field
from typing import List
import math

@dataclass
class Waypoint:
    x: float
    y: float
    z: float  # Target altitude
    tolerance: float = 2.0  # Distance in meters to consider "reached"

@dataclass
class Mission:
    waypoints: List[Waypoint]
    current_index: int = 0

    @property
    def current_waypoint(self) -> Waypoint:
        if self.current_index < len(self.waypoints):
            return self.waypoints[self.current_index]
        return None

    @property
    def is_complete(self) -> bool:
        return self.current_index >= len(self.waypoints)

    def check_waypoint_reached(self, x: float, y: float, z: float) -> bool:
        """Checks if current waypoint is reached and advances if so."""
        if self.is_complete:
            return True

        target = self.current_waypoint
        # Euclidean distance
        dist = math.sqrt((x - target.x)**2 + (y - target.y)**2 + (z - target.z)**2)
        
        if dist <= target.tolerance:
            print(f"[MISSION] Waypoint {self.current_index} reached!")
            self.current_index += 1
            return True
        return False
