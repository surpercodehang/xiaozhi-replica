@echo off
REM 🚀 百炼应用版服务器快速启动脚本 (Windows)

echo ============================================================
echo ESP32智能语音助手 - 百炼应用版服务器启动脚本
echo ============================================================
echo.

REM 检查Python版本
python --version
echo.

REM 检查并安装依赖
echo 📦 检查依赖...
pip list | findstr websockets >nul || (echo 安装 websockets... & pip install websockets)
pip list | findstr pydub >nul || (echo 安装 pydub... & pip install pydub)
pip list | findstr dashscope >nul || (echo 安装 dashscope... & pip install dashscope)
pip list | findstr numpy >nul || (echo 安装 numpy... & pip install numpy)
pip list | findstr scipy >nul || (echo 安装 scipy... & pip install scipy)

echo ✅ 依赖检查完成
echo.

REM 检查环境变量
if "%DASHSCOPE_API_KEY%"=="" (
    echo ⚠️  警告: 未设置 DASHSCOPE_API_KEY 环境变量
    echo    请运行: set DASHSCOPE_API_KEY=你的API密钥
    echo.
    echo    或者使用代码中的默认配置
)

if "%BAILIAN_APP_ID%"=="" (
    echo ⚠️  警告: 未设置 BAILIAN_APP_ID 环境变量
    echo    请运行: set BAILIAN_APP_ID=你的应用ID
    echo.
    echo    或者使用代码中的默认配置
)

echo.
echo 🚀 启动服务器...
echo ============================================================
echo.

REM 运行服务器
python server_bailian.py

pause
