@echo off
setlocal
cd /d "%~dp0"
set "PY="
call :try py -3.13
call :try py -3.12
call :try py -3.11
call :try py -3.10
call :try python
if not defined PY goto fehlt
echo Verwende %PY%
rem Eine von einem anderen Rechner mitkopierte .venv laeuft hier nicht: neu anlegen
if not exist .venv\Scripts\python.exe goto anlegen
.venv\Scripts\python -c "import sys" >nul 2>&1
if not errorlevel 1 goto pakete
echo Vorhandene .venv passt nicht zu diesem Rechner, lege sie neu an
rmdir /s /q .venv
:anlegen
%PY% -m venv .venv
if not exist .venv\Scripts\python.exe goto kaputt
:pakete
.venv\Scripts\python -m pip install --upgrade pip -q
.venv\Scripts\python -m pip install -r requirements.txt
if errorlevel 1 goto kaputt
.venv\Scripts\python -m motion doctor
set "RC=%errorlevel%"
goto ende

:try
if defined PY exit /b 0
%* -c "import sys;sys.exit(0 if (3,10)<=sys.version_info[:2]<=(3,13) and sys.maxsize>2**32 else 1)" >nul 2>&1
if "%errorlevel%"=="0" set "PY=%*"
exit /b 0

:fehlt
echo Kein passendes Python gefunden (3.10 bis 3.13, 64 Bit).
echo Installieren mit:  winget install Python.Python.3.12
echo Danach ein neues Fenster oeffnen und setup.bat noch einmal starten.
set "RC=1"
goto ende

:kaputt
echo Einrichtung fehlgeschlagen, Meldung oben lesen.
set "RC=1"

:ende
rem Bei Doppelklick bleibt das Fenster kurz offen, ohne Tastatur geht es sofort weiter
timeout /t 60 2>nul
exit /b %RC%
