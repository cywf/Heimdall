# Real Time Streaming Protocol (RTSP)

This module provides a robust RTSP stream viewer with recording capabilities, error handling, and flexible configuration options.

## RTSP URL Syntax

### Basic Format
```
rtsp://<ip_address>:<port>/Streaming/Channels/<id>
```

- `ip_address`: The IP address of the camera
- `port`: The RTSP port (typically 554)
- `id`: The streaming channel (e.g., 101 for channel 1, 201 for channel 2, 401 for channel 4)

### With Authentication
```
rtsp://<username>:<password>@<ip_address>:<port>/Streaming/Channels/<id>
```

## Features

- **Flexible Configuration**: Environment variables, YAML config, or command-line arguments
- **Error Handling**: Automatic reconnection on connection failures
- **Recording**: Optional video recording with configurable codec and quality
- **Logging**: Comprehensive logging for debugging
- **Frame Processing**: Built-in frame resizing and processing pipeline
- **Keyboard Controls**: Interactive controls for recording and quit

## Quick Start

### 1. Install Dependencies

```bash
cd ..
pip install -r requirements.txt
```

### 2. Configure Connection

Create a `.env` file in the project root:

```bash
cp ../.env.example ../.env
```

Edit `.env` with your camera details:

```
RTSP_USERNAME=admin
RTSP_PASSWORD=your_password
RTSP_IP_ADDRESS=192.168.1.100
RTSP_PORT=554
RTSP_CHANNEL=401
```

### 3. Run the Viewer

```bash
python rtsp_stream.py
```

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `RTSP_USERNAME` | Camera username | - |
| `RTSP_PASSWORD` | Camera password | - |
| `RTSP_IP_ADDRESS` | Camera IP address | - |
| `RTSP_PORT` | RTSP port | 554 |
| `RTSP_CHANNEL` | Stream channel | 401 |
| `WINDOW_NAME` | Display window name | "RTSP Stream" |
| `DISPLAY_WIDTH` | Display width (0=auto) | 0 |
| `DISPLAY_HEIGHT` | Display height (0=auto) | 0 |
| `ENABLE_RECORDING` | Enable recording | false |
| `RECORDING_PATH` | Recording directory | ./recordings |
| `RECORDING_FPS` | Recording FPS | 30 |
| `LOG_LEVEL` | Logging level | INFO |
| `LOG_FILE` | Log file path | rtsp_stream.log |

### YAML Configuration

See `config.yaml.example` for a complete configuration example with all available options.

### Command Line Arguments

```bash
# Show help
python rtsp_stream.py --help

# Specify connection details
python rtsp_stream.py --ip 192.168.1.100 --username admin --password pass123

# Use custom config file
python rtsp_stream.py --config my_config.yaml

# Set log level
python rtsp_stream.py --log-level DEBUG

# Don't load .env file
python rtsp_stream.py --no-env --ip 192.168.1.100
```

## Usage Examples

### Example 1: Basic Viewing

```bash
# Using .env configuration
python rtsp_stream.py
```

### Example 2: Custom Configuration File

```bash
python rtsp_stream.py --config production.yaml
```

### Example 3: Command Line Override

```bash
# Override specific settings
python rtsp_stream.py --ip 192.168.1.101 --channel 201
```

### Example 4: Recording Enabled

Edit your `.env` or `config.yaml`:

```yaml
recording:
  enabled: true
  path: "./my_recordings"
  fps: 30
  codec: "mp4v"
```

## Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | Quit the application |
| `r` | Toggle recording on/off |

## Testing with VLC

Before using the Python script, you can test your RTSP stream with VLC:

1. Download [VLC Media Player](https://www.videolan.org/vlc/)
2. Open VLC
3. Go to: Media → Open Network Stream
4. Enter your RTSP URL:
   ```
   rtsp://username:password@192.168.1.100:554/Streaming/Channels/401
   ```
5. Click Play

If the stream works in VLC, it should work with the Python script.

## Troubleshooting

### Connection Issues

**Problem**: Cannot connect to camera

**Solutions**:
1. Verify camera IP with `ping <ip_address>`
2. Check RTSP port is accessible: `telnet <ip_address> 554`
3. Verify credentials are correct
4. Check camera RTSP settings are enabled
5. Review logs: `tail -f rtsp_stream.log`

### Performance Issues

**Problem**: Laggy or stuttering video

**Solutions**:
1. Reduce display resolution in config
2. Check network bandwidth
3. Adjust buffer size in code
4. Use lower quality stream channel

### Recording Issues

**Problem**: Recording not working

**Solutions**:
1. Check `ENABLE_RECORDING=true` in config
2. Verify recording path exists and is writable
3. Ensure sufficient disk space
4. Try different codec (mp4v, XVID, MJPG)

## Advanced Usage

### Custom Frame Processing

Modify the `process_frame()` method in `RTSPStreamViewer` class to add custom processing:

```python
def process_frame(self, frame) -> Optional[any]:
    """Process a video frame with custom logic."""
    if frame is None:
        return None
    
    # Add your custom processing here
    # Example: Convert to grayscale
    # gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # return gray_frame
    
    # Example: Add timestamp
    # timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # cv2.putText(frame, timestamp, (10, 30), 
    #             cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    return frame
```

### Integration with AI/ML

The modular design allows easy integration with AI/ML models:

```python
# In process_frame() method
def process_frame(self, frame):
    # Run object detection
    detections = your_model.detect(frame)
    
    # Draw bounding boxes
    for detection in detections:
        cv2.rectangle(frame, ...)
    
    return frame
```

## Security Best Practices

1. **Never commit credentials**: Always use `.env` or `config.yaml` (both gitignored)
2. **Use strong passwords**: Generate strong, unique passwords for cameras
3. **Secure network**: Place cameras on isolated VLAN
4. **HTTPS/TLS**: Use secure protocols when available
5. **Regular updates**: Keep Python and dependencies updated
6. **Access control**: Limit who can access camera streams

## Common Channel IDs

| Channel | ID |
|---------|-----|
| Main Stream Ch1 | 101 |
| Sub Stream Ch1 | 102 |
| Main Stream Ch2 | 201 |
| Sub Stream Ch2 | 202 |
| Main Stream Ch3 | 301 |
| Main Stream Ch4 | 401 |

Note: Channel IDs vary by camera manufacturer. Consult your camera's documentation.

## Resources

- [RTSP Protocol Specification](https://tools.ietf.org/html/rfc2326)
- [OpenCV Documentation](https://docs.opencv.org/)
- [IP Camera RTSP URLs](https://www.ispyconnect.com/sources.aspx)

## License

MIT License - See main LICENSE file