@echo off
rem Exporta a CAST. Sin nombres, todos. Ejemplos: exporta vera omar   /   exporta -Completo luna
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0exporta.ps1" %*
set R=%errorlevel%
echo %cmdcmdline% | find /i "/c" >nul && pause
exit /b %R%
