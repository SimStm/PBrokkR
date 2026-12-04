@echo off
rem PBrokkR app from a source checkout: its own window; the server stops when the window is closed.
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
start "" "%~dp0.venv\Scripts\pythonw.exe" -m pbrgen.desktop %*
