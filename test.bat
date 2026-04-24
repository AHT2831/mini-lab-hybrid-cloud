@echo off
chcp 65001 >nul
echo ====================================
echo Mini-Lab 混合云应用 - 测试脚本
echo ====================================
echo.

echo 等待服务启动...
timeout /t 5 /nobreak >nul

echo 1. 测试健康检查...
echo   Presentation Service:
curl http://localhost:5000/health
echo.
echo   Workflow Service:
curl http://localhost:5002/health
echo.
echo   Data Service:
curl http://localhost:5001/health
echo.

echo 2. 测试有效提交...
set "json={\"title\": \"Spring Hackathon\", \"description\": \"Annual programming competition for university students\", \"image_filename\": \"poster.jpg\"}"
curl -X POST http://localhost:5000/submit -H "Content-Type: application/json" -d "%json%"
echo.

echo 3. 测试描述太短...
set "json={\"title\": \"Test Event\", \"description\": \"Short\", \"image_filename\": \"event.jpg\"}"
curl -X POST http://localhost:5000/submit -H "Content-Type: application/json" -d "%json%"
echo.

echo ====================================
echo 测试完成！
echo 打开浏览器访问: http://localhost:5000
echo 进行完整的功能测试
echo ====================================
pause
