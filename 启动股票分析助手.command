#!/bin/bash

# 股票智能分析助手 - 一键启动脚本
# 双击此文件即可启动应用

cd "$(dirname "$0")"

# 关闭代理（避免网络问题）
unset http_proxy
unset https_proxy
unset all_proxy

echo "🚀 正在启动股票智能分析助手..."
echo ""

# 检查后端虚拟环境
if [ ! -d "backend/venv" ]; then
    echo "📦 首次运行，正在安装后端依赖（可能需要几分钟）..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
fi

# 检查前端依赖
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 首次运行，正在安装前端依赖..."
    cd frontend
    npm install
    cd ..
fi

# 启动后端
echo "🔧 启动后端服务..."
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 3

# 启动前端
echo "🎨 启动前端服务..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

# 等待前端启动
sleep 3

echo ""
echo "✨ =================================="
echo "   股票智能分析助手已启动！"
echo "✨ =================================="
echo ""
echo "📱 请在浏览器中打开: http://localhost:5173"
echo ""
echo "💡 提示："
echo "   - 首次使用请在设置中配置 Google AI API Key"
echo "   - 按 Ctrl+C 可停止所有服务"
echo ""

# 自动打开浏览器
sleep 2
open http://localhost:5173

# 等待用户按 Ctrl+C
trap "echo ''; echo '👋 正在关闭服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '✅ 服务已关闭'; exit" SIGINT SIGTERM

# 保持脚本运行
wait
