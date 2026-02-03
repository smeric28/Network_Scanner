#!/bin/bash

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running installation..."
    ./install.sh
    if [ $? -ne 0 ]; then
        echo "Installation failed. Exiting."
        exit 1
    fi
fi

# Activate virtual environment
source venv/bin/activate

# Check if arguments were provided
if [ $# -eq 0 ]; then
    # No arguments - run in interactive mode
    python main.py
else
    # Arguments provided - pass them to main.py
    python main.py "$@"
fi