@echo off
echo ========================================
echo Mini-Lab Local Implementation
echo ========================================
echo.

echo 1. Starting Data Service (Port 5001)...
start "Data Service" cmd /k "cd src\data-service && python app.py"
timeout /t 3 /nobreak >nul

echo 2. Starting Workflow Service (Port 5002)...
start "Workflow Service" cmd /k "cd src\workflow-service && python app.py"
timeout /t 3 /nobreak >nul

echo 3. Starting Presentation Service (Port 5000)...
start "Presentation Service" cmd /k "cd src\presentation-service && python app.py"
timeout /t 5 /nobreak >nul

echo.
echo All services started successfully!
echo.
echo Access URLs:
echo   Web Interface: http://localhost:5000
echo   Health Checks:
echo     Presentation: http://localhost:5000/health
echo     Workflow: http://localhost:5002/health
echo     Data: http://localhost:5001/health
echo.
echo Press any key to open browser...
pause
start http://localhost:5000