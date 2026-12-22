@echo off
rem Compila los estilos con el sass de SYX. Solo hace falta si cambias algo en scss\.
setlocal
if "%SYX%"=="" set SYX=C:\GIT\SYX
cd /d "%~dp0.."
node "%SYX%\node_modules\sass\sass.js" --no-source-map --quiet --load-path="%SYX%\scss" --load-path=scss scss\syx-cast.scss:css\syx-cast.css scss\app.scss:css\app.css || exit /b 1
node "%SYX%\scripts\build-tintas-respaldo.js" css\syx-cast.css scss\tema\_tintas-respaldo.scss || exit /b 1
node "%SYX%\node_modules\sass\sass.js" --no-source-map --quiet --load-path="%SYX%\scss" --load-path=scss scss\syx-cast.scss:css\syx-cast.css || exit /b 1
echo Estilos compilados en css\
