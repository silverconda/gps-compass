@echo off
setlocal
cd /d "%~dp0" || goto fail
set "BASE=py -3.4"
if not "%~1"=="" set BASE="%~1"
%BASE% -c "import sys,struct;assert sys.version_info[:2]==(3,4) and struct.calcsize('P')==8" 2>nul && goto ready
if not "%~1"=="" goto fail
set BASE="C:\Python34\python.exe"
%BASE% -c "import sys,struct;assert sys.version_info[:2]==(3,4) and struct.calcsize('P')==8" || goto fail
:ready
if not exist ".venv\Scripts\python.exe" %BASE% -m venv .venv
if errorlevel 1 goto fail
set "V=.venv\Scripts\python.exe"
"%V%" -c "import sys,struct;assert sys.version_info[:2]==(3,4) and struct.calcsize('P')==8" || goto fail
"%V%" -m pip --disable-pip-version-check install --no-index --no-deps wheels\pip-19.1.1-py2.py3-none-any.whl || goto fail
"%V%" -m pip --isolated --disable-pip-version-check install --no-index --find-links=wheels --only-binary=:all: --require-hashes -r requirements-34.txt || goto fail
"%V%" -m pip check || goto fail
"%V%" -c "import pandas,scipy.linalg;from PIL import Image;assert scipy.linalg.det([[2.]])==2." || goto fail
"%V%" echo_sweep.py || goto fail
echo Ready. The legacy example produced echo-sweep.csv and echo-sweep.png in this folder.
pause
exit /b 0
:fail
echo Legacy setup failed. If necessary run install-legacy.cmd "C:\path\to\Python34\python.exe".
pause
exit /b 1
