@echo off
setlocal
cd /d "%~dp0"
if not exist build mkdir build
set "P=build\tv3env\Scripts\python.exe"
if exist "%P%" goto deps
py -3 --version >nul 2>&1
if errorlevel 1 (
    python -m venv build\tv3env
) else (
    py -3 -m venv build\tv3env
)
if not exist "%P%" goto fail
:deps
"%P%" -c "import docx,matplotlib,numpy" >nul 2>&1
if errorlevel 1 (
    "%P%" -m pip install matplotlib numpy python-docx
    if errorlevel 1 goto fail
)
"%P%" tv3\report.py %*
if errorlevel 1 goto fail
if not defined TV3_AUTO pause
exit /b 0
:fail
echo LOI tao bao cao. Kiem tra Python 3, Internet va file CSV. So do van nam trong results.
if not defined TV3_AUTO pause
exit /b 1
