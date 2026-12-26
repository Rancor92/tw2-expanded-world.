@echo off
rem Henter roranimasjon og mannskap fra Ravens Cry. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_mannskap_rc.ps1"
pause
