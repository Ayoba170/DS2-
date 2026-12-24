@echo off
cd /d "%~dp0"
set PY=python
python -c "exit()" >nul 2>nul || set PY=py
%PY% -c "exit()" >nul 2>nul || goto pasdepython
%PY% -c "import flask, requests" 2>nul || %PY% -m pip install -r requirements.txt
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
%PY% app.py
pause
exit /b
:pasdepython
echo Python introuvable. Installez-le depuis python.org et cochez Add to PATH.
pause
