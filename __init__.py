"""
ffmpy - A simple Python wrapper for FFmpeg

Provides easy-to-use Python classes for working with FFmpeg and FFprobe.
"""

from .ffmpy import FFmpeg, FFprobe, FFmpegError, __version__

__all__ = ['FFmpeg', 'FFprobe', 'FFmpegError', '__version__']
