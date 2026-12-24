@echo off
rem Revit Auto Open installer. Plain text: everything it does is below. It only copies files, no admin rights.
rem   data\RevitAutoOpen.extension  ->  %APPDATA%\pyRevit\Extensions\RevitAutoOpen.extension
rem   (or the folder where the app already is, if pyRevit's settings use a custom extension folder)
rem Kept: your schedules, a renamed tab, other panels and extra buttons. The files it replaces are first
rem copied to %APPDATA%\RevitAutoOpen-pyRevit\backup.
rem Option /silent: no waiting for a key. Exit code: 0 done, 1 error, 2 no pyRevit, 4 a newer version is installed.
rem Author: Nguyen Sy Khai
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
title Install Revit Auto Open
set "SILENT="
if /i "%~1"=="/silent" set "SILENT=1"
set "SYS=%SystemRoot%\System32"
set "PYREVIT=%APPDATA%\pyRevit"
set "INIT=lib\autoopen\__init__.py"
rem In the package everything is in "data"; in the GitHub source it is next to this file.
set "DATA=%~dp0data"
set "NEWS=%DATA%\docs\WHATS_NEW.txt"
if not exist "%DATA%\" set "DATA=%~dp0."
if not exist "%NEWS%" set "NEWS=%~dp0docs\WHATS_NEW.txt"
set "SRC=%DATA%\RevitAutoOpen.extension"
set "SRCPANEL=%SRC%\Auto Open.tab\Auto Open.panel"

echo.
if not exist "%SRC%\%INIT%" goto nodata
if not exist "%SRCPANEL%\bundle.yaml" goto nodata
if not exist "%PYREVIT%\" goto nopyrevit

rem --- Where is the app now? pyRevit's own folder, then the custom folders in pyRevit's settings.
set "COUNT=0"
call :scan "%PYREVIT%\Extensions"
if exist "%PYREVIT%\pyRevit_config.ini" call :custom

rem --- Never put an older version over a newer one.
call :version "%SRC%" NEWVER NEWNUM
set "OLDVER="
set "OLDNUM=0"
for /l %%i in (1,1,%COUNT%) do call :older %%i
if %OLDNUM% GTR %NEWNUM% goto newer

echo   Installing Revit Auto Open ...
if %COUNT%==0 (
  "%SYS%\xcopy.exe" "%SRC%" "%PYREVIT%\Extensions\RevitAutoOpen.extension" /E /I /Y /Q >nul
  if errorlevel 1 goto failed
)
for /l %%i in (1,1,%COUNT%) do (
  call :update %%i
  if errorlevel 1 goto failed
)

echo.
echo   ------------------------------------------------------------
call :news
echo   ------------------------------------------------------------
echo.
echo   If Revit is open: pyRevit tab ^> Reload. If not: start Revit.
echo   You find the buttons in the "Auto Open" panel.
if %COUNT%==0 echo   First time: click PC Check.
if not %COUNT%==0 echo   Your schedules are kept.
echo   You can delete the downloaded files now.
call :wait
exit /b 0

rem ------------------------------------------------------------ steps

:scan
rem Adds folder %1, or the *.extension folders in it, when they hold this app.
if not exist "%~1\" exit /b 0
call :add "%~1"
pushd "%~1"
for /d %%x in (*.extension) do call :add "%~1\%%x"
popd
exit /b 0

:add
if not exist "%~1\%INIT%" exit /b 0
set "SEEN="
for /l %%i in (1,1,%COUNT%) do call :samepath %%i "%~1"
if defined SEEN exit /b 0
set /a COUNT+=1
set "APP%COUNT%=%~1"
exit /b 0

:samepath
call set "P=%%APP%1%%"
if /i "%P%"=="%~2" set "SEEN=1"
exit /b 0

:custom
rem Line in pyRevit_config.ini:  userextensions = ["D:\\Tools", "E:\\More"]
set "LIST="
for /f "usebackq tokens=1,* delims== " %%a in ("%PYREVIT%\pyRevit_config.ini") do if /i "%%a"=="userextensions" set LIST=%%b
if not defined LIST exit /b 0
set LIST=%LIST:[=%
if not defined LIST exit /b 0
set LIST=%LIST:]=%
if not defined LIST exit /b 0
set LIST=%LIST:\\=\%
set LIST=%LIST:\\=\%
for %%p in (%LIST%) do call :scan "%%~p"
exit /b 0

:version
rem VERSION = "1.4" of the app in folder %1: text in variable %2, one number in variable %3.
set "V=0"
for /f "usebackq tokens=1,2 delims== " %%a in ("%~1\%INIT%") do if "%%a"=="VERSION" set "V=%%~b"
set "%2=%V%"
set "%3=0"
for /f "tokens=1-3 delims=." %%a in ("%V%.0.0") do set /a "%3=%%a*1000000+%%b*1000+%%c" 2>nul
exit /b 0

:older
call set "P=%%APP%1%%"
call :version "%P%" THISVER THISNUM
if %THISNUM% GEQ %OLDNUM% set "OLDVER=%THISVER%"
if %THISNUM% GEQ %OLDNUM% set "OLDNUM=%THISNUM%"
exit /b 0

:update
rem Copy the new files over install number %1, put the old ones back if that fails.
call set "APP=%%APP%1%%"
call :version "%APP%" THISVER THISNUM
set "BACKUP=%APPDATA%\RevitAutoOpen-pyRevit\backup\v%THISVER%"
if not %1==1 set "BACKUP=%BACKUP%-%1"
rem The tab may be renamed: find "Auto Open.panel" in any tab.
set "PANEL="
pushd "%APP%"
for /d %%t in (*.tab) do if exist "%%t\Auto Open.panel\" if not defined PANEL set "PANEL=%APP%\%%t\Auto Open.panel"
popd
set "BACKPANEL=%BACKUP%\Auto Open.panel"
call :copydir "%APP%\lib\autoopen" "%BACKUP%\lib\autoopen"
if errorlevel 1 exit /b 1
if exist "%APP%\startup.py" copy /y "%APP%\startup.py" "%BACKUP%\startup.py" >nul
if errorlevel 1 exit /b 1
if defined PANEL call :copydir "%PANEL%" "%BACKPANEL%"
if errorlevel 1 exit /b 1
call :write
if not errorlevel 1 exit /b 0
echo   Putting the old files back ...
call :copydir "%BACKUP%\lib\autoopen" "%APP%\lib\autoopen"
if exist "%BACKUP%\startup.py" copy /y "%BACKUP%\startup.py" "%APP%\startup.py" >nul
if defined PANEL call :copydir "%BACKPANEL%" "%PANEL%"
exit /b 1

:write
call :copydir "%SRC%\lib\autoopen" "%APP%\lib\autoopen"
if errorlevel 1 exit /b 1
copy /y "%SRC%\startup.py" "%APP%\startup.py" >nul
if errorlevel 1 exit /b 1
if not defined PANEL goto newpanel
call :copydir "%SRCPANEL%" "%PANEL%"
if errorlevel 1 exit /b 1
rem Buttons that only this PC has: add them again after the app's own buttons.
if not exist "%BACKPANEL%\bundle.yaml" exit /b 0
for /f "usebackq tokens=1,*" %%a in ("%BACKPANEL%\bundle.yaml") do if "%%a"=="-" call :keepbutton "%%b"
exit /b 0

:newpanel
call :copydir "%SRC%\Auto Open.tab" "%APP%\Auto Open.tab"
exit /b %errorlevel%

:keepbutton
if exist "%SRCPANEL%\%~1.pushbutton\" exit /b 0
set "HERE="
for %%k in (pushbutton pulldown stack) do if exist "%PANEL%\%~1.%%k\" set "HERE=1"
if defined HERE >>"%PANEL%\bundle.yaml" echo   - %~1
exit /b 0

:copydir
"%SYS%\xcopy.exe" "%~1" "%~2" /E /I /Y /Q >nul
exit /b %errorlevel%

:news
rem Headline and the newest section of WHATS_NEW.txt.
if %COUNT%==0 echo   Installed version %NEWVER%
if not %COUNT%==0 if %OLDNUM%==%NEWNUM% echo   Version %NEWVER% installed again
if not %COUNT%==0 if not %OLDNUM%==%NEWNUM% echo   Updated from version %OLDVER% to %NEWVER%
if not exist "%NEWS%" exit /b 0
echo.
echo   What's new:
set "IN="
set "DONE="
for /f "usebackq tokens=1,*" %%a in ("%NEWS%") do (
  if "%%a"=="##" if defined IN set "DONE=1"
  if "%%a"=="##" set "IN=1"
  if "%%a"=="-" if not defined DONE echo   - %%b
)
exit /b 0

:wait
if defined SILENT exit /b 0
echo.
echo   Press a key to close this window.
pause >nul
exit /b 0

rem ------------------------------------------------------------ endings without an installation

:nodata
echo   The "data" folder is not next to this file.
echo.
echo   Close this window, right-click the downloaded zip, choose "Extract All...",
echo   then double-click Install-RevitAutoOpen in the new folder.
call :wait
exit /b 1

:nopyrevit
echo   pyRevit was not found on this PC. Nothing was installed.
echo   Install pyRevit, start Revit once, then run this file again.
call :wait
exit /b 2

:newer
echo   A newer version (%OLDVER%) is already installed. This package is %NEWVER%, so nothing was changed.
call :wait
exit /b 4

:failed
echo.
echo   Could not copy all files. Close Revit and run this file again. If it goes on,
echo   send a picture of this window to the person who gave you the file.
call :wait
exit /b 1
