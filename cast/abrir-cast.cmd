@echo off
title CAST
cd /d "%~dp0"
where node >nul 2>nul || (echo Falta Node.js: instalalo desde https://nodejs.org & pause & exit /b 1)
node herramientas\servidor.mjs
if errorlevel 1 pause
