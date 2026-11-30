@echo off
rem pbrgen wrapper: runs the CLI with the project venv from any folder.
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
"%~dp0.venv\Scripts\python.exe" -m pbrgen %*
