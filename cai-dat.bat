@echo off
rem Revit Auto Open (pyRevit) - installs for the current user only, no admin rights needed.
rem Author: Nguyen Sy Khai
set "SRC=%~dp0RevitAutoOpen.extension"
set "DST=%APPDATA%\pyRevit\Extensions\RevitAutoOpen.extension"
if not exist "%SRC%\startup.py" (
  echo RevitAutoOpen.extension was not found next to this file. Unzip the whole zip file, then run this again.
  pause & exit /b 1
)
if not exist "%APPDATA%\pyRevit" (
  echo pyRevit was not found on this PC. Install pyRevit first ^(or ask IT^).
  pause & exit /b 1
)
robocopy "%SRC%" "%DST%" /MIR /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 (echo Error while copying the files. & pause & exit /b 1)
echo.
echo Installed in: %DST%
echo.
echo Next step: start Revit (or, if Revit is open: pyRevit tab ^> Reload).
echo You will see an "Auto Open" tab with 5 buttons: Set Timer, My Schedule, Sync ^& Sleep, PC Check, Check for Updates.
echo.
pause
