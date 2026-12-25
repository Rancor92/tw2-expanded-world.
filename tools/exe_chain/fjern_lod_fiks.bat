@echo off
rem Tar bort LOD-fiksen (loadlevelmargin/unloadlevelmargin): flytter parameters\AutoexecGame2.con til RCMusket_backup\lod_fiks\. Sletter ingenting.
cd /d "%~dp0"
if not exist "parameters\AutoexecGame2.con" (echo Finnes ikke, ingenting er endret & pause & exit /b)
if not exist "RCMusket_backup\lod_fiks" mkdir "RCMusket_backup\lod_fiks"
move "parameters\AutoexecGame2.con" "RCMusket_backup\lod_fiks\" >nul && echo Ferdig: LOD-fiksen er tatt bort.
pause
