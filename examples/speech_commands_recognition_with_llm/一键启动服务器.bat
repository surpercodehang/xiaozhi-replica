@echo off
chcp 65001 >nul
REM 设置 UTF-8 编码以支持 emoji 和中文

echo ============================================================
echo ESP32 智能语音助手 - 一键启动脚本
echo ============================================================
echo.

REM 进入服务器目录
cd /d "%~dp0server"

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python
    echo    请先安装 Python 3.8 或更高版本
    echo    下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python 版本:
python --version
echo.

REM 检查依赖包
echo 📦 检查依赖包...
pip show websockets >nul 2>&1
if errorlevel 1 (
    echo ⚠️  未安装 websockets，正在安装...
    pip install websockets
)

pip show pydub >nul 2>&1
if errorlevel 1 (
    echo ⚠️  未安装 pydub，正在安装...
    pip install pydub
)

pip show dashscope >nul 2>&1
if errorlevel 1 (
    echo ⚠️  未安装 dashscope，正在安装...
    pip install dashscope
)

echo ✅ 依赖包检查完成
echo.

REM 检查环境变量
if "%DASHSCOPE_API_KEY%"=="" (
    echo ⚠️  警告: 未设置 DASHSCOPE_API_KEY 环境变量
    echo    将使用代码中的默认配置
    echo.
)

if "%BAILIAN_APP_ID%"=="" (
    echo ⚠️  警告: 未设置 BAILIAN_APP_ID 环境变量
    echo    将使用代码中的默认配置
    echo.
)

REM 显示网络信息
echo 📡 网络信息:
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /C:"IPv4"') do (
    echo    本机 IP: %%a
)
echo.

echo ============================================================
echo 🚀 正在启动 WebSocket 服务器...
echo ============================================================
echo.
echo 💡 提示:
echo    - 服务器启动后，请记下显示的 IP 地址
echo    - ESP32 需要配置为这个 IP 地址才能连接
echo    - 按 Ctrl+C 停止服务器
echo.
echo ============================================================
echo.

REM 启动服务器
python server_bailian.py

REM 如果服务器异常退出
echo.
echo ⚠️  服务器已停止
pause
