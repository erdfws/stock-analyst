#!/bin/bash

# Stock Analyst - 启动脚本

echo "🚀 启动股票智能分析助手..."

# 检查后端虚拟环境
if [ ! -d "backend/venv" ]; then
    echo "📦 创建后端虚拟环境..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
else
    echo "✅ 后端虚拟环境已存在"
fi

# 检查前端 node_modules
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 安装前端依赖..."
    cd frontend
    npm install
    cd ..
else
    echo "✅ 前端依赖已安装"
fi

# 启动后端
echo "🔧 启动后端服务..."
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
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

echo ""
echo "✨ 应用已启动！"
echo "📱 前端: http://localhost:5173"
echo "🔧 后端: http://localhost:8000"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待并处理退出
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" SIGINT SIGTERM
wait
