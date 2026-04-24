@echo off
echo ========================================
echo Mini-Lab Test Suite
echo ========================================
echo.

echo Waiting for services to start...
timeout /t 5 /nobreak >nul

echo 1. Testing health checks...
python tests\test_runner.py --test health

echo.
echo 2. Testing business rules...
python tests\test_runner.py --test rules

echo.
echo 3. Testing complete workflow...
python tests\test_runner.py --test workflow

echo.
echo ========================================
echo Tests completed!
echo Check test_report.html for details
echo ========================================
pause