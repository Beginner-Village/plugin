#!/bin/bash

echo "🚀 启动HiAgent插件管理前端系统..."
echo "📦 使用uv管理依赖..."

# 检查uv是否安装
if ! command -v uv &> /dev/null; then
    echo "❌ uv未安装，请先安装uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# 进入frontend目录
cd "$(dirname "$0")"

# 同步依赖
echo "📦 同步依赖..."
uv sync

# 启动服务
echo "🚀 启动前端服务器..."
echo "📍 前端访问地址: http://localhost:3000"
echo "📍 后端API地址: http://localhost:8000"
echo "🗄️ MinIO地址: http://10.10.10.224:9000"
echo

uv run python run.py