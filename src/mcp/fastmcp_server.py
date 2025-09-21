#!/usr/bin/env python3
"""
AI编辑器专用FastMCP代码搜索服务器
专为 Trae AI、Claude、Cursor 等AI编辑器优化的MCP服务器实现
提供智能代码搜索、分析和上下文感知功能
"""

import argparse
import json
import logging
import os
import signal
import sys
import time
import warnings
import threading
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from mcp.server.fastmcp import FastMCP

# 过滤 jieba 的 pkg_resources 废弃警告
warnings.filterwarnings("ignore", message="pkg_resources is deprecated as an API.*", category=UserWarning)

# 导入本地模块
import sys
from pathlib import Path

# 添加核心模块路径到系统路径
core_path = Path(__file__).parent.parent / "core"
utils_path = Path(__file__).parent.parent / "utils"
sys.path.insert(0, str(core_path))
sys.path.insert(0, str(utils_path))

try:
    from ..core.semantic_search import SemanticSearchEngine
    from ..core.database import CodeDatabase
    from ..utils.config_utils import load_ai_editor_config, get_database_path
except ImportError:
    from semantic_search import SemanticSearchEngine
    from database import CodeDatabase
    from config_utils import load_ai_editor_config, get_database_path

# AI编辑器优化的日志配置
def setup_ai_optimized_logging(config: Dict[str, Any]) -> None:
    """
    设置AI编辑器优化的日志配置
    
    Args:
        config: 配置字典
    """
    log_level = config.get('logging', {}).get('level', 'INFO')
    log_format = '%(asctime)s - %(name)s - %(levelname)s - [AI-Editor] %(message)s'
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('ai_editor_mcp.log', encoding='utf-8')
        ]
    )

logger = logging.getLogger(__name__)

# 创建AI编辑器专用FastMCP服务器实例
mcp = FastMCP("intelligent-codelens")

# 全局常量 - 从配置文件读取
def get_default_config_path():
    """获取默认配置路径"""
    return ".codelens/config.yml"

DEFAULT_CONFIG_PATH = get_default_config_path()

# 全局变量
config = {}
search_engine = None
db_manager = None
startup_time = None
web_service_process = None  # Web 服务进程
web_service_thread = None   # Web 服务监控线程

# 注意：load_ai_editor_config 函数现在从 utils.config_utils 导入，不再在此文件中定义

def initialize_ai_components(config_path: str = DEFAULT_CONFIG_PATH, work_dir: Optional[str] = None):
    """
    初始化AI编辑器优化的搜索引擎和数据库管理器
    
    Args:
        config_path: 配置文件路径
        work_dir: 工作目录路径（用于Trae编辑器Builder模式）
    """
    global config, search_engine, db_manager, startup_time
    
    startup_time = time.time()
    logger.info("🚀 启动AI编辑器专用MCP代码搜索服务器...")
    
    # 处理工作目录切换（Trae编辑器Builder模式支持）
    original_cwd = os.getcwd()
    if work_dir:
        work_dir = os.path.abspath(work_dir)
        if os.path.exists(work_dir):
            os.chdir(work_dir)
            logger.info(f"📁 [Trae Builder] 工作目录已切换至: {work_dir}")
            
            # 设置工作目录环境变量
            os.environ['MCP_WORK_DIR'] = work_dir
            os.environ['TRAE_PROJECT_DIR'] = work_dir
            logger.info(f"🌍 环境变量已设置: MCP_WORK_DIR={work_dir}")
            logger.info(f"🌍 环境变量已设置: TRAE_PROJECT_DIR={work_dir}")
        else:
            logger.warning(f"⚠️ 指定的工作目录不存在: {work_dir}，使用当前目录: {original_cwd}")
    
    # 设置当前工作目录环境变量
    current_dir = os.getcwd()
    if 'MCP_WORK_DIR' not in os.environ:
        os.environ['MCP_WORK_DIR'] = current_dir
        logger.info(f"🌍 环境变量已设置: MCP_WORK_DIR={current_dir}")
    
    logger.info(f"📍 当前工作目录: {current_dir}")
    
    # 基于工作目录处理配置文件路径
    if not os.path.isabs(config_path):
        config_path = os.path.join(current_dir, config_path)
    
    # 使用公共配置加载函数
    config = load_ai_editor_config(config_path)
    
    # 确保.codelens目录存在（基于当前工作目录）
    codelens_dir = os.path.join(current_dir, '.codelens')
    if not os.path.exists(codelens_dir):
        os.makedirs(codelens_dir, exist_ok=True)
        logger.info(f"📁 已创建.codelens目录: {codelens_dir}")
    
    # 设置日志
    setup_ai_optimized_logging(config)
    
    # 初始化搜索引擎
    search_engine = SemanticSearchEngine(config_path)
    
    # 使用公共函数获取数据库路径
    db_file = get_database_path(config)
    if not os.path.isabs(db_file):
        db_file = os.path.join(current_dir, db_file)
    
    db_manager = CodeDatabase(db_file)
    
    # 预加载索引（AI编辑器性能优化）
    mcp_config = config.get('mcp_server', {})
    if mcp_config.get('warmup_search', True):
        logger.info("🔄 预加载代码索引以优化AI编辑器响应速度...")
        try:
            # 预热搜索引擎
            warmup_query = mcp_config.get('warmup_query', '__warmup__')
            search_engine.search(warmup_query, limit=1)
        except Exception as e:
            logger.warning(f"索引预加载失败，但不影响正常使用: {e}")
    
    elapsed = time.time() - startup_time
    logger.info(f"✅ AI编辑器MCP服务器初始化完成 (耗时: {elapsed:.2f}秒)")
    logger.info(f"📊 数据库路径: {db_file}")
    logger.info(f"🎯 AI编辑器优化: 已启用")
    logger.info(f"🔍 搜索目录: {config.get('repository', {}).get('search_directories', ['.'])}")

@mcp.tool()
async def search_code(query: str, limit: int = None, file_type: str = "") -> str:
    """
    AI编辑器优化的代码搜索功能
    为AI编辑器提供智能代码搜索，包含上下文感知和语义理解
    
    Args:
        query: 搜索查询字符串
        limit: 返回结果数量限制 (默认从配置文件读取，最大: 50, 适合AI编辑器分析)
        file_type: 文件类型过滤（如：.py, .js等）
        
    Returns:
        AI编辑器友好的结构化搜索结果JSON字符串
    """
    try:
        # 从配置文件获取默认限制
        if limit is None:
            search_defaults = config.get('search_defaults', {})
            limits = search_defaults.get('limits', {})
            limit = limits.get('default_limit', 15)
        
        # 确保不超过最大限制
        max_limit = config.get('search_defaults', {}).get('limits', {}).get('max_results', 50)
        limit = min(limit, max_limit)
        start_time = time.time()
        
        # 使用全局的搜索引擎实例，如果未初始化则先初始化
        global search_engine
        logger.info(f"🔍 [AI-Editor] MCP工具调用 - 搜索查询: {query}, 限制: {limit}")
        logger.info(f"当前工作目录: {os.getcwd()}")
        logger.info(f"搜索引擎状态: {'已初始化' if search_engine is not None else '未初始化'}")
        
        if search_engine is None:
            # 配置文件路径处理
            config_path = "config.yaml"
            if not os.path.isabs(config_path):
                config_path = os.path.join(os.getcwd(), "config.yaml")
            logger.info(f"初始化搜索引擎，配置文件路径: {config_path}")
            initialize_ai_components(config_path)
            logger.info("搜索引擎初始化完成")
            
        # AI编辑器优化：限制结果数量以提高响应速度
        max_results = config.get('search', {}).get('max_results', 20)
        limit = min(max(1, limit), max_results)
        
        logger.info(f"🔍 [AI-Editor] 调用搜索引擎搜索: {query}")
        results = search_engine.search(query, limit=limit)
        logger.info(f"搜索引擎返回结果数量: {len(results)}")
        
        # 如果指定了文件类型，进行过滤
        if file_type:
            results = [r for r in results if r.get('file_path', '').endswith(file_type)]
            logger.info(f"文件类型过滤后结果数量: {len(results)}")

        # AI编辑器优化：增强结果结构
        enhanced_results = []
        ai_config = config.get('ai_editor', {})
        
        for result in results:
            enhanced_result = {
                'file_path': result.get('file_path', ''),
                'content': result.get('content', ''),
                'score': result.get('score', 0.0),
                'line_number': result.get('line_number', 0),
                'function_name': result.get('function_name', ''),
                'class_name': result.get('class_name', ''),
                # AI编辑器专用字段
                'ai_context': {
                    'relevance': 'high' if result.get('score', 0) > 0.8 else 'medium' if result.get('score', 0) > 0.5 else 'low',
                    'code_type': result.get('code_type', 'unknown'),
                    'language': result.get('language', 'unknown'),
                    'has_docstring': bool(result.get('docstring')),
                    'has_comments': bool(result.get('comments')),
                    'complexity': result.get('complexity', 'unknown')
                }
            }
            
            # 添加上下文信息（如果启用）
            if ai_config.get('include_docstrings', True) and result.get('docstring'):
                enhanced_result['docstring'] = result['docstring']
            
            if ai_config.get('include_comments', True) and result.get('comments'):
                enhanced_result['comments'] = result['comments']
                
            enhanced_results.append(enhanced_result)
        
        elapsed = time.time() - start_time
        
        response = {
            'success': True,
            'query': query,
            'results': enhanced_results,
            'total_results': len(enhanced_results),
            'search_time': round(elapsed, 3),
            'ai_optimized': True,
            'metadata': {
                'server_version': config.get('server', {}).get('version', '2.0.0'),
                'ai_features_enabled': True,
                'response_format': 'structured'
            }
        }
        
        logger.info(f"✅ [AI-Editor] 搜索完成: {len(enhanced_results)} 个结果 (耗时: {elapsed:.3f}秒)")
        return json.dumps(response, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"❌ [AI-Editor] 搜索代码时出错: {e}")
        error_result = {
            'success': False,
            'error': str(e),
            'query': query,
            'results': [],
            'total_results': 0,
            'ai_optimized': True,
            'troubleshooting': {
                'suggestion': '请检查搜索查询格式或联系技术支持',
                'error_type': type(e).__name__
            }
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@mcp.tool()
async def get_file_content(file_path: str, start_line: Optional[int] = None, 
                          end_line: Optional[int] = None) -> str:
    """
    获取指定文件的内容
    
    Args:
        file_path: 文件路径
        start_line: 起始行号（可选，从1开始）
        end_line: 结束行号（可选，包含该行）
        
    Returns:
        文件内容的JSON字符串
    """
    try:
        # 直接读取文件，不依赖数据库
        if not os.path.exists(file_path):
            result = {
                'success': False,
                'error': f'文件未找到: {file_path}',
                'file_path': file_path,
                'content': ''
            }
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            if start_line is not None and end_line is not None:
                # 注意：行号从1开始，但列表索引从0开始
                start_idx = max(0, start_line - 1)
                end_idx = min(len(lines), end_line)
                content = ''.join(lines[start_idx:end_idx])
            elif start_line is not None:
                start_idx = max(0, start_line - 1)
                content = ''.join(lines[start_idx:])
            elif end_line is not None:
                end_idx = min(len(lines), end_line)
                content = ''.join(lines[:end_idx])
            else:
                content = ''.join(lines)
                
            result = {
                'success': True,
                'file_path': file_path,
                'content': content,
                'start_line': start_line,
                'end_line': end_line
            }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"获取文件内容时出错: {e}")
        error_result = {
            'success': False,
            'error': str(e),
            'file_path': file_path,
            'content': ''
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@mcp.tool()
async def get_function_details(function_name: str, file_path: Optional[str] = None) -> str:
    """
    获取函数的详细信息
    
    Args:
        function_name: 函数名称
        file_path: 文件路径（可选，如果不指定则搜索所有文件）
        
    Returns:
        函数详细信息的JSON字符串
    """
    try:
        # 直接创建数据库实例，不依赖全局变量（基于工作目录）
        config = load_ai_editor_config()
        db_file = config.get('database', {}).get('file', '.codelens/search.db')
        if not os.path.isabs(db_file):
            # 基于当前工作目录解析相对路径
            db_file = os.path.join(os.getcwd(), db_file)
        
        db = CodeDatabase(db_file)
        functions = db.search_functions(function_name)
        
        result = {
            'success': True,
            'function_name': function_name,
            'file_path': file_path,
            'matches': functions
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"获取函数详情时出错: {e}")
        error_result = {
            'success': False,
            'error': str(e),
            'function_name': function_name,
            'file_path': file_path
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

@mcp.tool()
async def get_database_stats() -> str:
    """
    获取数据库统计信息
    
    Returns:
        包含数据库统计信息的JSON字符串
    """
    try:
        # 使用绝对路径作为基准目录
        base_dir = Path(__file__).parent.absolute()
        config_path = base_dir / ".." / ".." / "config" / "services" / "mcp.yaml"
        
        # 记录调试信息
        logger.debug(f"get_database_stats - 基准目录: {base_dir}")
        logger.debug(f"get_database_stats - 配置文件路径: {config_path}")
        logger.debug(f"get_database_stats - 当前工作目录: {os.getcwd()}")
        
        # 加载配置
        config = load_ai_editor_config(str(config_path))
        
        # 获取数据库路径
        db_path = config.get('database', {}).get('file', '.codelens/search.db')
        
        # 确保使用绝对路径
        if not os.path.isabs(db_path):
            db_path = str(base_dir / db_path)
        
        logger.debug(f"get_database_stats - 配置中的数据库文件: {config.get('database', {}).get('file', '.codelens/search.db')}")
        logger.debug(f"get_database_stats - 解析后的数据库路径: {db_path}")
        logger.debug(f"get_database_stats - 数据库文件是否存在: {os.path.exists(db_path)}")
        
        if os.path.exists(db_path):
            file_size = os.path.getsize(db_path) / (1024 * 1024)  # MB
            logger.debug(f"get_database_stats - 数据库文件大小: {file_size:.2f} MB")
        else:
            logger.warning(f"get_database_stats - 数据库文件不存在: {db_path}")
        
        # 创建数据库实例并获取统计信息
        db = CodeDatabase(db_path)
        stats = db.get_stats()
        
        logger.debug(f"get_database_stats - 获取到的统计信息: {stats}")
        
        return json.dumps(stats, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"获取数据库统计信息时出错: {e}")
        import traceback
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return json.dumps({
            "error": str(e),
            "files": 0,
            "functions": 0,
            "classes": 0,
            "database_size_mb": 0
        }, ensure_ascii=False, indent=2)

def signal_handler(signum, frame):
    """
    信号处理器，优雅关闭服务器和 Web 服务
    """
    global web_service_process, web_service_thread
    
    logger.info("🛑 [AI-Editor] 接收到关闭信号，正在优雅关闭服务器...")
    
    # 停止 Web 服务
    if web_service_process and web_service_process.poll() is None:
        logger.info("🛑 [Web-Service] 正在关闭 Web 服务...")
        try:
            web_service_process.terminate()
            web_service_process.wait(timeout=5)
            logger.info("✅ [Web-Service] Web 服务已关闭")
        except subprocess.TimeoutExpired:
            logger.warning("⚠️ [Web-Service] Web 服务未能及时关闭，强制终止")
            web_service_process.kill()
        except Exception as e:
            logger.error(f"❌ [Web-Service] 关闭 Web 服务时出错: {e}")
    
    # 停止监控线程
    if web_service_thread and web_service_thread.is_alive():
        logger.info("🛑 [Web-Service] 正在停止监控线程...")
        # 线程会在进程结束后自然退出
    
    logger.info("✅ [AI-Editor] 服务器已优雅关闭")
    sys.exit(0)


def start_web_service(config: Dict[str, Any]) -> Optional[subprocess.Popen]:
    """
    启动 Web 服务
    
    Args:
        config: 配置字典
        
    Returns:
        Web 服务进程对象，如果启动失败则返回 None
    """
    # 统一使用 web.service 配置结构，与 web.py 保持一致
    web_config = config.get('web', {}).get('service', {})
    
    if not web_config.get('enabled', False):
        logger.info("📱 [Web-Service] Web 服务未启用")
        return None
    
    try:
        # 获取当前脚本所在目录
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        # 验证Web脚本存在
        web_script_path = os.path.join(current_dir, 'src', 'api', 'web.py')
        
        if not os.path.exists(web_script_path):
            logger.error(f"❌ [Web-Service] 找不到 web.py 文件: {web_script_path}")
            return None
        
        # 验证配置文件存在
        config_path = os.path.join(current_dir, '.codelens', 'config.yml')
        if not os.path.exists(config_path):
            logger.warning(f"⚠️ [Web-Service] 配置文件不存在，Web服务将使用默认配置: {config_path}")
        
        # 构建启动命令
        host = web_config.get('host', '127.0.0.1')
        port = web_config.get('port', 5000)
        debug = web_config.get('debug', False)
        
        # 验证端口可用性
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            logger.error(f"❌ [Web-Service] 端口 {port} 已被占用")
            return None
        
        cmd = [
            sys.executable,  # 使用当前 Python 解释器
            web_script_path,
            '--config', config_path,
            '--host', str(host),
            '--port', str(port)
        ]
        
        if debug:
            cmd.append('--debug')
        
        logger.info(f"🚀 [Web-Service] 启动 Web 服务: {' '.join(cmd)}")
        
        # 启动 Web 服务进程
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=current_dir
        )
        
        # 等待一小段时间检查进程是否成功启动
        time.sleep(1)
        
        if process.poll() is None:
            logger.info(f"✅ [Web-Service] Web 服务已启动 (PID: {process.pid})")
            logger.info(f"🌐 [Web-Service] 访问地址: http://{host}:{port}")
            return process
        else:
            # 进程已退出，获取错误信息
            stdout, stderr = process.communicate()
            logger.error(f"❌ [Web-Service] Web 服务启动失败")
            if stderr:
                logger.error(f"❌ [Web-Service] 错误信息: {stderr}")
            return None
            
    except Exception as e:
        logger.error(f"❌ [Web-Service] 启动 Web 服务时出错: {e}")
        return None


def monitor_web_service(process: subprocess.Popen, config: Dict[str, Any]):
    """
    监控 Web 服务进程
    
    Args:
        process: Web 服务进程
        config: 配置字典
    """
    web_config = config.get('web_service', {})
    process_config = web_config.get('process_management', {})
    
    if not process_config.get('enabled', True):
        return
    
    restart_on_failure = process_config.get('restart_on_failure', True)
    max_attempts = process_config.get('max_restart_attempts', 3)
    restart_delay = process_config.get('restart_delay', 5)
    
    restart_count = 0
    
    while True:
        try:
            # 检查进程状态
            if process.poll() is not None:
                # 进程已退出
                logger.warning(f"⚠️ [Web-Service] Web 服务进程已退出 (退出码: {process.returncode})")
                
                if restart_on_failure and restart_count < max_attempts:
                    restart_count += 1
                    logger.info(f"🔄 [Web-Service] 尝试重启 Web 服务 (第 {restart_count}/{max_attempts} 次)")
                    
                    # 等待重启延迟
                    time.sleep(restart_delay)
                    
                    # 重新启动 Web 服务
                    new_process = start_web_service(config)
                    if new_process:
                        process = new_process
                        global web_service_process
                        web_service_process = new_process
                        logger.info("✅ [Web-Service] Web 服务重启成功")
                        restart_count = 0  # 重置重启计数
                    else:
                        logger.error(f"❌ [Web-Service] Web 服务重启失败")
                else:
                    if restart_count >= max_attempts:
                        logger.error(f"❌ [Web-Service] Web 服务重启次数已达上限 ({max_attempts})")
                    logger.info("🛑 [Web-Service] 停止监控 Web 服务")
                    break
            
            # 等待一段时间再次检查
            time.sleep(5)
            
        except Exception as e:
            logger.error(f"❌ [Web-Service] 监控 Web 服务时出错: {e}")
            time.sleep(5)


def main():
    """
    AI编辑器专用MCP服务器主函数
    启动优化的FastMCP服务器，专为AI编辑器集成设计
    """
    parser = argparse.ArgumentParser(
        description='AI编辑器专用MCP代码搜索服务器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
🤖 AI编辑器支持:
  • Trae AI - 智能代码分析和建议
  • Claude Desktop - 上下文感知搜索  
  • Cursor - 代码补全和重构
  • VS Code - 通用MCP客户端支持

📖 使用示例:
  python fastmcp_server.py --config config.yaml
  python fastmcp_server.py --test
  python fastmcp_server.py --version
        """
    )
    
    parser.add_argument(
        '--config', '-c',
        default=DEFAULT_CONFIG_PATH,
        help=f'配置文件路径 (默认: {DEFAULT_CONFIG_PATH})'
    )
    
    parser.add_argument(
        '--test', '-t',
        action='store_true',
        help='测试模式：验证配置和连接'
    )
    
    parser.add_argument(
        '--version', '-v',
        action='store_true',
        help='显示版本信息'
    )
    
    parser.add_argument(
        '--debug', '-d',
        action='store_true',
        help='启用调试模式（详细日志）'
    )
    
    parser.add_argument(
        '--work-dir', '-w',
        default=None,
        help='指定工作目录（用于Trae编辑器Builder模式）'
    )
    
    args = parser.parse_args()
    
    # 版本信息
    if args.version:
        print("🤖 AI编辑器专用MCP代码搜索服务器")
        print("版本: 2.0.0")
        print("支持: Trae AI, Claude, Cursor, VS Code")
        print("协议: MCP (Model Context Protocol)")
        return
    
    # 设置信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # 处理工作目录切换（Trae编辑器Builder模式支持）
        if args.work_dir:
            work_dir = os.path.abspath(args.work_dir)
            if os.path.exists(work_dir):
                original_cwd = os.getcwd()
                os.chdir(work_dir)
                
                # 设置工作目录环境变量
                os.environ['MCP_WORK_DIR'] = work_dir
                os.environ['TRAE_PROJECT_DIR'] = work_dir
                
                logger.info(f"📁 [Trae Builder] 工作目录已切换至: {work_dir}")
                logger.info(f"📍 原工作目录: {original_cwd}")
                logger.info(f"🌍 环境变量已设置: MCP_WORK_DIR={work_dir}")
                logger.info(f"🌍 环境变量已设置: TRAE_PROJECT_DIR={work_dir}")
            else:
                logger.error(f"❌ 指定的工作目录不存在: {work_dir}")
                sys.exit(1)
        else:
            # 如果没有指定工作目录，设置当前目录为环境变量
            current_dir = os.getcwd()
            if 'MCP_WORK_DIR' not in os.environ:
                os.environ['MCP_WORK_DIR'] = current_dir
                logger.info(f"🌍 环境变量已设置: MCP_WORK_DIR={current_dir}")
        
        # 处理配置文件路径（支持相对路径）
        if os.path.isabs(args.config):
            config_path = args.config
        else:
            # 相对路径基于当前工作目录解析
            config_path = os.path.abspath(args.config)
        
        # 确保配置文件目录存在（如果配置文件不存在）
        if not os.path.exists(config_path):
            config_dir = os.path.dirname(config_path)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
                logger.info(f"📁 已创建配置文件目录: {config_dir}")
            logger.warning(f"⚠️ 配置文件不存在: {config_path}，将使用默认配置")
        else:
            logger.info(f"📋 使用配置文件: {config_path}")
        
        # 测试模式
        if args.test:
            logger.info("🧪 [测试模式] 验证AI编辑器MCP服务器配置...")
            initialize_ai_components(config_path, args.work_dir)
            logger.info("✅ [测试模式] 配置验证成功，服务器可以正常启动")
            return
            
        # 调试模式
        if args.debug:
            logging.getLogger().setLevel(logging.DEBUG)
            logger.info("🐛 [调试模式] 已启用详细日志")
        
        # 初始化组件
        initialize_ai_components(config_path, args.work_dir)
        
        # 启动 Web 服务（如果配置启用）
        global web_service_process, web_service_thread
        web_service_process = start_web_service(config)
        
        if web_service_process:
            # 启动 Web 服务监控线程
            web_service_thread = threading.Thread(
                target=monitor_web_service,
                args=(web_service_process, config),
                daemon=True
            )
            web_service_thread.start()
            logger.info("🔄 [Web-Service] Web 服务监控线程已启动")
        
        # 启动FastMCP服务器
        logger.info("🚀 [AI-Editor] 启动FastMCP服务器...")
        logger.info("🔗 [AI-Editor] 等待AI编辑器连接...")
        logger.info("💡 [AI-Editor] 支持的编辑器: Trae AI, Claude, Cursor, VS Code")
        
        # 运行服务器
        mcp.run()
        
    except KeyboardInterrupt:
        logger.info("🛑 [AI-Editor] 用户中断，正在关闭服务器...")
    except Exception as e:
        logger.error(f"❌ [AI-Editor] 服务器启动失败: {e}")
        logger.error("💡 请检查配置文件和依赖项，或使用 --test 模式验证配置")
        sys.exit(1)

if __name__ == "__main__":
    main()