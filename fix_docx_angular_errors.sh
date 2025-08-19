#!/bin/bash

# DOCX Angular Error Fixer - Unix/Linux/macOS Shell Script
# This script runs the Python fixer for DOCX files

echo "DOCX Angular Error Fixer"
echo "========================"
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "Error: Python is not installed or not in PATH"
        echo "Please install Python 3.6+ and try again"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

# Check if the Python script exists
if [ ! -f "fix_docx_angular_errors.py" ]; then
    echo "Error: fix_docx_angular_errors.py not found in current directory"
    echo "Please make sure the script is in the same directory as this shell script"
    exit 1
fi

# Check if input directory is provided
if [ $# -eq 0 ]; then
    echo "Usage: ./fix_docx_angular_errors.sh [input_directory] [output_directory]"
    echo
    echo "Examples:"
    echo "  ./fix_docx_angular_errors.sh ./docx_files"
    echo "  ./fix_docx_angular_errors.sh ./docx_files ./fixed_docx_files"
    echo
    echo "If no output directory is specified, files will be saved to [input_directory]_fixed"
    echo
    exit 1
fi

# Make the script executable
chmod +x fix_docx_angular_errors.py

# Run the Python script
echo "Running Python script..."
$PYTHON_CMD fix_docx_angular_errors.py "$@"

echo
echo "Processing complete!"
