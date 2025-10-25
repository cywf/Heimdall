"""
Setup configuration for Heimdall - Advanced Detection Surveillance System
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="heimdall-surveillance",
    version="0.2.0",
    author="Ky1e Parisher",
    author_email="cywf@users.noreply.github.com",
    description="Advanced Detection Surveillance System with RTSP streaming, AI, and ML capabilities",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/cywf/Heimdall",
    packages=find_packages(exclude=["tests", "tests.*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Topic :: Multimedia :: Video :: Capture",
        "Topic :: Security",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "opencv-python>=4.8.0",
        "numpy>=1.24.0",
        "python-dotenv>=1.0.0",
        "PyYAML>=6.0",
        "colorlog>=6.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "pylint>=2.17.0",
            "mypy>=1.4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "heimdall-rtsp=rtsp_ip.rtsp_stream:main",
        ],
    },
    keywords="surveillance rtsp security camera video streaming ai ml facial-recognition",
    project_urls={
        "Bug Reports": "https://github.com/cywf/Heimdall/issues",
        "Source": "https://github.com/cywf/Heimdall",
    },
)
