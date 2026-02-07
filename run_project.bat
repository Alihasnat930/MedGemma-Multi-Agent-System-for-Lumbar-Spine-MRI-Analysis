@echo off
setlocal

REM Run backend API (FastAPI + Uvicorn) and Streamlit dashboard
pushd "%~dp0backend"

REM Ensure virtual environment exists
if not exist "myenv\Scripts\activate.bat" (
  echo Virtual environment not found at backend\myenv. Create it and install requirements first.
  popd
  exit /b 1
)

REM Activate environment
call "myenv\Scripts\activate.bat"

REM Start API on port 8001 to match Dashboard.py API_URL
start "backend-api" cmd /k "uvicorn main:app --host 0.0.0.0 --port 8001 --reload"

REM Start Streamlit dashboard on port 8501
start "dashboard" cmd /k "streamlit run Dashboard.py --server.port 8501 --server.address 0.0.0.0 --browser.gatherUsageStats false"

popd
endlocal
