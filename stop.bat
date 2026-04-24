@echo off
chcp 65001 >nul
echo ====================================
echo Mini-Lab 混合云应用 - 停止服务
echo ====================================
echo.

echo 1. 停止所有 Python 服务...
taskkill /f /im python.exe 2>nul
taskkill /f /im pythonw.exe 2>nul

echo 2. 关闭相关命令窗口...
taskkill /f /fi "WINDOWTITLE eq Data Service" 2>nul
taskkill /f /fi "WINDOWTITLE eq Workflow Service" 2>nul
taskkill /f /fi "WINDOWTITLE eq Presentation Service" 2>nul

echo.
echo 所有服务已停止！
echo 按任意键退出...
pause >nul
