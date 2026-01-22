#!/bin/bash
# 🚀 百炼应用版服务器快速启动脚本

echo "============================================================"
echo "ESP32智能语音助手 - 百炼应用版服务器启动脚本"
echo "============================================================"
echo ""

# 检查Python版本
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
echo "✅ Python版本: $python_version"

# 检查并安装依赖
echo ""
echo "📦 检查依赖..."
pip3 list | grep -q websockets || { echo "安装 websockets..."; pip3 install websockets; }
pip3 list | grep -q pydub || { echo "安装 pydub..."; pip3 install pydub; }
pip3 list | grep -q dashscope || { echo "安装 dashscope..."; pip3 install dashscope; }
pip3 list | grep -q numpy || { echo "安装 numpy..."; pip3 install numpy; }
pip3 list | grep -q scipy || { echo "安装 scipy..."; pip3 install scipy; }

echo "✅ 依赖检查完成"
echo ""

# 检查环境变量
if [ -z "$DASHSCOPE_API_KEY" ]; then
    echo "⚠️  警告: 未设置 DASHSCOPE_API_KEY 环境变量"
    echo "   请运行: export DASHSCOPE_API_KEY='你的API密钥'"
    echo ""
    echo "   或者使用代码中的默认配置"
fi

if [ -z "$BAILIAN_APP_ID" ]; then
    echo "⚠️  警告: 未设置 BAILIAN_APP_ID 环境变量"
    echo "   请运行: export BAILIAN_APP_ID='你的应用ID'"
    echo ""
    echo "   或者使用代码中的默认配置"
fi

echo ""
echo "🚀 启动服务器..."
echo "============================================================"
echo ""

# 运行服务器
python3 server_bailian.py
