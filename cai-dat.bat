@echo off
rem Revit Auto Open (pyRevit) - cai dat cho rieng ban, khong can quyen admin.
rem Tac gia: Nguyen Sy Khai (ARC)
set "SRC=%~dp0RevitAutoOpen.extension"
set "DST=%APPDATA%\pyRevit\Extensions\RevitAutoOpen.extension"
if not exist "%SRC%\startup.py" (
  echo Khong thay thu muc RevitAutoOpen.extension canh file nay. Hay giai nen het file zip roi chay lai.
  pause & exit /b 1
)
if not exist "%APPDATA%\pyRevit" (
  echo Chua thay pyRevit tren may nay. Hay cai pyRevit truoc ^(hoac nho IT^).
  pause & exit /b 1
)
robocopy "%SRC%" "%DST%" /MIR /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 (echo Loi khi chep file. & pause & exit /b 1)
echo.
echo Da cai xong vao: %DST%
echo.
echo Buoc tiep theo: mo Revit (hoac neu Revit dang mo: tab pyRevit ^> Reload).
echo Se thay tab "Auto Open" voi 3 nut: Hen gio mo file nay, Lich cua toi, Kiem tra may.
echo.
pause
