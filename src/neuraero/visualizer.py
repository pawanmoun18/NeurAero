import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from typing import List
from .flight_system import TelemetryData
from .mission import Mission
from .environment import Environment
import numpy as np

def plot_flight_data(history: List[TelemetryData], mission: Mission = None, environment: Environment = None):
    """
    Generates a dashboard of flight data including a 3D flight path
    and 2D telemetry graphs.
    """
    if not history:
        print("[VISUALIZER] No data to plot.")
        return

    # Extract data
    timestamps = [t.timestamp - history[0].timestamp for t in history]
    x = [t.position_x for t in history]
    y = [t.position_y for t in history]
    z = [t.altitude for t in history]
    battery = [t.battery for t in history]
    speed = [t.speed for t in history]

    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Neuraero Flight Analysis", fontsize=16)

    # 1. 3D Flight Path
    ax1 = fig.add_subplot(2, 2, (1, 3), projection='3d') # Top Row
    ax1.plot(x, y, z, label='Flight Path', color='blue', linewidth=2)
    ax1.scatter(x[-1], y[-1], z[-1], color='red', label='End Position')
    ax1.scatter(x[0], y[0], z[0], color='green', label='Start')

    # Plot Waypoints
    if mission:
        wx = [wp.x for wp in mission.waypoints]
        wy = [wp.y for wp in mission.waypoints]
        wz = [wp.z for wp in mission.waypoints]
        ax1.scatter(wx, wy, wz, color='orange', marker='*', s=100, label='Waypoints')
        
        # Draw lines between waypoints
        ax1.plot(wx, wy, wz, color='orange', linestyle='--', alpha=0.5)

    # Plot Obstacles (Cylinders)
    if environment:
        for obs in environment.obstacles:
            # Create cylinder mesh
            z_mesh = np.linspace(0, obs.height, 10)
            theta_mesh = np.linspace(0, 2*np.pi, 20)
            theta_grid, z_grid = np.meshgrid(theta_mesh, z_mesh)
            x_grid = obs.radius * np.cos(theta_grid) + obs.x
            y_grid = obs.radius * np.sin(theta_grid) + obs.y
            ax1.plot_surface(x_grid, y_grid, z_grid, color='red', alpha=0.3)
            # ax1.text(obs.x, obs.y, obs.height, "Obstacle", color='red')

    ax1.set_xlabel('X Position (m)')
    ax1.set_ylabel('Y Position (m)')
    ax1.set_zlabel('Altitude (m)')
    ax1.set_title('3D Trajectory')
    ax1.legend()

    # 2. Altitude vs Time
    ax2 = fig.add_subplot(2, 2, 2)
    ax2.plot(timestamps, z, color='purple')
    ax2.set_title('Altitude Profile')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('Height (m)')
    ax2.grid(True)

    # 3. Speed vs Time
    ax3 = fig.add_subplot(2, 2, 4)
    ax3.plot(timestamps, speed, color='teal')
    ax3.set_title('Ground Speed')
    ax3.set_xlabel('Time (s)')
    ax3.set_ylabel('Speed (m/s)')
    ax3.grid(True)
    
    plt.tight_layout()
    plt.show()
