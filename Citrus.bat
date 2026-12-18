@echo off
rem The Citrus Executor. Extra words pass through, so "Citrus.bat open my-script.lua" opens that script,
rem and "Citrus.bat check my-script.lua" checks it without the app.
cd /d "%~dp0"
set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY py -3.14 -c "" >nul 2>&1 && set "PY=py -3.14"
if not defined PY python -c "" >nul 2>&1 && set "PY=python"
if not defined PY (
    echo Citrus needs Python 3.14 or newer: https://www.python.org/downloads/
    pause
    exit /b 1
)
%PY% -c "import textual, numpy, lupa" >nul 2>&1
if errorlevel 1 (
    echo The executor needs textual, numpy and lupa.
    choice /m "Install them now from requirements-app.txt"
    if errorlevel 2 exit /b 1
    %PY% -m pip install -r requirements-app.txt || ( pause & exit /b 1 )
)
%PY% -B -m citrus %*
if errorlevel 1 pause
