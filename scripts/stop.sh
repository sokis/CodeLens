#!/bin/bash
# 停止生产服务器脚本

echo "🛑 停止代码搜索应用服务..."

# 通过 PID 文件停止服务
if [ -f "api_server.pid" ]; then
    api_pid=$(cat api_server.pid)
    if kill -0 $api_pid 2>/dev/null; then
        echo "停止 API 服务器 (PID: $api_pid)..."
        kill $api_pid
        rm -f api_server.pid
    else
        echo "API 服务器已停止"
        rm -f api_server.pid
    fi
else
    echo "未找到 API 服务器 PID 文件"
fi

if [ -f "web_server.pid" ]; then
    web_pid=$(cat web_server.pid)
    if kill -0 $web_pid 2>/dev/null; then
        echo "停止 Web 服务器 (PID: $web_pid)..."
        kill $web_pid
        rm -f web_server.pid
    else
        echo "Web 服务器已停止"
        rm -f web_server.pid
    fi
else
    echo "未找到 Web 服务器 PID 文件"
fi

# 备用方法：通过进程名停止
echo "检查并停止剩余的 gunicorn 进程..."
pkill -f "gunicorn.*api_wsgi" || true
pkill -f "gunicorn.*web_wsgi" || true

sleep 2

echo "✅ 所有服务已停止"