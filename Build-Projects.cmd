@echo off
cd /d "%~dp0"
cscript //nologo "%~dp0Build-Projects.vbs"
if errorlevel 1 echo Build stopped. See the error above and the macro-editor alternative in START-HERE.md.
pause
