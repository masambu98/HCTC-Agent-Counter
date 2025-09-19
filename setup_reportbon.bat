@echo off
echo Creating REPORTBON folder structure...

:: Create necessary subdirectories
mkdir "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON"
mkdir "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\agent_reports"

:: Copy main script files
copy "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\whatsapp_agent_counter.py" "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\"
copy "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\requirements.txt" "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\"

:: Create a new batch file to run the script from the new location
echo @echo off > "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\run_agent_counter.bat"
echo cd /d "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON" >> "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\run_agent_counter.bat"
echo python whatsapp_agent_counter.py >> "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\run_agent_counter.bat"
echo pause >> "C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\run_agent_counter.bat"

echo.
echo REPORTBON system has been set up successfully!
echo.
echo To run the agent counter, double-click on:
echo C:\Users\Huduma_Agent3\Desktop\REPORT\HCTC-REPORT\REPORTBON\run_agent_counter.bat
echo.
pause
