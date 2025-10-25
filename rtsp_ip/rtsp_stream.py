#!/usr/bin/env python3
"""
Real Time Streaming Protocol (RTSP) Stream Viewer
Python Automation & Security
Auth: Ky1o P (cywf)
Date: Nov 20, 2022
Updated: Oct 25, 2025 - Enhanced with error handling, configuration, and logging
"""

import argparse
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

import cv2
import yaml
from dotenv import load_dotenv


class RTSPStreamConfig:
    """Configuration manager for RTSP stream."""

    def __init__(self, config_file: Optional[str] = None, use_env: bool = True):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to YAML configuration file
            use_env: Whether to load from environment variables
        """
        self.config = {}
        
        if use_env:
            load_dotenv()
            self._load_from_env()
        
        if config_file and os.path.exists(config_file):
            self._load_from_yaml(config_file)

    def _load_from_env(self) -> None:
        """Load configuration from environment variables."""
        self.config = {
            'rtsp': {
                'username': os.getenv('RTSP_USERNAME', ''),
                'password': os.getenv('RTSP_PASSWORD', ''),
                'ip_address': os.getenv('RTSP_IP_ADDRESS', ''),
                'port': int(os.getenv('RTSP_PORT', '554')),
                'channel': int(os.getenv('RTSP_CHANNEL', '401')),
            },
            'display': {
                'window_name': os.getenv('WINDOW_NAME', 'RTSP Stream'),
                'width': int(os.getenv('DISPLAY_WIDTH', '0')),
                'height': int(os.getenv('DISPLAY_HEIGHT', '0')),
            },
            'recording': {
                'enabled': os.getenv('ENABLE_RECORDING', 'false').lower() == 'true',
                'path': os.getenv('RECORDING_PATH', './recordings'),
                'fps': int(os.getenv('RECORDING_FPS', '30')),
            },
            'logging': {
                'level': os.getenv('LOG_LEVEL', 'INFO'),
                'file': os.getenv('LOG_FILE', 'rtsp_stream.log'),
            },
        }

    def _load_from_yaml(self, config_file: str) -> None:
        """Load configuration from YAML file."""
        try:
            with open(config_file, 'r') as f:
                yaml_config = yaml.safe_load(f)
                # Merge YAML config with existing config
                self._deep_merge(self.config, yaml_config)
        except Exception as e:
            logging.warning(f"Failed to load config file {config_file}: {e}")

    def _deep_merge(self, base: dict, update: dict) -> None:
        """Recursively merge update dict into base dict."""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def get(self, *keys, default=None):
        """Get nested configuration value."""
        value = self.config
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return default
            if value is None:
                return default
        return value

    def build_rtsp_url(self) -> str:
        """Build RTSP URL from configuration."""
        username = self.get('rtsp', 'username')
        password = self.get('rtsp', 'password')
        ip_address = self.get('rtsp', 'ip_address')
        port = self.get('rtsp', 'port', default=554)
        channel = self.get('rtsp', 'channel', default=401)

        if not ip_address:
            raise ValueError("RTSP IP address is required")

        if username and password:
            return f"rtsp://{username}:{password}@{ip_address}:{port}/Streaming/Channels/{channel}"
        else:
            return f"rtsp://{ip_address}:{port}/Streaming/Channels/{channel}"


class RTSPStreamViewer:
    """RTSP stream viewer with error handling and recording capabilities."""

    def __init__(self, config: RTSPStreamConfig):
        """
        Initialize RTSP stream viewer.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.video_capture: Optional[cv2.VideoCapture] = None
        self.video_writer: Optional[cv2.VideoWriter] = None
        self.logger = logging.getLogger(__name__)
        self.is_recording = False

    def setup_logging(self) -> None:
        """Configure logging based on configuration."""
        log_level = self.config.get('logging', 'level', default='INFO')
        log_file = self.config.get('logging', 'file')
        
        # Convert string log level to logging constant
        numeric_level = getattr(logging, log_level.upper(), logging.INFO)
        
        # Configure logging
        handlers = []
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(numeric_level)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        handlers.append(console_handler)
        
        # File handler
        if log_file:
            try:
                file_handler = logging.FileHandler(log_file)
                file_handler.setLevel(numeric_level)
                file_handler.setFormatter(console_formatter)
                handlers.append(file_handler)
            except Exception as e:
                print(f"Warning: Could not create log file {log_file}: {e}")
        
        logging.basicConfig(
            level=numeric_level,
            handlers=handlers
        )

    def connect(self, rtsp_url: str, timeout: int = 30) -> bool:
        """
        Connect to RTSP stream.
        
        Args:
            rtsp_url: RTSP stream URL
            timeout: Connection timeout in seconds
            
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.logger.info(f"Connecting to RTSP stream...")
            self.video_capture = cv2.VideoCapture(rtsp_url)
            
            # Set buffer size to reduce latency
            self.video_capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Try to read a frame to verify connection
            start_time = time.time()
            while time.time() - start_time < timeout:
                if self.video_capture.isOpened():
                    ret, frame = self.video_capture.read()
                    if ret and frame is not None:
                        self.logger.info("Successfully connected to RTSP stream")
                        return True
                time.sleep(0.1)
            
            self.logger.error(f"Failed to connect to RTSP stream within {timeout} seconds")
            return False
            
        except Exception as e:
            self.logger.error(f"Error connecting to RTSP stream: {e}")
            return False

    def setup_recording(self, frame_width: int, frame_height: int) -> bool:
        """
        Setup video recording.
        
        Args:
            frame_width: Width of video frames
            frame_height: Height of video frames
            
        Returns:
            True if recording setup successful, False otherwise
        """
        if not self.config.get('recording', 'enabled', default=False):
            return False

        try:
            recording_path = Path(self.config.get('recording', 'path', default='./recordings'))
            recording_path.mkdir(parents=True, exist_ok=True)
            
            fps = self.config.get('recording', 'fps', default=30)
            codec = self.config.get('recording', 'codec', default='mp4v')
            filename_format = self.config.get('recording', 'filename_format', 
                                             default='recording_%Y%m%d_%H%M%S.mp4')
            
            filename = datetime.now().strftime(filename_format)
            output_path = recording_path / filename
            
            fourcc = cv2.VideoWriter_fourcc(*codec)
            self.video_writer = cv2.VideoWriter(
                str(output_path),
                fourcc,
                fps,
                (frame_width, frame_height)
            )
            
            if self.video_writer.isOpened():
                self.is_recording = True
                self.logger.info(f"Recording started: {output_path}")
                return True
            else:
                self.logger.error("Failed to open video writer")
                return False
                
        except Exception as e:
            self.logger.error(f"Error setting up recording: {e}")
            return False

    def process_frame(self, frame) -> Optional[any]:
        """
        Process a video frame.
        
        Args:
            frame: Video frame to process
            
        Returns:
            Processed frame or None
        """
        if frame is None:
            return None

        # Apply any desired transformations here
        display_width = self.config.get('display', 'width', default=0)
        display_height = self.config.get('display', 'height', default=0)
        
        if display_width > 0 and display_height > 0:
            frame = cv2.resize(frame, (display_width, display_height))
        
        return frame

    def run(self, reconnect_attempts: int = 3) -> None:
        """
        Run the RTSP stream viewer.
        
        Args:
            reconnect_attempts: Number of reconnection attempts on failure
        """
        rtsp_url = self.config.build_rtsp_url()
        window_name = self.config.get('display', 'window_name', default='RTSP Stream')
        
        attempt = 0
        while attempt < reconnect_attempts:
            if not self.connect(rtsp_url):
                attempt += 1
                if attempt < reconnect_attempts:
                    reconnect_delay = self.config.get('stream', 'reconnect_delay', default=5)
                    self.logger.warning(
                        f"Connection attempt {attempt} failed. "
                        f"Retrying in {reconnect_delay} seconds..."
                    )
                    time.sleep(reconnect_delay)
                continue
            
            # Connection successful, start main loop
            try:
                # Get frame dimensions for recording
                ret, first_frame = self.video_capture.read()
                if ret and first_frame is not None:
                    height, width = first_frame.shape[:2]
                    self.setup_recording(width, height)
                    
                    # Process and display first frame
                    processed_frame = self.process_frame(first_frame)
                    if processed_frame is not None:
                        cv2.imshow(window_name, processed_frame)
                
                self.logger.info(
                    "Starting stream display. Press 'q' to quit, 'r' to toggle recording."
                )
                
                frame_count = 0
                failed_reads = 0
                max_failed_reads = 30  # Allow 30 consecutive failed reads before reconnecting
                
                while True:
                    ret, frame = self.video_capture.read()
                    
                    if not ret or frame is None:
                        failed_reads += 1
                        if failed_reads >= max_failed_reads:
                            self.logger.error(
                                "Too many failed frame reads. Attempting reconnection..."
                            )
                            break
                        continue
                    
                    failed_reads = 0  # Reset counter on successful read
                    frame_count += 1
                    
                    # Process frame
                    processed_frame = self.process_frame(frame)
                    if processed_frame is None:
                        continue
                    
                    # Record frame if recording is enabled
                    if self.is_recording and self.video_writer is not None:
                        self.video_writer.write(frame)
                    
                    # Display frame
                    cv2.imshow(window_name, processed_frame)
                    
                    # Handle key presses
                    key = cv2.waitKey(1) & 0xFF
                    
                    if key == ord('q'):
                        self.logger.info("User requested quit")
                        return
                    elif key == ord('r'):
                        # Toggle recording
                        if self.is_recording:
                            self.stop_recording()
                        else:
                            self.setup_recording(frame.shape[1], frame.shape[0])
                    
                    # Log periodic status
                    if frame_count % 300 == 0:  # Every ~10 seconds at 30fps
                        self.logger.debug(f"Processed {frame_count} frames")
                
            except KeyboardInterrupt:
                self.logger.info("Interrupted by user")
                return
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
            finally:
                self.cleanup()
            
            # Try to reconnect
            attempt += 1
            if attempt < reconnect_attempts:
                reconnect_delay = self.config.get('stream', 'reconnect_delay', default=5)
                self.logger.warning(
                    f"Stream ended. Reconnection attempt {attempt} "
                    f"in {reconnect_delay} seconds..."
                )
                time.sleep(reconnect_delay)
        
        self.logger.error(f"Failed to maintain connection after {reconnect_attempts} attempts")

    def stop_recording(self) -> None:
        """Stop video recording."""
        if self.is_recording and self.video_writer is not None:
            self.video_writer.release()
            self.video_writer = None
            self.is_recording = False
            self.logger.info("Recording stopped")

    def cleanup(self) -> None:
        """Release resources."""
        self.logger.info("Cleaning up resources...")
        
        if self.is_recording:
            self.stop_recording()
        
        if self.video_capture is not None:
            self.video_capture.release()
            self.video_capture = None
        
        cv2.destroyAllWindows()


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='RTSP Stream Viewer with recording capabilities',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use configuration from .env file
  python rtsp_stream.py

  # Use custom config file
  python rtsp_stream.py --config config.yaml

  # Override RTSP URL via command line
  python rtsp_stream.py --url rtsp://user:pass@192.168.1.100:554/Streaming/Channels/401

  # Specify individual connection parameters
  python rtsp_stream.py --ip 192.168.1.100 --username admin --password pass123
        """
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        help='Path to YAML configuration file'
    )
    
    parser.add_argument(
        '--url',
        type=str,
        help='Complete RTSP URL (overrides other connection parameters)'
    )
    
    parser.add_argument(
        '--ip',
        type=str,
        help='RTSP camera IP address'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=554,
        help='RTSP port (default: 554)'
    )
    
    parser.add_argument(
        '--username', '-u',
        type=str,
        help='RTSP username'
    )
    
    parser.add_argument(
        '--password', '-p',
        type=str,
        help='RTSP password'
    )
    
    parser.add_argument(
        '--channel',
        type=int,
        help='RTSP channel number'
    )
    
    parser.add_argument(
        '--no-env',
        action='store_true',
        help='Do not load configuration from .env file'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        help='Logging level'
    )
    
    return parser.parse_args()


def main() -> int:
    """Main entry point."""
    args = parse_arguments()
    
    try:
        # Load configuration
        config = RTSPStreamConfig(
            config_file=args.config,
            use_env=not args.no_env
        )
        
        # Override with command line arguments
        if args.url:
            # Parse URL to extract components
            # For now, just log a warning that URL override is not fully implemented
            logging.warning("Direct URL override via --url is not yet fully implemented")
        
        if args.ip:
            config.config.setdefault('rtsp', {})['ip_address'] = args.ip
        if args.port:
            config.config.setdefault('rtsp', {})['port'] = args.port
        if args.username:
            config.config.setdefault('rtsp', {})['username'] = args.username
        if args.password:
            config.config.setdefault('rtsp', {})['password'] = args.password
        if args.channel:
            config.config.setdefault('rtsp', {})['channel'] = args.channel
        if args.log_level:
            config.config.setdefault('logging', {})['level'] = args.log_level
        
        # Create viewer and setup logging
        viewer = RTSPStreamViewer(config)
        viewer.setup_logging()
        
        # Validate configuration
        rtsp_url = config.build_rtsp_url()
        viewer.logger.info(f"RTSP URL configured (credentials hidden)")
        
        # Run viewer
        reconnect_attempts = config.get('stream', 'reconnect_attempts', default=3)
        viewer.run(reconnect_attempts=reconnect_attempts)
        
        return 0
        
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        print("\nPlease ensure you have either:")
        print("1. Created a .env file with RTSP_IP_ADDRESS set")
        print("2. Created a config.yaml file with rtsp.ip_address set")
        print("3. Provided --ip argument on command line")
        print("\nSee .env.example and config.yaml.example for examples.")
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        return 0
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        logging.exception("Unexpected error occurred")
        return 1


if __name__ == "__main__":
    sys.exit(main())