@echo off
echo ========================================
echo  Python 练习平台 - 一键启动
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] 安装依赖...
call npm install --silent 2>nul
if %errorlevel% neq 0 (
    echo npm install 失败，尝试安装...
    call npm install
)

echo [2/2] 启动前后端...
echo.
npm run dev
pause
