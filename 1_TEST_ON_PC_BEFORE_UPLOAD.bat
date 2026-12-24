@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Mail Studio Suite V2 (Simple Gmail UI + Secure 1-Week Admin)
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
echo   MAIL STUDIO SUITE V2 - SIMPLE GMAIL UI ^& SECURE ADMIN EDITION
echo ===========================================================================
echo   1. Ruby Mail (Personal Unlocked)
echo   2. Emerald Mail (Personal Unlocked)
echo   3. Mail Studio All-in-One (Personal Unlocked)
echo   4. Mail Admin Master (Secure 1-Week / 100-Limit + Live Requests)
echo   5. Ruby Client (1-Week / Daily Limit Client Edition)
echo   6. Mail Client (Admin-Controlled Multi-Mail Client Edition)
echo ===========================================================================
set "CH=1"
set /p CH="Select 1..6 (Default=1): "

"%PY_CMD%" -m pip install flask requests pywebview --quiet

if "%CH%"=="2" goto :RUN_2
if "%CH%"=="3" goto :RUN_3
if "%CH%"=="4" goto :RUN_4
if "%CH%"=="5" goto :RUN_5
if "%CH%"=="6" goto :RUN_6
goto :RUN_1

:RUN_1
cd /d "%~dp0pc_personal_ruby_original"
"%PY_CMD%" mail_app.py
goto :END

:RUN_2
cd /d "%~dp0pc_personal_emerald_mail"
"%PY_CMD%" mail_app.py
goto :END

:RUN_3
cd /d "%~dp0pc_personal_mail_studio"
"%PY_CMD%" mail_app.py
goto :END

:RUN_4
cd /d "%~dp0pc_admin_mail_panel"
"%PY_CMD%" admin_master_app.py
goto :END

:RUN_5
cd /d "%~dp0pc_client_ruby_mail"
"%PY_CMD%" mail_app.py
goto :END

:RUN_6
cd /d "%~dp0pc_client_mail_studio"
"%PY_CMD%" mail_app.py
goto :END

:END
pause
