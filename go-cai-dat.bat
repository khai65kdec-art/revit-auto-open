@echo off
rem Go Revit Auto Open (pyRevit): xoa moi lich hen gio va thu muc extension.
rem Ten lich: "RevitAutoOpen pyRevit 2026 #1214-193512", co the them " (test)" hoac " (mo bu)".
set "TASKS=RevitAutoOpen pyRevit "
set "LEFT="
for /f %%N in ('powershell -NoProfile -NonInteractive -Command "$f = { @(Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.TaskName.StartsWith($env:TASKS) }) }; & $f | Unregister-ScheduledTask -Confirm:$false -ErrorAction SilentlyContinue; (& $f).Count"') do set "LEFT=%%N"
rmdir /S /Q "%APPDATA%\pyRevit\Extensions\RevitAutoOpen.extension" 2>nul
if "%LEFT%"=="0" (
  echo Da go xong, da xoa het lich hen. Neu Revit dang mo: tab pyRevit ^> Reload.
) else (
  echo Da go extension, nhung CHUA xoa het lich hen.
  echo Mo Task Scheduler va xoa tay cac tac vu ten bat dau bang "%TASKS%".
)
echo ^(Nhat ky va lich cu van giu o "%APPDATA%\RevitAutoOpen-pyRevit", xoa tay neu muon.^)
pause
