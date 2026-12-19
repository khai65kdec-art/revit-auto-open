@echo off
rem Go Revit Auto Open (pyRevit): xoa lich hen gio va thu muc extension.
for %%V in (2022 2023 2024 2025 2026 2027) do (
  schtasks /Delete /TN "RevitAutoOpen pyRevit %%V" /F >nul 2>&1
  schtasks /Delete /TN "RevitAutoOpen pyRevit %%V (test)" /F >nul 2>&1
)
rmdir /S /Q "%APPDATA%\pyRevit\Extensions\RevitAutoOpen.extension" 2>nul
echo Da go xong. Neu Revit dang mo: tab pyRevit ^> Reload.
echo (Nhat ky va lich cu van giu o %APPDATA%\RevitAutoOpen-pyRevit, xoa tay neu muon.)
pause
