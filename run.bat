@echo off
chcp 65001 >nul
echo ====================================
echo Mini-Lab 混合云应用 - 启动服务
echo 不使用 Docker，纯 Python 实现
echo ====================================
echo.

echo 注意：将打开三个独立的命令窗口
echo 请不要关闭这些窗口
echo.

echo 1. 启动 Data Service (端口: 5001)...
start "Data Service" cmd /k "cd /d data-service && python app.py"
timeout /t 5 /nobreak >nul

echo 2. 启动 Workflow Service (端口: 5002)...
start "Workflow Service" cmd /k "cd /d workflow-service && python app.py"
timeout /t 5 /nobreak >nul

echo 3. 启动 Presentation Service (端口: 5000)...
start "Presentation Service" cmd /k "cd /d presentation-service && python app.py"
timeout /t 8 /nobreak >nul

echo.
echo 等待服务启动完成...
timeout /t 10 /nobreak >nul

echo ====================================
echo 服务启动完成！
echo ====================================
echo 1. 验证服务状态：
echo   运行以下命令测试：
echo   curl http://localhost:5000/health
echo   curl http://localhost:5001/health
echo   curl http://localhost:5002/health
echo.
echo 2. 访问应用界面：
echo   http://localhost:5000
echo.
echo 3. 按任意键打开浏览器...
pause
start http://localhost:5000
