@echo off
setlocal
cd /d "%~dp0"
echo Starting Gesture Drop on your local network.
start "Gesture Drop Server" cmd /k "python server.py"
echo Scan the address in the server window and enter its pairing code.
echo Use Receive latest on the phone if camera controls are unavailable.
python gesture_sender.py
if errorlevel 1 pause
