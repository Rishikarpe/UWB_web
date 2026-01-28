"""
UWB Tag Position Visualizer
Real-time visualization of tag movement in the room
"""

import serial
import serial.tools.list_ports
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
import re
import sys

# Configuration
SERIAL_PORT = 'COM11'  # Change this to your Arduino's COM port
BAUD_RATE = 115200
ROOM_WIDTH = 5.0  # meters
ROOM_HEIGHT = 7.0  # meters
    
# Anchor positions
anchors = {
    'A': (0.0, 0.0),
    'B': (5.0, 0.0),
    'C': (5.0, 7.0),
    'D': (0.0, 4.0)
}

class TagVisualizer:
    def __init__(self, serial_port, baud_rate):
        try:
            self.ser = serial.Serial(serial_port, baud_rate, timeout=1)
            print(f"Connected to {serial_port}")
        except Exception as e:
            print(f"Error connecting to serial port: {e}")
            print("\nAvailable ports:")
            ports = serial.tools.list_ports.comports()
            for port in ports:
                print(f"  {port.device}")
            sys.exit(1)
        
        self.x_data = []
        self.y_data = []
        self.current_x = 0
        self.current_y = 0
        
        # Set up the plot
        self.fig, self.ax = plt.subplots(figsize=(8, 11))
        self.setup_plot()
        
    def setup_plot(self):
        """Initialize the plot with room layout and anchors"""
        self.ax.clear()
        self.ax.set_xlim(-0.5, ROOM_WIDTH + 0.5)
        self.ax.set_ylim(-0.5, ROOM_HEIGHT + 0.5)
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel('X Position (m)', fontsize=12)
        self.ax.set_ylabel('Y Position (m)', fontsize=12)
        self.ax.set_title('UWB Tag Live Position Tracking', fontsize=14, fontweight='bold')
        
        # Draw room boundary
        room_rect = patches.Rectangle((0, 0), ROOM_WIDTH, ROOM_HEIGHT,
                                     linewidth=2, edgecolor='black',
                                     facecolor='lightgray', alpha=0.2)
        self.ax.add_patch(room_rect)
        
        # Draw anchors
        for name, (x, y) in anchors.items():
            self.ax.plot(x, y, 'rs', markersize=15, label=f'Anchor {name}')
            self.ax.annotate(f'Anchor {name}\n({x}, {y})',
                           xy=(x, y), xytext=(10, 10),
                           textcoords='offset points',
                           fontsize=10, fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
        
        # Initialize tag position marker
        self.tag_marker, = self.ax.plot([], [], 'bo', markersize=12, label='Tag')
        
        # Initialize trail line
        self.trail_line, = self.ax.plot([], [], 'b-', alpha=0.4, linewidth=1)
        
        # Position text
        self.pos_text = self.ax.text(0.02, 0.98, '', transform=self.ax.transAxes,
                                    fontsize=12, verticalalignment='top',
                                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        self.ax.legend(loc='upper right')
        
    def parse_serial_data(self):
        """Read and parse position data from serial port"""
        try:
            if self.ser.in_waiting:
                line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                
                # Debug: print all received lines
                if line:
                    print(f"Received: {line}")
                
                # Look for position data in format: POS:x,y
                if line.startswith('POS:'):
                    coords = line[4:].split(',')
                    if len(coords) == 2:
                        x = float(coords[0])
                        y = float(coords[1])
                        self.current_x = x
                        self.current_y = y
                        self.x_data.append(x)
                        self.y_data.append(y)
                        
                        print(f"✓ Position updated: X={x:.2f}m, Y={y:.2f}m")
                        
                        # Keep only last 100 points for trail
                        if len(self.x_data) > 100:
                            self.x_data.pop(0)
                            self.y_data.pop(0)
                        
                        return True
        except Exception as e:
            print(f"Error reading serial: {e}")
        
        return False
    
    def update(self, frame):
        """Update function for animation"""
        self.parse_serial_data()
        
        # Update tag marker position
        if self.x_data and self.y_data:
            self.tag_marker.set_data([self.current_x], [self.current_y])
            
            # Update trail
            self.trail_line.set_data(self.x_data, self.y_data)
            
            # Update position text
            self.pos_text.set_text(f'Tag Position:\nX: {self.current_x:.2f} m\nY: {self.current_y:.2f} m')
            
            # Force redraw
            self.fig.canvas.draw_idle()
        
        return self.tag_marker, self.trail_line, self.pos_text
    
    def run(self):
        """Start the visualization"""
        print("Starting visualization...")
        print("Press Ctrl+C to stop")
        
        # Create animation with blit=False for more reliable updates
        ani = FuncAnimation(self.fig, self.update, interval=100, blit=False, cache_frame_data=False)
        plt.show()
        
    def close(self):
        """Clean up serial connection"""
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("Serial connection closed")

if __name__ == "__main__":
    print("UWB Tag Position Visualizer")
    print("=" * 40)
    print(f"Room dimensions: {ROOM_WIDTH}m x {ROOM_HEIGHT}m")
    print(f"Serial port: {SERIAL_PORT}")
    print(f"Baud rate: {BAUD_RATE}")
    print("=" * 40)
    
    visualizer = TagVisualizer(SERIAL_PORT, BAUD_RATE)
    
    try:
        visualizer.run()
    except KeyboardInterrupt:
        print("\nStopping visualization...")
    finally:
        visualizer.close()
