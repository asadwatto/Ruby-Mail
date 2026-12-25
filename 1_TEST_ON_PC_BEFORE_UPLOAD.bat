@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Mail Studio Pro Suite V6 (8 OLED Pro Apps: Baba Mail Pro + Baba Client Pro + Ruby Pro + Ruby Client Pro + Emerald Pro + Studio Pro + Admin Pro + Mail Client Pro)
color 0B

set "PY_CMD="
python -c "import sys" >nul 2>nul
if %errorlevel%==0 set "PY_CMD=python"
if defined PY_CMD goto :FOUND_PY

py -3 -c "import sys" >nul 2>nul
if %errorlevel%==0 set "PY_CMD=py -3"
if defined PY_CMD goto :FOUND_PY

for /d %%D in ("%LocalAppData%\Programs\Python\Python3*") do (
    if exist "%%D\python.exe" set "PY_CMD=%%D\python.exe"
)
if defined PY_CMD goto :FOUND_PY

for /d %%D in ("%ProgramFiles%\Python3*") do (
    if exist "%%D\python.exe" set "PY_CMD=%%D\python.exe"
)
if defined PY_CMD goto :FOUND_PY

echo [ERROR] Python 3 is not installed! Please install Python 3.10+ first.
pause
exit /b 1

:FOUND_PY
echo ===========================================================================
echo   MAIL STUDIO PRO SUITE V9 - PURE BLACK OLED 10-APP COMPLETE EDITION
echo ===========================================================================
echo   1. Baba Mail Pro V6 (Personal Unlocked - @downloaderbaba.com)
echo   2. Baba Client Pro V6 (Client License-Locked - @downloaderbaba.com ONLY)
echo   3. Ruby Mail Pro V6 (Personal Unlocked - .cfd)
echo   4. Ruby Client Pro V6 (Client License-Locked - .cfd ONLY)
echo   5. Emerald Mail Pro V6 (Personal Unlocked)
echo   6. Mail Studio Pro V6 (Personal All-in-One Unlocked)
echo   7. Mail Admin Pro Master V9 (Verified KVdb + 1B Mode Toggle + Prev/Next + CSV)
echo   8. Mail Client Pro All V9 (OLED + Resizable Slim/Strip Float + 1x/2x Counter)
echo   9. Mail Studio 1B Pro Unlocked V9 (Personal + 1B Before/Current Redeem System ON!)
echo   10. Mail Client 1B Pro V9 (Client Locked + 1B Before/Current Redeem System ON!)
echo   11. Asad Ultra Admin Pro V9 (All-in-One Firebase + My Premium Dialog Admin!)
echo ===========================================================================
set "CH=11"
set /p CH="Select 1..11 (Default=11): "

"%PY_CMD%" -m pip install flask requests pywebview --quiet

if "%CH%"=="2" goto :RUN_2
if "%CH%"=="3" goto :RUN_3
if "%CH%"=="4" goto :RUN_4
if "%CH%"=="5" goto :RUN_5
if "%CH%"=="6" goto :RUN_6
if "%CH%"=="7" goto :RUN_7
if "%CH%"=="8" goto :RUN_8
if "%CH%"=="9" goto :RUN_9
if "%CH%"=="10" goto :RUN_10
if "%CH%"=="11" goto :RUN_11
goto :RUN_1

:RUN_1
cd /d "%~dp0pc_personal_baba_mail"
"%PY_CMD%" mail_app.py
goto :END

:RUN_2
cd /d "%~dp0pc_client_baba_mail"
"%PY_CMD%" mail_app.py
goto :END

:RUN_3
cd /d "%~dp0pc_personal_ruby_original"
"%PY_CMD%" mail_app.py
goto :END

:RUN_4
cd /d "%~dp0pc_client_ruby_mail"
"%PY_CMD%" mail_app.py
goto :END

:RUN_5
cd /d "%~dp0pc_personal_emerald_mail"
"%PY_CMD%" mail_app.py
goto :END

:RUN_6
cd /d "%~dp0pc_personal_mail_studio"
"%PY_CMD%" mail_app.py
goto :END

:RUN_7
cd /d "%~dp0pc_admin_mail_panel"
"%PY_CMD%" admin_master_app.py
goto :END

:RUN_8
cd /d "%~dp0pc_client_mail_studio"
"%PY_CMD%" mail_app.py
goto :END

:RUN_9
cd /d "%~dp0pc_personal_mail_studio_1b"
"%PY_CMD%" mail_app.py
goto :END

:RUN_10
cd /d "%~dp0pc_client_mail_studio_1b"
"%PY_CMD%" mail_app.py
goto :END

:RUN_11
cd /d "%~dp0pc_ultra_admin_panel"
"%PY_CMD%" ultra_admin_app.py
goto :END

:END
pause
