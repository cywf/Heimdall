"""
RTSP Stream Module
Real Time Streaming Protocol viewer with recording and monitoring capabilities.
"""

__version__ = "0.2.0"
__author__ = "Ky1e Parisher (cywf)"

from .rtsp_stream import RTSPStreamConfig, RTSPStreamViewer, main

__all__ = ["RTSPStreamConfig", "RTSPStreamViewer", "main"]
