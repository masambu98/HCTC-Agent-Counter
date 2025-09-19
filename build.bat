@echo off
echo ⚙️  Setting up HCTC Agent Counter build environment...

:: Check if Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Found Python

:: Create virtual environment if it doesn't exist
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
)

:: Activate virtual environment and install dependencies
echo Installing dependencies...
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

:: Create icon if it doesn't exist
if not exist "assets\icon.ico" (
    echo Creating application icon...
    pip install pillow
    python create_icon.py
)

:: Create the installer
echo Building the application...
python create_installer.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo 🎉 Build completed successfully!
    echo.
    echo Next steps:
    echo 1. Test the application in the 'installer' folder
    echo 2. Create a ZIP archive of the installer directory for distribution
    echo 3. Consider using a proper installer builder like Inno Setup or NSIS
) else (
    echo.
    echo ❌ Build failed. Check the error messages above.
)

pause
