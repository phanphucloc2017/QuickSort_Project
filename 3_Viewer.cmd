@echo off
setlocal
cd /d "%~dp0"
set "PATH=C:\msys64\ucrt64\bin;%PATH%"
if not exist build mkdir build
g++ -O2 -std=c++17 tools\viewer.cpp tools\frames_tv2.cpp tools\frames_tv3.cpp -o build\viewer_tv3.exe
if errorlevel 1 (pause & exit /b 1)
build\viewer_tv3.exe %*
