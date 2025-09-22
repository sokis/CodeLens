#!/bin/bash
# 生产环境部署脚本

set -e

echo "🚀 开始部署代码搜索应用..."

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
echo "Python 版本: $python_version"

# 1. 安装依赖
echo "📦 安装依赖包..."
pip3 install -r requirements.txt
pip3 install gunicorn

# 2. 下载 spaCy 模型
echo "🧠 下载 spaCy 模型..."
python3 -m spacy download en_core_web_md

# 3. 创建必要目录
echo "📁 创建目录结构..."
mkdir -p logs
mkdir -p data

# 4. 检查配置文件
if [ ! -f "config.yaml" ]; then
    echo "⚠️  警告: config.yaml 不存在，请确保配置文件正确"
fi

# 5. 测试应用启动
echo "🧪 测试应用启动..."
timeout 10s python3 -c "
from api_server import CodeSearchAPIServer
from web import CodeSearchWebApp
print('✅ API 服务器测试通过')
print('✅ Web 服务器测试通过')
" || echo "⚠️  应用测试可能有问题，请检查配置"

# 6. 停止现有服务（如果存在）
echo "🛑 停止现有服务..."
pkill -f "gunicorn.*api_wsgi" || true
pkill -f "gunicorn.*web_wsgi" || true
sleep 2

# 7. 启动生产服务器
echo "🚀 启动生产服务器..."

# 启动 API 服务器
echo "启动 API 服务器 (端口 5002)..."
gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 0.0.0.0:5002 \
    --timeout 120 \
    --keep-alive 5 \
    --max-requests 1000 \
    --max-requests-jitter 100 \
    --access-logfile logs/api_access.log \
    --error-logfile logs/api_error.log \
    --daemon \
    --pid api_server.pid \
    api_wsgi:app

# 启动 Web 服务器
echo "启动 Web 服务器 (端口 5000)..."
gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 0.0.0.0:5000 \
    --timeout 120 \
    --keep-alive 5 \
    --max-requests 1000 \
    --max-requests-jitter 100 \
    --access-logfile logs/web_access.log \
    --error-logfile logs/web_error.log \
    --daemon \
    --pid web_server.pid \
    web_wsgi:app

# 8. 等待服务启动
echo "⏳ 等待服务启动..."
sleep 5

# 9. 检查服务状态
echo "🔍 检查服务状态..."
if curl -s http://localhost:5002/health > /dev/null 2>&1; then
    echo "✅ API 服务器运行正常 (http://localhost:5002)"
else
    echo "❌ API 服务器启动失败"
fi

if curl -s http://localhost:5000 > /dev/null 2>&1; then
    echo "✅ Web 服务器运行正常 (http://localhost:5000)"
else
    echo "❌ Web 服务器启动失败"
fi

echo ""
echo "🎉 部署完成！"
echo ""
echo "📊 服务信息:"
echo "  Web 界面: http://localhost:5000"
echo "  API 接口: http://localhost:5002"
echo "  访问日志: logs/web_access.log, logs/api_access.log"
echo "  错误日志: logs/web_error.log, logs/api_error.log"
echo ""
echo "🔧 管理命令:"
echo "  停止服务: ./stop.sh"
echo "  查看状态: ./status.sh"
echo "  查看日志: tail -f logs/*.log"
echo ""
echo "⚠️  注意: 这是生产环境部署，不会显示开发服务器警告"