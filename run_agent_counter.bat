@echo off
echo ========================================
echo   WhatsApp Agent Counter System
echo ========================================
echo.
echo Starting WhatsApp Agent Counter...
echo.
cd /d "%~dp0"
python whatsapp_agent_counter.py
echo.
echo System stopped. Press any key to exit...
pause
