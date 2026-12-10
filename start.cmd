@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto fail
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || goto fail
"%PY%" configure.py || goto fail
"%PY%" manage.py migrate || goto fail
"%PY%" manage.py seed || goto fail
"%PY%" manage.py collectstatic --noinput || goto fail
echo http://127.0.0.1:8000/signup/
"%PY%" -m waitress --listen=127.0.0.1:8000 studio.wsgi:application
:fail
pause
