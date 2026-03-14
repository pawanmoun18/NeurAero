from dataclasses import dataclass, field
from typing import List
import math

@dataclass
class Obstacle:
    x: float
    y: float
    radius: float
    height: float  # Cylinder height from ground (0)

class Environment:
    """Manages the physical environment including obstacles."""
    
    def __init__(self, obstacles: List[Obstacle] = None):
        self.obstacles = obstacles if obstacles else []
        
    def get_visible_obstacles(self, x: float, y: float, z: float, visibility_range: float = 20.0) -> List[Obstacle]:
        """Returns obstacles within a certain radius of the agent."""
        visible = []
        for obs in self.obstacles:
            # Simple 2D distance check for now
            dist = math.sqrt((x - obs.x)**2 + (y - obs.y)**2)
            if dist <= visibility_range:
                visible.append(obs)
        return visible
