@echo off
setlocal
cd /d "%~dp0" || goto fail
set "PYTHONUTF8=1"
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
pause
exit /b 0
:fail
echo Installation or verification failed. See the message above.
pause
exit /b 1
