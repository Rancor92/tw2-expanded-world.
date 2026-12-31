@echo off
rem Henter RCs bombekast, granat og eksplosjon fra Ravens Cry til RCMusket_staging\bombe_rc. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_bombe_rc.ps1"
pause
