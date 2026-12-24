@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ruby Mail + Instant Mail + 3-in-1 Mail Studio Launcher
color 0A
echo ===========================================================================
echo   1. Ruby Mail Original (Exact Dark Emerald Compact UI - 19 .cfd/.sbs Doms)
echo   2. Instant Mail (Exact White/Green #00C853 UI - 1TimeTech 16 Domains)
echo   3. Mail Studio 3-in-1 (Ruby + Instant Mail + Baba Worker Combined!)
echo   4. Mail Admin Master (Smart Key Generator + Live Client Accounts)
echo   5. Ruby Mail Client (Licensed Key Edition)
echo   6. Mail Studio 3-in-1 Client (Licensed Key Edition)
echo ===========================================================================
set /p CH="Select 1..6 (Default=1): "
where py >nul 2>nul && set PY=py || set PY=python
%PY% -m pip install flask requests --quiet
if "%CH%"=="2" ( cd /d "%~dp0pc_2_instant_mail" && %PY% app_main.py ) ^
else if "%CH%"=="3" ( cd /d "%~dp0pc_3_mail_studio_all" && %PY% app_main.py ) ^
else if "%CH%"=="4" ( cd /d "%~dp0pc_4_mail_admin" && %PY% app_main.py ) ^
else if "%CH%"=="5" ( cd /d "%~dp0pc_5_ruby_client" && %PY% app_main.py ) ^
else if "%CH%"=="6" ( cd /d "%~dp0pc_6_mail_studio_client" && %PY% app_main.py ) ^
else ( cd /d "%~dp0pc_1_ruby_mail" && %PY% app_main.py )
pause
