@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "PROJECT_ROOT=%~dp0"
pushd "%PROJECT_ROOT%" >nul 2>&1

rem Target URL and port for Dawn's Resilience dashboards
set "TARGET_URL=http://127.0.0.1:5110/"
set "PORT=5110"

rem Prefer .venv\Scripts\python.exe if present, otherwise fall back to py/python on PATH
set "PYTHON_EXE="
if exist "%PROJECT_ROOT%.venv\Scripts\python.exe" (
	set "PYTHON_EXE=%PROJECT_ROOT%.venv\Scripts\python.exe"
) else (
	for %%P in (py python) do (
		%%P --version >nul 2>&1
		if !errorlevel! EQU 0 (
			set "PYTHON_EXE=%%P"
			goto :python_ready
		)
	)
)

:python_ready
if not defined PYTHON_EXE (
	echo Could not find Python 3.10+. Install Python or create a .venv before running this launcher.
	goto :fail
)
echo Using Python interpreter: %PYTHON_EXE%

rem Ensure Flask is available; if missing, install requirements.txt
"%PYTHON_EXE%" -c "import flask" >nul 2>&1
if errorlevel 1 (
	if not exist requirements.txt (
		echo Flask is missing and requirements.txt is not present.
		goto :fail
	)
	echo Installing Python dependencies from requirements.txt...
	"%PYTHON_EXE%" -m pip install -r requirements.txt || goto :fail
)

if /I "%SKIP_SERVER%"=="1" (
	echo SKIP_SERVER=1 detected ^- not starting the Flask server from this launcher.
) else (
	set "SERVER_ALREADY_RUNNING=0"
	call :wait_for_server 1
	if "!SERVER_READY!"=="1" (
		set "SERVER_ALREADY_RUNNING=1"
		echo Detected an existing Flask server on port %PORT%; reusing it.
	) else (
		call :start_server || goto :fail
		call :wait_for_server 40
	)
	if "!SERVER_READY!"=="1" (
		if "!SERVER_ALREADY_RUNNING!"=="1" (
			echo Flask server already running and reachable on port %PORT%.
		) else (
			echo Flask server confirmed on port %PORT%.
		)
	) else (
		echo WARNING: Unable to confirm the server on port %PORT%. The page may fail to load.
	)
)

if /I "%SKIP_BROWSER%"=="1" (
	echo SKIP_BROWSER=1 detected ^- skipping the browser launch step.
) else (
	call :launch_browser
)

goto :cleanup

:start_server
echo Launching Dawn's Resilience Flask server in a dedicated window...
start "DawnResilienceServer" /D "%PROJECT_ROOT%" "%PYTHON_EXE%" app.py
if errorlevel 1 (
	echo Failed to create the Flask server process.
	exit /b 1
)
exit /b 0

:wait_for_server
setlocal EnableDelayedExpansion
set "MAX_WAIT=%~1"
if "%MAX_WAIT%"=="" set "MAX_WAIT=30"
for /l %%i in (1,1,%MAX_WAIT%) do (
	"%PYTHON_EXE%" -c "import socket; socket.create_connection(('127.0.0.1', %PORT%), timeout=1).close()" >nul 2>&1
	set "PROBE_STATUS=!errorlevel!"
	if "!PROBE_STATUS!"=="0" (
		endlocal & set "SERVER_READY=1" & goto :EOF
	)
	timeout /t 1 /nobreak >nul
)
endlocal & set "SERVER_READY=0"
goto :EOF

:launch_browser
set "ChromePath=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if exist "%ChromePath%" goto :launch_chrome
if defined ProgramFiles(x86) (
	set "ChromePath=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
	if exist "%ChromePath%" goto :launch_chrome
)
echo Chrome not found in the default locations. Opening the URL with your default browser instead.
start "" "%TARGET_URL%"
goto :EOF

:launch_chrome
start "" "%ChromePath%" "%TARGET_URL%"
goto :EOF

:fail
echo.
echo Launch aborted. Review the message above, resolve the issue, and run launch_dashboard.bat again.
pause

:cleanup
popd >nul 2>&1
endlocal
exit /b 0
