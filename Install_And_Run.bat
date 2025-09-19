@echo off
setlocal enabledelayedexpansion

title HCTC Agent Counter Setup
color 0A

echo =============================================
echo    HCTC Agent Counter - Installation
echo =============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo.
    echo Please download and install Python 3.8 or later from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

:: Set paths
set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%venv"
set "APP_SCRIPT=%SCRIPT_DIR%agent_counter_app.py"
set "SHORTCUT_NAME=HCTC Agent Counter"

:: Create virtual environment
echo [1/3] Setting up environment...
if not exist "%VENV_DIR%" (
    python -m venv "%VENV_DIR%"
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
)

:: Activate and install packages
call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install PyQt6 pywin32 keyboard pyautogui pyperclip pynput pandas openpyxl
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install required packages
    pause
    exit /b 1
)

:: Create desktop shortcut
echo [2/3] Creating shortcuts...
(
echo Set WshShell = WScript.CreateObject("WScript.Shell"^)
echo desktop = WshShell.SpecialFolders("Desktop"^)
echo Set shortcut = WshShell.CreateShortcut(desktop ^& "\\HCTC Agent Counter.lnk"^)
echo shortcut.TargetPath = "%VENV_DIR%\\Scripts\\pythonw.exe"
echo shortcut.Arguments = "\"%APP_SCRIPT%\""
echo shortcut.WorkingDirectory = "%SCRIPT_DIR%"
echo shortcut.IconLocation = "%SCRIPT_DIR%\\icon.ico"
echo shortcut.Save
) > "%TEMP%\\create_shortcut.vbs"

cscript //nologo "%TEMP%\\create_shortcut.vbs"
del "%TEMP%\\create_shortcut.vbs"

:: Create startup shortcut
(
echo Set WshShell = WScript.CreateObject("WScript.Shell"^)
echo startup = WshShell.SpecialFolders("Startup"^)
echo Set shortcut = WshShell.CreateShortcut(startup ^& "\\HCTC Agent Counter.lnk"^)
echo shortcut.TargetPath = "%VENV_DIR%\\Scripts\\pythonw.exe"
echo shortcut.Arguments = "\"%APP_SCRIPT%\""
echo shortcut.WorkingDirectory = "%SCRIPT_DIR%"
echo shortcut.WindowStyle = 7
echo shortcut.IconLocation = "%SCRIPT_DIR%\\icon.ico"
echo shortcut.Save
) > "%TEMP%\\create_startup_shortcut.vbs"

cscript //nologo "%TEMP%\\create_startup_shortcut.vbs"
del "%TEMP%\\create_startup_shortcut.vbs"

:: Start the application
echo [3/3] Starting application...
start "" "%VENV_DIR%\\Scripts\\pythonw.exe" "%APP_SCRIPT%"

echo.
echo =============================================
echo    INSTALLATION COMPLETED SUCCESSFULLY!
echo =============================================
echo.
echo The HCTC Agent Counter has been installed and started.
echo.
echo [DESKTOP] Shortcut created on your desktop
echo [STARTUP]  Application will start automatically on login
echo [TRAY]     Look for the HCTC icon in your system tray
echo.
pause
