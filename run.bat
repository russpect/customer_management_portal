@echo off
title Cabot Financial Customer Management Portal
cd /d "%~dp0"
echo Starting Cabot Financial Web Application...
py run.py
if errorlevel 1 (
    python run.py
)
pause
