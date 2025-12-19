@echo off
echo ========================================
echo Starting ESG Platform Backend
echo ========================================
echo.
echo Navigating to backend directory...
cd /d "%~dp0backend"

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Could not activate virtual environment!
    echo Creating new virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
)

echo.
echo Checking dependencies...
pip install -q -r requirements.txt

echo.
echo Downloading spaCy model (if not already downloaded)...
python -m spacy download en_core_web_sm 2>nul

echo.
echo Starting FastAPI backend server...
echo Backend API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/api/docs
echo.
echo NOTE: Make sure MongoDB is running!
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python main.py

pause
