@echo off
cd /d "%~dp0"
call venv\Scripts\activate
cd air_gesture_painting
python main.py