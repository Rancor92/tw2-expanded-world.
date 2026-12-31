@echo off
rem Henter PotFFs kampanjefiler (quester, skript) fra DLC_PIRATES_PC.wd til RCMusket_staging\potff_kamp. Leser bare; endrer ingen spillfiler.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0hent_potff.ps1"
pause
