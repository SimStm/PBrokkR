@echo off
rem Removes this PBrokkR folder from your user PATH again.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0add-to-path.ps1" -Remove
if "%~1"=="" pause
