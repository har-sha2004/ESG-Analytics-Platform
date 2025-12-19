@echo off
echo ========================================
echo Starting ESG Platform Frontend
echo ========================================
echo.
echo Navigating to frontend directory...
cd /d "%~dp0frontend"

echo.
echo Checking if node_modules exists...
if not exist "node_modules\" (
    echo node_modules not found. Installing dependencies...
    echo This may take a few minutes...
    call npm install
    if errorlevel 1 (
        echo ERROR: npm install failed!
        pause
        exit /b 1
    )
    echo Dependencies installed successfully!
) else (
    echo node_modules found. Skipping installation.
)

echo.
echo Starting Vite development server...
echo Frontend will be available at: http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

call npm run dev

pause
