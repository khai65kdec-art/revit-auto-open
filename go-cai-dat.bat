@echo off
rem Uninstalls Revit Auto Open (pyRevit): removes every schedule and the extension folder.
rem Task names: "RevitAutoOpen pyRevit 2026 #1214-193512", maybe followed by " (test)" or " (mo bu)" (catch-up).
set "TASKS=RevitAutoOpen pyRevit "
set "LEFT="
for /f %%N in ('powershell -NoProfile -NonInteractive -Command "$f = { @(Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.TaskName.StartsWith($env:TASKS) }) }; & $f | Unregister-ScheduledTask -Confirm:$false -ErrorAction SilentlyContinue; (& $f).Count"') do set "LEFT=%%N"
rmdir /S /Q "%APPDATA%\pyRevit\Extensions\RevitAutoOpen.extension" 2>nul
if "%LEFT%"=="0" (
  echo Uninstalled, all schedules removed. If Revit is open: pyRevit tab ^> Reload.
) else (
  echo The extension is removed, but some schedules could NOT be removed.
  echo Open Task Scheduler and delete the tasks whose names start with "%TASKS%".
)
echo ^(The log and old schedule files stay in "%APPDATA%\RevitAutoOpen-pyRevit", delete them yourself if you want.^)
pause
