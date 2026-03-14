from flask import Flask, jsonify
import threading
import time

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

# Global state to hold latest simulation data
current_telemetry = {}
status_data = {"reasoning": "Waiting...", "command": "None"}
mission_data = {}
environment_data = {}

@app.route('/telemetry')
def get_telemetry():
    return jsonify({
        "telemetry": current_telemetry,
        "status": status_data
    })

@app.route('/mission')
def get_mission():
    return jsonify({
        "mission": mission_data,
        "environment": environment_data
    })

def update_state(telemetry, mission=None, environment=None, status=None):
    """Updates the global state from the simulation loop."""
    global current_telemetry, mission_data, environment_data, status_data
    if telemetry:
        current_telemetry = telemetry
    if mission:
        mission_data = mission
    if environment:
        environment_data = environment
    if status:
        status_data = status

def run_server():
    """Starts the Flask server in a separate thread."""
    # Disable logging to keep terminal clean
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    app.run(port=5001, debug=False, use_reloader=False)

def start_dashboard_server():
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    print("[SERVER] Dashboard bridge started at http://localhost:5001")
