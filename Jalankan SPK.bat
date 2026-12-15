@echo off
cd /d "%~dp0"
if not exist venv python -m venv venv
venv\Scripts\python.exe -m pip install -q -r requirements.txt
start "" cmd /c "timeout /t 5 >nul & start http://127.0.0.1:5000/hasil"
venv\Scripts\python.exe app.py
pause