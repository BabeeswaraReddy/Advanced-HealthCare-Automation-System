@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0pull_2026_files.py"
    goto finished
)
where python >nul 2>nul
if not errorlevel 1 (
    python "%~dp0pull_2026_files.py"
    goto finished
)
echo Python 3 was not found. Install Python 3 and try again.
:finished
echo.
echo Press any key to close this window.
pause >nul
