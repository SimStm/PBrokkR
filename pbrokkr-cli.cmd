@echo off
rem PBrokkR command line from a source checkout: the same program as the released pbrokkr-cli.exe.
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
"%~dp0.venv\Scripts\python.exe" -c "import sys; from pbrgen.desktop import cli_main; sys.exit(cli_main())" %*
