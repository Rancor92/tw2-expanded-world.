@echo off
rem Legger inn LOD-fiksen (AstrAy): parameters\AutoexecGame2.con med loadlevelmargin 3000 og unloadlevelmargin 4000.
rem Lager bare fila hvis den ikke finnes fra før. Angres med fjern_lod_fiks.bat.
cd /d "%~dp0"
if not exist "parameters" mkdir "parameters"
if exist "parameters\AutoexecGame2.con" (echo STOPP: parameters\AutoexecGame2.con finnes allerede, ingenting er endret & pause & exit /b)
(echo loadlevelmargin 3000& echo unloadlevelmargin 4000)> "parameters\AutoexecGame2.con"
type "parameters\AutoexecGame2.con"
echo Ferdig: LOD-fiksen er lagt inn.
pause
