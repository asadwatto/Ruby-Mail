@echo off
chcp 65001 >nul
cd /d "%~dp0"
title One-Click GitHub Uploader (Mail Studio Pro V6 - 8 EXEs + 8 APKs)
color 0B
where git >nul 2>nul
if errorlevel 1 goto :NO_GIT

set "REPO_URL="
set /p REPO_URL="Paste GitHub Repo URL (e.g. https://github.com/asadwatto/Mail-Persnal.git): "
if "%REPO_URL%"=="" exit /b

if not exist ".git" git init
git config user.name "Asad Watto"
git config user.email "asadwatto6023@gmail.com"
git remote remove origin >nul 2>nul
git remote add origin "%REPO_URL%"
git branch -M main
git add -A
git commit -m "Mail Studio Pro V6: 8 Pro Apps + Pure OLED + Verified Writable KVdb Cloud + Resizable Dual-Mode Floating Box + 1x/2x Counter + Prev/Next Admin Control"
git push -u origin main --force
echo.
echo [SUCCESS] Uploaded Mail Studio Pro V6! Open GitHub Actions / Releases in 4-5 minutes to download all 8 APKs & 8 EXEs!
pause
exit /b 0

:NO_GIT
echo [ERROR] Please install Git for Windows first, or upload SOURCE_BUNDLE_V6.zip + build_mail_studio.yml on GitHub Web!
pause
exit /b 1
