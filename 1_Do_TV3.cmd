@echo off
setlocal
cd /d "%~dp0"
set "PATH=C:\msys64\ucrt64\bin;%PATH%"
if not exist build mkdir build
if not exist results mkdir results
set "OUT=results\TV3_%RANDOM%_%RANDOM%"
if exist "%OUT%" goto fail
echo Dang bien dich. Ket qua se nam trong %OUT%
g++ -std=c++17 -O2 tools\run_all.cpp src\common.cpp src\qs1.cpp src\qs2.cpp src\qs3.cpp src\qs4.cpp src\qs5.cpp src\qs6.cpp src\ms.cpp src\hs.cpp -Wl,--stack,268435456 -o build\run_tv3.exe || goto fail
g++ -std=c++17 -O2 tools\aggregate.cpp -o build\agg_tv3.exe || goto fail
g++ -std=c++17 -O2 tools\gen_data.cpp -o build\gen_tv3.exe || goto fail
build\gen_tv3.exe "build\input_tv3" 128000 || goto fail
echo Dang chay 1280 luot. QS1 co the mat nhieu phut. Khong tat cua so.
build\run_tv3.exe "build\input_tv3" "%OUT%" 128000 || goto fail
build\agg_tv3.exe "%OUT%\summary.csv" "%OUT%\raw_ALL.csv" || goto fail
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $r=Import-Csv '%OUT%\raw_ALL.csv'; $s=Import-Csv '%OUT%\summary.csv'; if($r.Count -ne 1280 -or $s.Count -ne 256 -or ($s | Where-Object reps -ne 5) -or ($r | Where-Object { $_.ok -notin @('1','true') })){exit 1}; @('TV3',('CPU '+(Get-CimInstance Win32_Processor).Name),('RAM GiB '+[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,2)),('OS '+(Get-CimInstance Win32_OperatingSystem).Caption),(g++ --version | Select-Object -First 1),'C++17 -O2, stack 256 MiB', (Get-Date -Format s)) | Set-Content -Encoding UTF8 '%OUT%\machine_TV3.txt'" || goto fail
echo PASS - %OUT%
if not defined TV3_AUTO echo Chay 2_Bao_cao.cmd de tao hinh, Word va PowerPoint.
if not defined TV3_AUTO pause
endlocal & set "TV3_RUN=%OUT%"
exit /b 0
:fail
echo LOI. Xem thong bao phia tren. Khong dung thu muc .partial.
if not defined TV3_AUTO pause
exit /b 1
