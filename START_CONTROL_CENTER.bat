@echo off
echo ========================================
echo   CONTROL CENTER - Trading System
echo   Launching...
echo ========================================
echo.

cd /d "%~dp0"
call venv\Scripts\activate
python -m streamlit run control_center.py

pause
