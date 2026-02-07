@echo off
setlocal

REM Run backend API (FastAPI + Uvicorn) and Streamlit dashboard
REM %~dp0 already points to backend\ because this script lives there
pushd "%~dp0"

REM Ensure virtual environment exists; create and bootstrap if missing
if not exist "myenv\Scripts\activate.bat" (
  echo Virtual environment not found. Creating myenv...
  if exist "myenv" rmdir /s /q "myenv"
  py -3 -m venv myenv 2>nul || python -m venv myenv || goto :venv_error
  call "myenv\Scripts\activate.bat" || goto :venv_error
  echo Installing requirements...
  pip install --upgrade pip
  if exist "requirements.txt" (
    pip install -r requirements.txt || goto :venv_error
  ) else (
    echo requirements.txt not found; skipping dependency install.
  )
  echo Environment ready.
)

REM Activate environment
call "myenv\Scripts\activate.bat" || goto :venv_error

REM Ensure dependencies are installed (idempotent)
if exist "requirements.txt" (
  echo Ensuring requirements are installed...
  python -m pip install --upgrade pip
  python -m pip install -r requirements.txt || goto :venv_error
) else (
  echo requirements.txt not found; skipping dependency install.
)

echo.
echo ========================================
echo Starting FPY Project Services...
echo ========================================
echo Backend API will start on: http://localhost:8001
echo Streamlit Dashboard will start on: http://localhost:8501
echo ========================================
echo.

REM Start API on port 8001 to match Dashboard.py API_URL (activate env inside new shell)
start "FPY-Backend-API" cmd /k "call myenv\Scripts\activate.bat ^&^& python -m uvicorn main:app --host 0.0.0.0 --port 8001"

REM Wait a moment for API to start
timeout /t 5 /nobreak >nul

REM Start Streamlit dashboard on port 8501 (activate env inside new shell)
start "FPY-Dashboard" cmd /k "call myenv\Scripts\activate.bat ^&^& python -m streamlit run Dashboard.py --server.port 8501 --server.address 0.0.0.0 --browser.gatherUsageStats false"

echo.
echo Services are starting in separate windows...
echo Backend API: http://localhost:8001
echo Dashboard: http://localhost:8501
echo.
echo Press any key to exit this window (services will continue running)...
pause >nul

goto :end

:venv_error
echo Failed to prepare virtual environment. Exiting.
popd
endlocal
exit /b 1

:end
popd
endlocal
