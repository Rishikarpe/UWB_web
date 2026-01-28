"""
UWB Tag Web Visualizer
Real-time web-based visualization of tag movement
"""

import serial
import serial.tools.list_ports
from flask import Flask, render_template, jsonify
from flask_cors import CORS
import threading
import time
import sys

# Configuration
SERIAL_PORT = 'COM11'
BAUD_RATE = 115200

app = Flask(__name__)
CORS(app)

# Global variables for position data
current_position = {'x': 0, 'y': 0, 'timestamp': time.time()}
position_history = []
serial_connection = None
running = True

def connect_serial():
    """Connect to serial port"""
    global serial_connection
    try:
        serial_connection = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        print(f"✓ Connected to {SERIAL_PORT}")
        return True
    except Exception as e:
        print(f"✗ Error connecting to serial port: {e}")
        print("\nAvailable ports:")
        ports = serial.tools.list_ports.comports()
        for port in ports:
            print(f"  {port.device}")
        return False

def read_serial_data():
    """Background thread to read serial data"""
    global current_position, position_history, running
    
    while running:
        try:
            if serial_connection and serial_connection.in_waiting:
                line = serial_connection.readline().decode('utf-8', errors='ignore').strip()
                
                # Debug: print all received lines
                if line:
                    print(f"[SERIAL] {line}")
                
                # Look for POS:x,y format
                if line.startswith('POS:'):
                    coords = line[4:].split(',')
                    if len(coords) == 2:
                        x = float(coords[0])
                        y = float(coords[1])
                        
                        current_position = {
                            'x': x,
                            'y': y,
                            'timestamp': time.time()
                        }
                        
                        position_history.append({'x': x, 'y': y})
                        
                        # Keep only last 100 positions
                        if len(position_history) > 100:
                            position_history.pop(0)
                        
                        print(f"✓ Position updated: X={x:.2f}m, Y={y:.2f}m")
        except Exception as e:
            print(f"Error reading serial: {e}")
        
        time.sleep(0.05)  # 50ms delay

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/position')
def get_position():
    """API endpoint to get current position"""
    return jsonify({
        'current': current_position,
        'history': position_history[-50:]  # Last 50 positions
    })

@app.route('/status')
def get_status():
    """API endpoint to get connection status"""
    return jsonify({
        'connected': serial_connection is not None and serial_connection.is_open,
        'port': SERIAL_PORT,
        'baud': BAUD_RATE
    })

@app.route('/favicon.ico')
def favicon():
    """Handle favicon request"""
    return '', 204

if __name__ == "__main__":
    print("=" * 50)
    print("UWB Tag Web Visualizer")
    print("=" * 50)
    
    if not connect_serial():
        print("\nFailed to connect to serial port. Exiting...")
        sys.exit(1)
    
    # Start serial reading thread
    serial_thread = threading.Thread(target=read_serial_data, daemon=True)
    serial_thread.start()
    
    print("\n" + "=" * 50)
    print("Web server starting...")
    print("Open your browser and go to:")
    print("  http://localhost:5000")
    print("=" * 50)
    print("\nPress Ctrl+C to stop\n")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\nStopping...")
        running = False
        if serial_connection:
            serial_connection.close()
