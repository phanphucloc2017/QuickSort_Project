@echo off
setlocal
cd /d "%~dp0"
set "TV3_AUTO=1"
call 1_Do_TV3.cmd
if errorlevel 1 goto fail
echo Hoan thanh phep do. Dang tao Word, PowerPoint va 24 hinh...
call 2_Bao_cao.cmd "%TV3_RUN%"
if errorlevel 1 goto fail
start "" explorer.exe "%CD%\%TV3_RUN%"
pause
exit /b 0
:fail
echo Dung vi co loi. Xem thong bao phia tren.
pause
exit /b 1
