#!/usr/bin/env python3
"""
Setup script for ICS Network Discovery Tool
"""

from setuptools import setup, find_packages
import os

# Read README file
readme_path = os.path.join(os.path.dirname(__file__), "README.md")
with open(readme_path, "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
requirements_path = os.path.join(os.path.dirname(__file__), "requirements.txt")
with open(requirements_path, "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ics-network-discovery",
    version="2.1.0",
    author="ICS Security Team",
    author_email="security@example.com",
    description="Comprehensive Industrial Control System Network Discovery Tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/example/ics-network-discovery",
    packages=find_packages(),
    py_modules=[
        "main"
    ],
    entry_points={
        'console_scripts': [
            'ics-discovery=main:main',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Information Technology",
        "Topic :: System :: Networking",
        "Topic :: System :: Systems Administration",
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
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
            "black>=21.0.0",
            "flake8>=3.8.0",
            "mypy>=0.800",
        ],
    },
    keywords="network discovery, industrial control systems, ICS, OT, security, modbus, ethernet/ip, bacnet",
    project_urls={
        "Bug Reports": "https://github.com/example/ics-network-discovery/issues",
        "Source": "https://github.com/example/ics-network-discovery",
        "Documentation": "https://github.com/example/ics-network-discovery/wiki",
    },
)