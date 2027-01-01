@echo off
REM Build HabbitSentry for Windows. Run from this folder in a normal Command Prompt.
REM Requires Python 3.12+ from python.org (tick "tcl/tk" during install; it is on by default).

py -3 -m pip install -r requirements-build.txt || goto :error

echo.
echo === Running validation scenarios ===
py -3 validation\run_validation.py || echo WARNING: validation reported mismatches, check validation\output\results.csv

echo.
echo === Building participant app (window) ===
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --add-data "..\thesis\learning_catalogue\catalogue.csv:data" --add-data "habbitsentry\d5c_model.json:habbitsentry" --name HabbitSentry main.py || goto :error

echo.
echo === Building diagnostics tool (console) ===
py -3 -m PyInstaller --noconfirm --onefile --console --add-data "..\thesis\learning_catalogue\catalogue.csv:data" --add-data "habbitsentry\d5c_model.json:habbitsentry" --name HabbitSentry-diagnose main.py || goto :error

echo.
echo Done:
echo   dist\HabbitSentry.exe           ^<- send this to participants
echo   dist\HabbitSentry-diagnose.exe  ^<- for you: run "HabbitSentry-diagnose.exe --diagnose"
goto :eof

:error
echo Build failed.
exit /b 1
