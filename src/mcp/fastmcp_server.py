#!/usr/bin/env python3
"""
FastMCP代码搜索服务器 - 优化版本
使用FastMCP框架提供代码搜索功能的MCP服务器实现
"""

import argparse
import json
import logging
import os
import signal
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from mcp.server.fastmcp import FastMCP

# 导入本地模块
import sys
from pathlib import Path

# 添加核心模块路径到系统路径
core_path = Path(__file__).parent.parent / "core"
sys.path.insert(0, str(core_path))

from semantic_search import SemanticSearchEngine
from database import CodeDatabase

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,  # 改为DEBUG级别
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastMCP服务器实例
mcp = FastMCP("code-search-server")

# 全局变量存储配置和组件
config = {}
search_engine = None
db_manager = None

def load_config(config_path: str = "mcp_config.yaml") -> Dict[str, Any]:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置字典
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.warning(f"配置文件 {config_path} 不存在，使用默认配置")
        return {
            'database': {'file': 'search.db'},
            'search': {'max_results': 10},
            'repository': {'path': '.'}
        }

def initialize_components(config_path: str = "mcp_config.yaml"):
    """
    初始化搜索引擎和数据库管理器
    
    Args:
        config_path: 配置文件路径
    """
    global config, search_engine, db_manager
    
    config = load_config(config_path)
    search_engine = SemanticSearchEngine(config_path)
    
    # 使用绝对路径确保数据库文件正确加载
    db_file = config.get('database', {}).get('file', 'search.db')
    if not os.path.isabs(db_file):
        db_file = os.path.abspath(db_file)
    
    db_manager = CodeDatabase(db_file)
    
    logger.info(f"FastMCP代码搜索服务器组件初始化完成，数据库路径: {db_file}")

@mcp.tool()
async def search_code(query: str, limit: int = 10, file_type: str = "") -> str:
    """
    搜索代码库中的相关代码片段
    
    Args:
        query: 搜索查询字符串
        limit: 返回结果数量限制 (默认: 10, 最大: 100)
        file_type: 文件类型过滤（如：.py, .js等）
        
    Returns:
        搜索结果的JSON字符串
    """
    try:
        # 使用全局的搜索引擎实例，如果未初始化则先初始化
        global search_engine
        logger.info(f"MCP工具调用 - 搜索查询: {query}, 限制: {limit}")
        logger.info(f"当前工作目录: {os.getcwd()}")
        logger.info(f"搜索引擎状态: {'已初始化' if search_engine is not None else '未初始化'}")
        
        if search_engine is None:
            # 确保使用正确的配置文件路径 - 使用当前工作目录
            config_path = "mcp_config.yaml"
            if not os.path.exists(config_path):
                config_path = os.path.join(os.getcwd(), "mcp_config.yaml")
            logger.info(f"初始化搜索引擎，配置文件路径: {config_path}")
            initialize_components(config_path)
            logger.info("搜索引擎初始化完成")
            
        # 限制结果数量
        limit = min(max(1, limit), 100)
        
        logger.info(f"调用搜索引擎搜索: {query}")
        results = search_engine.search(query, limit=limit)
        logger.info(f"搜索引擎返回结果数量: {len(results)}")
        
        # 如果指定了文件类型，进行过滤
        if file_type:
            results = [r for r in results if r.get('file_path', '').endswith(file_type)]
            logger.info(f"文件类型过滤后结果数量: {len(results)}")

        result = {
            'success': True,
            'query': query,
            'results': results,
            'total_results': len(results)
        }
        
        logger.info(f"返回搜索结果: {len(results)} 个结果")
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"搜索代码时出错: {e}")
        error_result = {
            'success': False,
            'error': str(e),
            'query': query,
            'results': [],
            'total_results': 0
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
        # 直接创建数据库实例，不依赖全局变量
        config = load_config()
        db_file = config.get('database', {}).get('file', 'search.db')
        if not os.path.isabs(db_file):
            db_file = os.path.abspath(db_file)
        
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
        config_path = base_dir / "mcp_config.yaml"
        
        # 记录调试信息
        logger.debug(f"get_database_stats - 基准目录: {base_dir}")
        logger.debug(f"get_database_stats - 配置文件路径: {config_path}")
        logger.debug(f"get_database_stats - 当前工作目录: {os.getcwd()}")
        
        # 加载配置
        config = load_config(str(config_path))
        
        # 获取数据库路径
        db_path = config.get('database', {}).get('file', 'search.db')
        
        # 确保使用绝对路径
        if not os.path.isabs(db_path):
            db_path = str(base_dir / db_path)
        
        logger.debug(f"get_database_stats - 配置中的数据库文件: {config.get('database', {}).get('file', 'search.db')}")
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
    信号处理函数，用于优雅地处理Ctrl+C中断
    
    Args:
        signum: 信号编号
        frame: 当前栈帧
    """
    logger.info("接收到中断信号，正在优雅退出...")
    sys.exit(0)


def main():
    """
    主函数：解析命令行参数并启动FastMCP服务器
    """
    # 注册信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    parser = argparse.ArgumentParser(description="FastMCP代码搜索服务器")
    parser.add_argument("--config", default="mcp_config.yaml", 
                       help="配置文件路径 (默认: mcp_config.yaml)")
    
    args = parser.parse_args()
    
    try:
        # 只有在组件未初始化时才初始化
        if search_engine is None or db_manager is None:
            initialize_components(config_path=args.config)
        
        # 运行FastMCP服务器
        logger.info("启动FastMCP代码搜索服务器")
        mcp.run()
        
    except KeyboardInterrupt:
        logger.info("接收到键盘中断，正在优雅退出...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"启动服务器时出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()