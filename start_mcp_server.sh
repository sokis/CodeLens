#!/bin/bash

# MCP 代码搜索服务器启动脚本

# 设置脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查Python环境
check_python() {
    # 优先使用Python 3.11（MCP需要3.10+）
    if command -v python3.11 &> /dev/null; then
        PYTHON_CMD="python3.11"
    elif command -v python3.10 &> /dev/null; then
        PYTHON_CMD="python3.10"
    elif command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
        # 检查版本是否满足要求
        PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
        MAJOR_VERSION=$(echo $PYTHON_VERSION | cut -d'.' -f1)
        MINOR_VERSION=$(echo $PYTHON_VERSION | cut -d'.' -f2)
        
        if [ "$MAJOR_VERSION" -lt 3 ] || ([ "$MAJOR_VERSION" -eq 3 ] && [ "$MINOR_VERSION" -lt 10 ]); then
            log_error "MCP需要Python 3.10或更高版本，当前版本: $PYTHON_VERSION"
            log_info "请安装Python 3.10+或使用: python3.11 src/mcp/fastmcp_server.py"
            exit 1
        fi
    else
        log_error "Python3 未安装"
        exit 1
    fi
    
    log_info "使用Python: $PYTHON_CMD ($(${PYTHON_CMD} --version))"
}

# 检查依赖
check_dependencies() {
    log_info "检查MCP依赖..."
    
    if ! ${PYTHON_CMD} -c "import mcp" 2>/dev/null; then
        log_warning "MCP库未安装，正在安装..."
        ${PYTHON_CMD} -m pip install "mcp[cli]"
        
        if [ $? -ne 0 ]; then
            log_error "依赖安装失败"
            exit 1
        fi
    fi
    
    log_success "依赖检查完成"
}

# 检查配置文件
check_config() {
    if [ ! -f "mcp_config.yaml" ]; then
        log_error "配置文件 mcp_config.yaml 不存在"
        exit 1
    fi
    
    log_success "配置文件检查完成"
}

# 检查数据库
check_database() {
    if [ ! -f "search.db" ]; then
        log_warning "数据库文件不存在，请先运行索引器"
        log_info "运行: python3 indexer.py"
    else
        log_success "数据库文件存在"
    fi
}

# 启动服务器
start_server() {
    log_info "启动MCP代码搜索服务器..."
    log_info "配置文件: mcp_config.yaml"
    log_info "按 Ctrl+C 停止服务器"
    echo
    
    # 设置环境变量
    export PYTHONPATH="$SCRIPT_DIR:$PYTHONPATH"
    export MCP_CONFIG_PATH="$SCRIPT_DIR/mcp_config.yaml"
    
    # 启动服务器
    ${PYTHON_CMD} src/mcp/fastmcp_server.py
}

# 主函数
main() {
    log_info "=== MCP 代码搜索服务器启动器 ==="
    echo
    
    # 执行检查
    check_python
    check_dependencies
    check_config
    check_database
    
    echo
    log_success "所有检查完成，启动服务器..."
    echo
    
    # 启动服务器
    start_server
}

# 处理中断信号
trap 'log_info "正在停止服务器..."; exit 0' INT TERM

# 运行主函数
main "$@"