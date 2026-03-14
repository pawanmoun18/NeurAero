from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
import random
import time
import math
from .environment import Environment

class FlightCommand(Enum):
    HOVER = "HOVER"
    THROTTLE_UP = "THROTTLE_UP"     # Increase Altitude
    THROTTLE_DOWN = "THROTTLE_DOWN" # Decrease Altitude
    TURN_LEFT = "TURN_LEFT"         # Yaw Left
    TURN_RIGHT = "TURN_RIGHT"       # Yaw Right
    MOVE_FORWARD = "MOVE_FORWARD"   # Increase Ground Speed
    BRAKE = "BRAKE"                 # Decrease Ground Speed
    LAND = "LAND"

@dataclass
class TelemetryData:
    timestamp: float
    altitude: float  # z (meters)
    speed: float     # ground speed (m/s)
    battery: float   # percentage (0-100)
    heading: float   # degrees (0-360)
    position_x: float # meters
    position_y: float # meters
    wind_speed: float # m/s (from North)
    wind_direction: float # degrees
    motor_health: float # 0.0 to 1.0 (1.0 = healthy)
    is_crashed: bool = False

class FlightController(ABC):
    """Abstract base class for flight controllers."""

    @abstractmethod
    def get_telemetry(self) -> TelemetryData:
        """Retrieve current telemetry data."""
        pass

    @abstractmethod
    def execute_command(self, command: FlightCommand):
        """Execute a flight command."""
        pass
class SimulatedFlightController(FlightController):
    """Simulates a flight controller for testing purposes."""

    def __init__(self, environment: Environment = None):
        self.altitude = 0.0
        self.speed = 0.0
        self.battery = 100.0
        self.heading = 0.0
        self.x = 0.0
        self.y = 0.0
        self.motor_health = 1.0 # 100% healthy
        self.is_crashed = False
        self.environment = environment
        
        # Environmental Factors
        self.wind_speed = random.uniform(0, 5.0)
        self.wind_direction = random.uniform(0, 360)
        
        self.last_update = time.time()

    def get_telemetry(self) -> TelemetryData:
        current_time = time.time()
        dt = current_time - self.last_update
        self.last_update = current_time

        # --- Dynamic Environment Simulation ---
        
        # 1. Wind Gusts (Random Walk)
        # Change wind speed by +/- 0.5 m/s, clamped 0-15
        self.wind_speed += random.uniform(-0.5, 0.5)
        self.wind_speed = max(0.0, min(15.0, self.wind_speed))
        
        # Change wind direction by +/- 5 degrees
        self.wind_direction = (self.wind_direction + random.uniform(-5, 5)) % 360
        
        # 2. System Reliability (Random Failure)
        # 0.1% chance per update of slight motor degradation
        if random.random() < 0.001:
            self.motor_health = max(0.0, self.motor_health - 0.1)
            if self.motor_health < 0.8:
                print(f"[SIMULATION] WARNING: Motor efficiency dropping! Health: {self.motor_health:.0%}")

        # Update Position based on Speed and Heading
        # Apply Motor Health penalty to max speed/thrust efficiency logic if explicitly modeled,
        # but for now we just track it. Speed updates happen in execute_command mostly.
        
        # Heading 0 is North (+y), 90 is East (+x)
        rad_heading = math.radians(self.heading)
        vel_x = self.speed * math.sin(rad_heading)
        vel_y = self.speed * math.cos(rad_heading)
        
        # Apply Wind Drift
        rad_wind = math.radians(self.wind_direction)
        wind_x = self.wind_speed * math.sin(rad_wind + math.pi) 
        wind_y = self.wind_speed * math.cos(rad_wind + math.pi)
        
        self.x += (vel_x + (wind_x * 0.2)) * dt
        self.y += (vel_y + (wind_y * 0.2)) * dt
        
        # 3. Collision Detection
        if self.environment and not self.is_crashed:
            for obs in self.environment.obstacles:
                dist = math.hypot(self.x - obs.x, self.y - obs.y)
                # If within radius AND below obstacle height
                if dist < obs.radius and self.altitude < obs.height:
                    self.is_crashed = True
                    self.speed = 0
                    print(f"[SIMULATION] !!! CRASH DETECTED !!! COLLISION AT ({self.x:.1f}, {self.y:.1f})")

        # Physics simulation: Battery drains faster if motor is damaged (inefficiency)
        drain_rate = 0.1 + ((1.0 - self.motor_health) * 0.5) # Up to 0.5 extra drain
        self.battery = max(0.0, self.battery - (drain_rate * dt) - (0.05 * self.speed * dt))
        
        return TelemetryData(
            timestamp=current_time,
            altitude=self.altitude,
            speed=self.speed,
            battery=self.battery,
            heading=self.heading,
            position_x=self.x,
            position_y=self.y,
            wind_speed=self.wind_speed,
            wind_direction=self.wind_direction,
            motor_health=self.motor_health
        )

    def execute_command(self, command: FlightCommand):
        print(f"[SIMULATION] Executing command: {command.value}")
        if command == FlightCommand.THROTTLE_UP:
            self.altitude += 1.0
        elif command == FlightCommand.THROTTLE_DOWN:
            self.altitude = max(0.0, self.altitude - 1.0)
        elif command == FlightCommand.MOVE_FORWARD:
            self.speed = min(10.0, self.speed + 1.0)
        elif command == FlightCommand.BRAKE:
            self.speed = max(0.0, self.speed - 1.0)    
        elif command == FlightCommand.TURN_LEFT:
            self.heading = (self.heading - 15) % 360
        elif command == FlightCommand.TURN_RIGHT:
            self.heading = (self.heading + 15) % 360
        elif command == FlightCommand.LAND:
            self.altitude = max(0.0, self.altitude - 2.0)
            self.speed = max(0.0, self.speed - 1.0)
        
        self.altitude = max(0.0, self.altitude)
