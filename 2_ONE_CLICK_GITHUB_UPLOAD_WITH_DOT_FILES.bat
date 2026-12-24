@echo off
chcp 65001 >nul
cd /d "%~dp0"
title One-Click GitHub Uploader (Mail Studio V4 - 7 EXEs + 7 APKs)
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
git commit -m "Mail Studio V4: Verified Tick + Native Mini Float + Live Cloud Delete/Sync + 5000 Preload + 1-by-1 + Baba Mail #1"
git push -u origin main --force
echo.
echo [SUCCESS] Uploaded V4! Open GitHub Actions / Releases in 4-5 minutes to download all 7 APKs & 7 EXEs!
pause
exit /b 0

:NO_GIT
echo [ERROR] Please install Git for Windows first, or upload SOURCE_BUNDLE.zip + build_mail_studio.yml on GitHub Web!
pause
exit /b 1
