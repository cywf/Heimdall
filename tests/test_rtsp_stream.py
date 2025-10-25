"""
Unit tests for RTSP stream viewer
"""

import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import after path setup
from rtsp_ip import rtsp_stream


class TestRTSPStreamConfig:
    """Tests for RTSPStreamConfig class."""

    def test_config_initialization(self):
        """Test that config initializes with empty dict."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        assert isinstance(config.config, dict)

    def test_config_loads_from_env(self):
        """Test loading configuration from environment variables."""
        with patch.dict(os.environ, {
            'RTSP_IP_ADDRESS': '192.168.1.100',
            'RTSP_PORT': '554',
            'RTSP_USERNAME': 'admin',
            'RTSP_PASSWORD': 'pass123',
            'RTSP_CHANNEL': '401'
        }):
            config = rtsp_stream.RTSPStreamConfig(use_env=True)
            assert config.get('rtsp', 'ip_address') == '192.168.1.100'
            assert config.get('rtsp', 'port') == 554
            assert config.get('rtsp', 'username') == 'admin'
            assert config.get('rtsp', 'password') == 'pass123'
            assert config.get('rtsp', 'channel') == 401

    def test_build_rtsp_url_with_auth(self):
        """Test building RTSP URL with authentication."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        config.config = {
            'rtsp': {
                'username': 'admin',
                'password': 'pass123',
                'ip_address': '192.168.1.100',
                'port': 554,
                'channel': 401
            }
        }
        url = config.build_rtsp_url()
        assert url == "rtsp://admin:pass123@192.168.1.100:554/Streaming/Channels/401"

    def test_build_rtsp_url_without_auth(self):
        """Test building RTSP URL without authentication."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        config.config = {
            'rtsp': {
                'username': '',
                'password': '',
                'ip_address': '192.168.1.100',
                'port': 554,
                'channel': 401
            }
        }
        url = config.build_rtsp_url()
        assert url == "rtsp://192.168.1.100:554/Streaming/Channels/401"

    def test_build_rtsp_url_missing_ip(self):
        """Test that building URL without IP raises ValueError."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        config.config = {'rtsp': {}}
        with pytest.raises(ValueError, match="RTSP IP address is required"):
            config.build_rtsp_url()

    def test_get_nested_value(self):
        """Test getting nested configuration values."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        config.config = {
            'display': {
                'window_name': 'Test Window',
                'width': 1920
            }
        }
        assert config.get('display', 'window_name') == 'Test Window'
        assert config.get('display', 'width') == 1920
        assert config.get('display', 'nonexistent', default='default') == 'default'


class TestRTSPStreamViewer:
    """Tests for RTSPStreamViewer class."""

    def test_viewer_initialization(self):
        """Test viewer initialization."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        viewer = rtsp_stream.RTSPStreamViewer(config)
        assert viewer.config == config
        assert viewer.video_capture is None
        assert viewer.video_writer is None
        assert viewer.is_recording is False

    def test_setup_logging(self):
        """Test logging setup."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        config.config = {
            'logging': {
                'level': 'DEBUG',
                'file': None
            }
        }
        viewer = rtsp_stream.RTSPStreamViewer(config)
        viewer.setup_logging()
        # Verify logger exists
        assert viewer.logger is not None

    @patch('rtsp_ip.rtsp_stream.cv2.VideoCapture')
    def test_connect_success(self, mock_video_capture):
        """Test successful connection to RTSP stream."""
        # Setup mock
        mock_capture = MagicMock()
        mock_capture.isOpened.return_value = True
        mock_capture.read.return_value = (True, MagicMock())
        mock_video_capture.return_value = mock_capture

        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        viewer = rtsp_stream.RTSPStreamViewer(config)
        viewer.setup_logging()

        result = viewer.connect("rtsp://test:test@192.168.1.100:554/test", timeout=1)
        assert result is True
        assert viewer.video_capture is not None

    @patch('rtsp_ip.rtsp_stream.cv2.VideoCapture')
    def test_connect_failure(self, mock_video_capture):
        """Test failed connection to RTSP stream."""
        # Setup mock for failure
        mock_capture = MagicMock()
        mock_capture.isOpened.return_value = False
        mock_video_capture.return_value = mock_capture

        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        viewer = rtsp_stream.RTSPStreamViewer(config)
        viewer.setup_logging()

        result = viewer.connect("rtsp://test:test@192.168.1.100:554/test", timeout=1)
        assert result is False

    def test_process_frame_none(self):
        """Test processing None frame."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        viewer = rtsp_stream.RTSPStreamViewer(config)
        result = viewer.process_frame(None)
        assert result is None

    @patch('rtsp_ip.rtsp_stream.cv2.resize')
    def test_process_frame_with_resize(self, mock_resize):
        """Test processing frame with resize."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        config.config = {
            'display': {
                'width': 640,
                'height': 480
            }
        }
        viewer = rtsp_stream.RTSPStreamViewer(config)
        
        mock_frame = MagicMock()
        mock_resize.return_value = mock_frame
        
        result = viewer.process_frame(mock_frame)
        mock_resize.assert_called_once_with(mock_frame, (640, 480))
        assert result == mock_frame

    def test_cleanup(self):
        """Test cleanup releases resources."""
        config = rtsp_stream.RTSPStreamConfig(use_env=False)
        viewer = rtsp_stream.RTSPStreamViewer(config)
        viewer.setup_logging()
        
        # Mock video capture
        viewer.video_capture = MagicMock()
        
        viewer.cleanup()
        viewer.video_capture.release.assert_called_once()
        assert viewer.video_capture is None


class TestArgumentParsing:
    """Tests for command line argument parsing."""

    def test_parse_arguments_defaults(self):
        """Test default argument parsing."""
        with patch('sys.argv', ['rtsp_stream.py']):
            args = rtsp_stream.parse_arguments()
            assert args.config is None
            assert args.url is None
            assert args.ip is None
            assert args.port == 554
            assert args.no_env is False

    def test_parse_arguments_with_config(self):
        """Test parsing with config file argument."""
        with patch('sys.argv', ['rtsp_stream.py', '--config', 'test.yaml']):
            args = rtsp_stream.parse_arguments()
            assert args.config == 'test.yaml'

    def test_parse_arguments_with_ip(self):
        """Test parsing with IP argument."""
        with patch('sys.argv', ['rtsp_stream.py', '--ip', '192.168.1.100']):
            args = rtsp_stream.parse_arguments()
            assert args.ip == '192.168.1.100'

    def test_parse_arguments_with_credentials(self):
        """Test parsing with username and password."""
        with patch('sys.argv', [
            'rtsp_stream.py',
            '--username', 'admin',
            '--password', 'pass123',
            '--ip', '192.168.1.100'
        ]):
            args = rtsp_stream.parse_arguments()
            assert args.username == 'admin'
            assert args.password == 'pass123'
            assert args.ip == '192.168.1.100'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
