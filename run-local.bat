@echo off
REM Start the NOS ERP on this computer. Data stays in %USERPROFILE%\NOS-data.
setlocal
cd /d "%~dp0"
if not defined NOS_DATA_DIR set "NOS_DATA_DIR=%USERPROFILE%\NOS-data"
if not defined NOS_SEED_DIR set "NOS_SEED_DIR=%~dp0..\nos-erp-data"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python 3.11 or newer is required: https://www.python.org/downloads/windows/
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  %PY% -m venv .venv || goto :error
)
call ".venv\Scripts\activate.bat"
python -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto :error
python manage.py migrate --verbosity 0 || goto :error
python manage.py first_run --seed "%NOS_SEED_DIR%" || goto :error

echo.
echo NOS ERP is running at http://127.0.0.1:8000  (close this window to stop it)
start "" "http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000 --noreload
goto :eof

:error
echo Something failed. Copy the messages above and send them to the dev team.
pause
exit /b 1
