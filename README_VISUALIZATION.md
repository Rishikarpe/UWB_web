# UWB Tag Live Visualization

This system provides real-time visualization of the UWB tag's movement within the room.

## Setup Instructions

### 1. Upload Arduino Code
1. Open `tunedtag copy/tunedtag.ino` in Arduino IDE
2. Select your ESP32 board and COM port
3. Upload the code to your tag device

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install pyserial matplotlib
```

### 3. Configure COM Port
Edit `visualize_tag.py` and change the `SERIAL_PORT` variable to match your Arduino's COM port:
```python
SERIAL_PORT = 'COM3'  # Change to your port (e.g., COM4, COM5, etc.)
```

To find your COM port:
- **Windows**: Check Device Manager → Ports (COM & LPT)
- **Mac/Linux**: Run `ls /dev/tty.*` or `ls /dev/ttyUSB*`

### 4. Run the Visualization
```bash
python visualize_tag.py
```

## Features

- **Real-time position tracking**: Shows tag's current X, Y coordinates
- **Movement trail**: Displays path history (last 100 positions)
- **Room layout**: Visualizes the 5m × 7m room boundaries
- **Anchor positions**: Shows all 4 anchor locations
- **Live updates**: Refreshes every 100ms

## Visualization Elements

- **Red squares**: Anchor positions (A, B, C, D)
- **Blue circle**: Current tag position
- **Blue trail**: Tag's movement history
- **Gray rectangle**: Room boundaries

## Troubleshooting

### Serial Connection Issues
- Make sure Arduino IDE Serial Monitor is **closed** before running the visualizer
- Verify the correct COM port in the script
- Check that the tag is powered and running
- Ensure proper USB cable connection

### No Position Updates
- Verify at least 3 anchors are in range
- Check anchor addresses match in both tag and anchor code
- Monitor Serial output in Arduino IDE first to ensure positions are being calculated

### Installation Issues
If matplotlib installation fails:
```bash
pip install --upgrade pip
pip install matplotlib --user
```

## Customization

### Change Update Rate
Modify the `interval` parameter in `visualize_tag.py`:
```python
ani = FuncAnimation(self.fig, self.update, interval=100, blit=True)
# Change 100 to desired milliseconds (e.g., 50 for faster updates)
```

### Change Trail Length
Modify the trail buffer size:
```python
if len(self.x_data) > 100:  # Change 100 to desired trail length
```

### Adjust Room Dimensions
If your room size differs, update the constants:
```python
ROOM_WIDTH = 5.0   # meters
ROOM_HEIGHT = 7.0  # meters
```

## Tips

- Keep the visualization window open and in focus for smooth updates
- Press Ctrl+C in the terminal to stop the visualization
- The trail helps visualize movement patterns and tracking accuracy
- Position text in top-left shows precise coordinates
