@echo off
chcp 65001 >nul
echo ====================================
echo Mini-Lab 混合云应用 - 安装依赖
echo ====================================
echo.

echo 1. 检查Python环境...
python --version
if errorlevel 1 (
  echo 错误: Python未安装，请先安装Python 3.9+
  pause
  exit /b 1
)

echo 2. 安装Data Service依赖...
cd data-service
pip install -r requirements.txt
cd ..

echo 3. 安装Workflow Service依赖...
cd workflow-service
pip install -r requirements.txt
cd ..

echo 4. 安装Presentation Service依赖...
cd presentation-service
pip install -r requirements.txt
cd ..

echo.
echo ====================================
echo 依赖安装完成！
echo 接下来可以运行: run.bat
echo ====================================
pause
