@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python IA_local.py) else (py -3 IA_local.py)
pause
