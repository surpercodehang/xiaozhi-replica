@echo off
chcp 65001 >nul 2>&1
REM 设置 UTF-8 编码

title ESP32 WebSocket 服务器

echo.
echo ════════════════════════════════════════════════════════════
echo   ESP32 智能语音助手 - WebSocket 服务器智能启动
echo ════════════════════════════════════════════════════════════
echo.

REM ======== 第1步：检查端口占用 ========
echo [1/4] 检查端口占用...

netstat -ano | findstr ":8888" >nul 2>&1
if %errorlevel% equ 0 (
    echo.
    echo ⚠️  检测到 8888 端口被占用！
    echo.
    
    REM 获取占用端口的 PID
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8888" ^| findstr "LISTENING"') do (
        set PID=%%a
        goto :found_pid
    )
    
    :found_pid
    echo 占用进程 PID: !PID!
    echo.
    echo 正在自动清理旧进程...
    taskkill /F /PID !PID! >nul 2>&1
    
    if %errorlevel% equ 0 (
        echo ✅ 旧进程已清理
        timeout /t 2 /nobreak >nul
    ) else (
        echo ❌ 清理失败，尝试关闭所有 Python 进程...
        taskkill /F /IM python.exe >nul 2>&1
        timeout /t 2 /nobreak >nul
    )
) else (
    echo ✅ 端口 8888 可用
)

echo.

REM ======== 第2步：检查 Python ========
echo [2/4] 检查 Python 环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误: 未找到 Python
    echo.
    echo 请先安装 Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYVER=%%i
echo ✅ Python 版本: %PYVER%
echo.

REM ======== 第3步：检查依赖 ========
echo [3/4] 检查依赖包...

set MISSING=0

pip show websockets >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  缺少 websockets，正在安装...
    pip install websockets -q
    set MISSING=1
)

pip show pydub >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  缺少 pydub，正在安装...
    pip install pydub -q
    set MISSING=1
)

pip show dashscope >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  缺少 dashscope，正在安装...
    pip install dashscope -q
    set MISSING=1
)

if %MISSING% equ 0 (
    echo ✅ 所有依赖已安装
) else (
    echo ✅ 依赖安装完成
)
echo.

REM ======== 第4步：获取本机 IP ========
echo [4/4] 获取网络信息...

for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /C:"IPv4" ^| findstr /V "127.0.0.1"') do (
    set LOCAL_IP=%%a
    set LOCAL_IP=!LOCAL_IP: =!
    goto :ip_found
)

:ip_found
if defined LOCAL_IP (
    echo ✅ 本机 IP: %LOCAL_IP%
) else (
    echo ⚠️  未获取到本机 IP
    set LOCAL_IP=127.0.0.1
)

echo.
echo ════════════════════════════════════════════════════════════
echo   🚀 启动服务器
echo ════════════════════════════════════════════════════════════
echo.
echo 💡 重要提示：
echo    1. 服务器将监听在: ws://%LOCAL_IP%:8888
echo    2. ESP32 需要配置为这个地址才能连接
echo    3. ESP32 和电脑必须在同一 WiFi 网络
echo    4. 按 Ctrl+C 可以停止服务器
echo.
echo ════════════════════════════════════════════════════════════
echo.

REM 启动服务器
python server_bailian.py

REM 如果服务器异常退出
echo.
echo ════════════════════════════════════════════════════════════
echo   ⚠️  服务器已停止
echo ════════════════════════════════════════════════════════════
echo.
echo 可能的原因：
echo   - 按了 Ctrl+C 手动停止
echo   - 程序出现错误
echo   - API 配置问题
echo.
echo 如需查看详细错误信息，请查看上方输出
echo.
pause
