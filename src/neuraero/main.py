import time
import random
from neuraero.flight_system import SimulatedFlightController, FlightCommand
from neuraero.cognitive_agent import NeuraeroAgent
from neuraero.mission import Mission, Waypoint
from neuraero.recorder import FlightRecorder
from neuraero.visualizer import plot_flight_data
from neuraero.environment import Environment, Obstacle
from neuraero.dashboard_server import start_dashboard_server, update_state
from dataclasses import asdict

def main():
    print("Initializing Neuraero Simulation...")
    
    # 1. Setup Mission
    mission = Mission(waypoints=[
        Waypoint(x=10, y=10, z=10),
        Waypoint(x=20, y=0, z=10)
    ])

    # 2. Setup Environment (Obstacles)
    environment = Environment(obstacles=[
        Obstacle(x=5, y=5, radius=2.0, height=20.0)
    ])
    
    # 3. Start Dashboard Server
    start_dashboard_server()
    
    # Initial bridge state
    update_state(
        telemetry={},
        mission={"waypoints": [asdict(w) for w in mission.waypoints]},
        environment={"obstacles": [asdict(o) for o in environment.obstacles]},
        status={"reasoning": "Waiting for startup...", "command": "None"}
    )

    controller = SimulatedFlightController(environment=environment)
    agent = NeuraeroAgent(mission=mission, environment=environment)
    recorder = FlightRecorder()

    print("Starting simulation loop (press Ctrl+C to stop)...")
    try:
        while True:
            # 1. Get telemetry
            telemetry = controller.get_telemetry()
            
            # 2. Agent decision
            command = agent.process_telemetry(telemetry)

            # 3. Update Dashboard State
            update_state(
                telemetry=asdict(telemetry),
                status={
                    "reasoning": agent.latest_reasoning,
                    "command": command.name
                }
            )

            # 4. Log Data
            recorder.log(telemetry)

            # 5. Execute command
            if not telemetry.is_crashed:
                controller.execute_command(command)
            else:
                print(f"[SIMULATION] Drone is CRASHED at ({telemetry.position_x:.1f}, {telemetry.position_y:.1f}). Stopping mission.")
                time.sleep(1) # Wait a bit before ending or just hover in crashed state
                break

            # Simulation step delay
            time.sleep(0.1)

            # End condition for simulation
            if command == FlightCommand.LAND and telemetry.altitude <= 0.1:
                print("Simulation Ended: Landed Safely.")
                break
                
            if telemetry.battery <= 0:
                print("Simulation Ended: Battery Depleted.")
                break
            
    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")
    
    # Post-Flight Analysis
    print("\n--- Mission Debrief ---")
    recorder.save_to_json("flight_log.json")
    print("Launching Visualizer...")
    plot_flight_data(recorder.get_history(), mission, environment)

if __name__ == "__main__":
    main()
