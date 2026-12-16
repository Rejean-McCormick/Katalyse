@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0launcher.py" %*
) else (
    python "%~dp0launcher.py" %*
)
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" (
    echo.
    echo Katalyse could not start. See the error above.
    pause
)
exit /b %RESULT%
