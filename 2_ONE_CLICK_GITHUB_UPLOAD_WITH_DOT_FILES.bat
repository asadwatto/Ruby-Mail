@echo off
chcp 65001 >nul
cd /d "%~dp0"
title One-Click GitHub Uploader (Ruby + Emerald + Mail Studio Suite)
color 0A
where git >nul 2>nul || ( echo [ERROR] Install Git first! && pause && exit /b )
set /p REPO_URL="Paste your GitHub Repo URL (https://github.com/asadwatto/Mail-Persnal.git): "
if "%REPO_URL%"=="" exit /b
if not exist ".git" git init
git config user.name "Asad Watto"
git config user.email "asadwattoo6023@gmail.com"
git remote remove origin >nul 2>nul
git remote add origin "%REPO_URL%"
git fetch origin main >nul 2>nul
if %errorlevel%==0 git reset --soft origin/main >nul 2>nul
git branch -M main
git add -A
git commit -m "Ruby Mail Original + Emerald Mail + Mail Studio Complete Release"
git push -u origin main
if errorlevel 1 git push -u origin main --force-with-lease
echo [SUCCESS] Uploaded! Check GitHub Actions & Releases in 4-5 minutes!
pause
