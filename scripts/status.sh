#!/bin/bash
# 检查服务状态脚本

echo "🔍 检查代码搜索应用状态..."
echo ""

# 检查进程状态
echo "📊 进程状态:"
api_processes=$(pgrep -f "gunicorn.*api_wsgi" | wc -l)
web_processes=$(pgrep -f "gunicorn.*web_wsgi" | wc -l)

if [ $api_processes -gt 0 ]; then
    echo "  ✅ API 服务器: $api_processes 个进程运行中"
    pgrep -f "gunicorn.*api_wsgi" | while read pid; do
        echo "    PID: $pid"
    done
else
    echo "  ❌ API 服务器: 未运行"
fi

if [ $web_processes -gt 0 ]; then
    echo "  ✅ Web 服务器: $web_processes 个进程运行中"
    pgrep -f "gunicorn.*web_wsgi" | while read pid; do
        echo "    PID: $pid"
    done
else
    echo "  ❌ Web 服务器: 未运行"
fi

echo ""

# 检查端口状态
echo "🌐 端口状态:"
if lsof -i :5002 > /dev/null 2>&1; then
    echo "  ✅ 端口 5002 (API): 已监听"
    lsof -i :5002 | grep LISTEN
else
    echo "  ❌ 端口 5002 (API): 未监听"
fi

if lsof -i :5000 > /dev/null 2>&1; then
    echo "  ✅ 端口 5000 (Web): 已监听"
    lsof -i :5000 | grep LISTEN
else
    echo "  ❌ 端口 5000 (Web): 未监听"
fi

echo ""

# 检查服务响应
echo "🏥 健康检查:"
if curl -s http://localhost:5002/health > /dev/null 2>&1; then
    echo "  ✅ API 服务器: 响应正常"
    curl -s http://localhost:5002/health | python3 -m json.tool 2>/dev/null || echo "    响应格式异常"
else
    echo "  ❌ API 服务器: 无响应"
fi

if curl -s http://localhost:5000 > /dev/null 2>&1; then
    echo "  ✅ Web 服务器: 响应正常"
else
    echo "  ❌ Web 服务器: 无响应"
fi

echo ""

# 检查日志文件
echo "📝 日志文件:"
for log_file in logs/api_access.log logs/api_error.log logs/web_access.log logs/web_error.log; do
    if [ -f "$log_file" ]; then
        size=$(du -h "$log_file" | cut -f1)
        lines=$(wc -l < "$log_file")
        echo "  📄 $log_file: $size ($lines 行)"
    else
        echo "  ❌ $log_file: 不存在"
    fi
done

echo ""

# 检查 PID 文件
echo "🆔 PID 文件:"
for pid_file in api_server.pid web_server.pid; do
    if [ -f "$pid_file" ]; then
        pid=$(cat "$pid_file")
        if kill -0 $pid 2>/dev/null; then
            echo "  ✅ $pid_file: PID $pid (运行中)"
        else
            echo "  ⚠️  $pid_file: PID $pid (进程不存在)"
        fi
    else
        echo "  ❌ $pid_file: 不存在"
    fi
done

echo ""

# 系统资源使用情况
echo "💻 资源使用:"
if command -v ps > /dev/null; then
    echo "  内存使用:"
    ps aux | grep -E "(gunicorn.*api_wsgi|gunicorn.*web_wsgi)" | grep -v grep | awk '{print "    " $11 ": " $4 "% CPU, " $6/1024 "MB 内存"}'
fi

echo ""
echo "🔗 访问地址:"
echo "  Web 界面: http://localhost:5000"
echo "  API 接口: http://localhost:5002"
echo ""
echo "📊 管理命令:"
echo "  重启服务: ./deploy.sh"
echo "  停止服务: ./stop.sh"
echo "  查看日志: tail -f logs/*.log"