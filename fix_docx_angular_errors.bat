@echo off
REM DOCX Angular Error Fixer - Windows Batch Script
REM This script runs the Python fixer for DOCX files

echo DOCX Angular Error Fixer
echo ========================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.6+ and try again
    pause
    exit /b 1
)

REM Check if the Python script exists
if not exist "fix_docx_angular_errors.py" (
    echo Error: fix_docx_angular_errors.py not found in current directory
    echo Please make sure the script is in the same directory as this batch file
    pause
    exit /b 1
)

REM Check if input directory is provided
if "%~1"=="" (
    echo Usage: fix_docx_angular_errors.bat [input_directory] [output_directory]
    echo.
    echo Examples:
    echo   fix_docx_angular_errors.bat C:\docx_files
    echo   fix_docx_angular_errors.bat C:\docx_files C:\fixed_docx_files
    echo.
    echo If no output directory is specified, files will be saved to [input_directory]_fixed
    echo.
    pause
    exit /b 1
)

REM Run the Python script
echo Running Python script...
python fix_docx_angular_errors.py %*

echo.
echo Processing complete!
pause
