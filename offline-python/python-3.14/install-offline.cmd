@echo off
rem Offline setup for the GPS L1 compass simulations (Windows x64, CPython 3.14).
rem Usage: install-offline.cmd ["C:\path\to\python.exe"]
rem Without an argument it tries "py -3.14", then "python" on PATH.
setlocal
cd /d "%~dp0" || goto fail
set "PYTHONUTF8=1"
if "%~1"=="" goto search
set BASE="%~1"
%BASE% check_target.py || goto fail
goto chosen
:search
set "BASE=py -3.14"
%BASE% check_target.py 2>nul && goto chosen
set "BASE=python"
%BASE% check_target.py || goto fail
:chosen
if exist ".venv\Scripts\python.exe" goto existing
%BASE% -m venv .venv || goto fail
:existing
".venv\Scripts\python.exe" check_target.py || goto fail
".venv\Scripts\python.exe" -m pip --isolated --disable-pip-version-check install --no-index --find-links=wheels --only-binary=:all: --require-hashes -r requirements-win314.txt || goto fail
".venv\Scripts\python.exe" -m pip --disable-pip-version-check check || goto fail
".venv\Scripts\python.exe" smoke_test.py || goto fail
echo Ready. Use the Python at "%CD%\.venv\Scripts\python.exe".
if not defined L1_NO_PAUSE pause
exit /b 0
:fail
echo Installation or verification failed. See the message above.
echo If Python 3.14 was not found, run: install-offline.cmd "C:\path\to\python.exe"
if not defined L1_NO_PAUSE pause
exit /b 1
