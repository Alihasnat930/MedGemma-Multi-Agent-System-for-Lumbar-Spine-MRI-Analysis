@echo off
echo ========================================
echo Starting FPY Project - Integrated System
echo ========================================
echo MedGemma Agentic Workflow + CNN Classification
echo.

cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "myenv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please run start.bat first to set up the environment.
    pause
    exit /b 1
)

echo ========================================
echo System Components:
echo ========================================
echo [1] FastAPI Backend with Agents
echo [2] Streamlit Dashboard UI
echo [3] CNN Models (mvc_best.h5, mvc_ofit.h5)
echo [4] MedGemma Agentic Workflow (5 agents)
echo ========================================
echo.

echo Starting Backend API on port 8001...
echo (TensorFlow may take 10-20 seconds to initialize)
start "FPY-Backend-API" cmd /k "call myenv\Scripts\activate.bat && python -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload"

echo Waiting for backend to start...
timeout /t 15 /nobreak >nul

echo Starting Streamlit Dashboard on port 8501...
start "FPY-Dashboard" cmd /k "call myenv\Scripts\activate.bat && python -m streamlit run Dashboard.py --server.port 8501 --server.address 0.0.0.0 --browser.gatherUsageStats false"

echo.
echo ========================================
echo FPY Project is starting!
echo ========================================
echo Backend API: http://localhost:8001
echo Dashboard: http://localhost:8501
echo API Docs: http://localhost:8001/docs
echo ========================================
echo.
echo ANALYSIS MODES AVAILABLE:
echo [CNN Only] - Fast traditional classification
echo [Agentic Workflow] - Multi-agent reasoning
echo [Hybrid] - CNN + Agent enhancement
echo ========================================
echo.
echo Two windows will open - do not close them!
echo The dashboard will open automatically in your browser
echo Press any key to close this launcher window...
pause >nul
