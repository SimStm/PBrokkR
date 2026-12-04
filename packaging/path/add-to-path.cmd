@echo off
rem Adds this PBrokkR folder to your user PATH (no administrator rights), so pbrokkr-cli works in new terminals.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0add-to-path.ps1"
if "%~1"=="" pause
