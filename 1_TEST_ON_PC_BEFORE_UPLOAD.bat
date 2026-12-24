@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ruby Mail Original + Emerald Mail + Mail Studio PC Launcher
color 0A
echo ===========================================================================
echo   1. Ruby Mail Original (Standalone Pure Ruby Crimson - Unlocked)
echo   2. Emerald Mail Studio (New Standalone Emerald System - Unlocked)
echo   3. Mail Studio All-in-One (Ruby + DownloaderBaba + Emerald - Unlocked)
echo   4. Mail Admin Master Panel (Per-Client Mail Control + Firebase Guide)
echo   5. Ruby Mail Client (Licensed Smart Key Edition)
echo   6. Mail Studio Client (Admin-Controlled Provider Client Edition)
echo ===========================================================================
set /p CH="Select 1..6 (Default=1): "
where py >nul 2>nul && set PY_CMD=py || set PY_CMD=python
%PY_CMD% -m pip install flask requests pywebview --quiet
if "%CH%"=="2" ( cd /d "%~dp0pc_personal_emerald_mail" && %PY_CMD% mail_app.py ) ^
else if "%CH%"=="3" ( cd /d "%~dp0pc_personal_mail_studio" && %PY_CMD% mail_app.py ) ^
else if "%CH%"=="4" ( cd /d "%~dp0pc_admin_mail_panel" && %PY_CMD% admin_master_app.py ) ^
else if "%CH%"=="5" ( cd /d "%~dp0pc_client_ruby_mail" && %PY_CMD% mail_app.py ) ^
else if "%CH%"=="6" ( cd /d "%~dp0pc_client_mail_studio" && %PY_CMD% mail_app.py ) ^
else ( cd /d "%~dp0pc_personal_ruby_original" && %PY_CMD% mail_app.py )
pause
