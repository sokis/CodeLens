#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置工具模块
提供统一的配置文件加载、处理和路径解析功能
"""

import os
import yaml
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


def get_runtime_dir(config: Dict[str, Any]) -> str:
    """
    获取运行时目录路径
    
    Args:
        config: 配置字典
        
    Returns:
        运行时目录路径
    """
    # 从配置中获取运行时目录
    runtime_dir = config.get('paths', {}).get('runtime_dir', '.codelens')
    
    # 基于当前工作目录解析相对路径
    if not os.path.isabs(runtime_dir):
        runtime_dir = os.path.join(os.getcwd(), runtime_dir)
    
    # 确保目录存在
    os.makedirs(runtime_dir, exist_ok=True)
    
    return runtime_dir


def resolve_path_template(path_template: str, config: Dict[str, Any]) -> str:
    """
    解析路径模板变量
    
    Args:
        path_template: 包含模板变量的路径字符串
        config: 配置字典
        
    Returns:
        解析后的实际路径
    """
    if not path_template:
        return path_template
        
    # 获取运行时目录
    runtime_dir = get_runtime_dir(config)
    
    # 替换模板变量
    resolved_path = path_template.replace('{runtime_dir}', runtime_dir)
    
    # 基于当前工作目录解析相对路径
    if not os.path.isabs(resolved_path):
        resolved_path = os.path.join(os.getcwd(), resolved_path)
    
    # 确保目录存在
    dir_path = os.path.dirname(resolved_path)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)
    
    return resolved_path


def load_ai_editor_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """
    加载AI编辑器优化的配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置字典，包含AI编辑器专用设置
        
    Raises:
        yaml.YAMLError: 配置文件格式错误时抛出
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
            
        # 验证AI编辑器配置
        if not config_data.get('server', {}).get('ai_optimized', False):
            logger.warning("配置文件未启用AI编辑器优化，建议更新配置")
            
        # 处理搜索目录配置，确保基于工作目录
        config_data = _process_search_directories(config_data)
        
        # 设置默认的AI编辑器配置
        config_data = _merge_ai_defaults(config_data)
                
        return config_data
        
    except FileNotFoundError:
        logger.warning(f"配置文件 {config_path} 不存在，使用默认配置")
        return _create_default_config(config_path)
        
    except yaml.YAMLError as e:
        logger.error(f"配置文件格式错误: {e}")
        raise
        
    except Exception as e:
        logger.warning(f"加载配置文件 {config_path} 失败: {e}，使用默认配置")
        return _get_fallback_config()


def get_database_path(config: Dict[str, Any]) -> str:
    """
    获取数据库文件路径，支持新旧配置格式并基于工作目录
    
    Args:
        config: 配置字典
        
    Returns:
        数据库文件路径
    """
    # 支持新格式的 database.file 字段（推荐）
    if 'database' in config and 'file' in config['database']:
        db_file = config['database']['file']
    # 支持 database.path 字段（向后兼容）
    elif 'database' in config and 'path' in config['database']:
        db_file = config['database']['path']
    # 支持旧格式的 db_file 字段（向后兼容）
    elif 'db_file' in config:
        db_file = config['db_file']
    else:
        # 使用默认路径
        db_file = 'search.db'
    
    # 解析路径模板变量
    db_file = resolve_path_template(db_file, config)
    
    return db_file


def _process_search_directories(config_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    处理搜索目录配置，确保基于工作目录
    
    Args:
        config_data: 配置数据字典
        
    Returns:
        处理后的配置数据字典
    """
    if 'repository' in config_data and 'search_directories' in config_data['repository']:
        search_dirs = config_data['repository']['search_directories']
        current_dir = os.getcwd()
        absolute_dirs = []
        
        for dir_path in search_dirs:
            if not os.path.isabs(dir_path):
                # 相对路径转换为基于工作目录的绝对路径
                absolute_dirs.append(os.path.join(current_dir, dir_path))
            else:
                absolute_dirs.append(dir_path)
        
        config_data['repository']['search_directories'] = absolute_dirs
        logger.info(f"🔍 搜索目录已基于工作目录处理: {absolute_dirs}")
        
    return config_data


def _merge_ai_defaults(config_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    合并AI编辑器默认配置
    
    Args:
        config_data: 配置数据字典
        
    Returns:
        合并后的配置数据字典
    """
    ai_defaults = {
        'ai_editor': {
            'response_timeout': 15,
            'max_context_lines': 50,
            'include_docstrings': True,
            'include_comments': True,
            'syntax_highlighting': True,
            'code_structure_analysis': True,
            'auto_completion_hints': True
        },
        'performance': {
            'parallel_processing': True,
            'memory_optimization': True,
            'index_preloading': True
        }
    }
    
    # 合并默认配置
    for key, value in ai_defaults.items():
        if key not in config_data:
            config_data[key] = value
        else:
            config_data[key] = {**value, **config_data[key]}
            
    return config_data


def _create_default_config(config_path: str) -> Dict[str, Any]:
    """
    创建默认配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        默认配置字典
    """
    # 确保配置文件目录存在
    config_dir = os.path.dirname(config_path)
    if config_dir and not os.path.exists(config_dir):
        os.makedirs(config_dir, exist_ok=True)
        logger.info(f"📁 已创建配置文件目录: {config_dir}")
    
    # 生成基于工作目录的默认配置
    current_dir = os.getcwd()
    default_config = {
        'server': {
            'ai_optimized': True,
            'name': 'AI编辑器专用代码搜索服务器',
            'version': '2.0.0'
        },
        'database': {
            'file': 'search.db',
            'timeout': 30
        },
        'search': {
            'max_results': 20,
            'default_limit': 15
        },
        'repository': {
            'path': '.',
            'search_directories': [current_dir]
        },
        'web': {
            'service': {
                'enabled': False,
                'host': 'localhost',
                'port': 5000,
                'debug': False
            }
        },
        'ai_editor': {
            'response_timeout': 15,
            'max_context_lines': 50,
            'include_docstrings': True,
            'include_comments': True,
            'syntax_highlighting': True,
            'code_structure_analysis': True,
            'auto_completion_hints': True
        },
        'performance': {
            'parallel_processing': True,
            'memory_optimization': True,
            'index_preloading': True
        }
    }
    
    # 保存默认配置到文件
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(default_config, f, default_flow_style=False, allow_unicode=True, indent=2)
        logger.info(f"📝 已生成默认配置文件: {config_path}")
    except Exception as e:
        logger.warning(f"无法保存默认配置文件: {e}")
    
    return default_config


def _get_fallback_config() -> Dict[str, Any]:
    """
    获取备用配置（当所有配置加载都失败时使用）
    
    Returns:
        备用配置字典
    """
    current_dir = os.getcwd()
    return {
        'server': {
            'ai_optimized': True,
            'name': 'AI编辑器专用代码搜索服务器',
            'version': '2.0.0'
        },
        'database': {
            'file': 'search.db',
            'timeout': 30
        },
        'search': {
            'max_results': 10,
            'default_limit': 10
        },
        'repository': {
            'path': '.',
            'search_directories': [current_dir]
        },
        'web': {
            'service': {
                'enabled': False,
                'host': 'localhost',
                'port': 5000,
                'debug': False
            }
        },
        'ai_editor': {
            'response_timeout': 15,
            'max_context_lines': 50,
            'include_docstrings': True,
            'include_comments': True,
            'syntax_highlighting': True,
            'code_structure_analysis': True,
            'auto_completion_hints': True
        },
        'performance': {
            'parallel_processing': True,
            'memory_optimization': True,
            'index_preloading': True
        }
    }


def validate_config(config: Dict[str, Any]) -> bool:
    """
    验证配置文件的有效性
    
    Args:
        config: 配置字典
        
    Returns:
        配置是否有效
    """
    required_keys = ['database', 'search', 'repository']
    
    for key in required_keys:
        if key not in config:
            logger.error(f"配置文件缺少必需的配置项: {key}")
            return False
    
    # 验证数据库配置
    db_config = config.get('database', {})
    if not db_config.get('file') and not db_config.get('path'):
        logger.error("数据库配置缺少文件路径")
        return False
    
    # 验证仓库配置
    repo_config = config.get('repository', {})
    if not repo_config.get('path'):
        logger.error("仓库配置缺少路径")
        return False
    
    return True


def get_config_template() -> str:
    """
    获取配置文件模板
    
    Returns:
        配置文件模板字符串
    """
    return """# AI编辑器专用代码搜索配置文件

# 服务器配置
server:
  ai_optimized: true
  name: "AI编辑器专用代码搜索服务器"
  version: "2.0.0"

# 数据库配置
database:
  file: "search.db"
  timeout: 30

# 搜索配置
search:
  max_results: 20
  default_limit: 15

# 仓库配置
repository:
  path: "."
  search_directories:
    - "src"
    - "lib"

# Web服务配置
web:
  service:
    enabled: false
    host: "localhost"
    port: 5000
    debug: false

# AI编辑器优化配置
ai_editor:
  response_timeout: 15
  max_context_lines: 50
  include_docstrings: true
  include_comments: true
  syntax_highlighting: true
  code_structure_analysis: true
  auto_completion_hints: true

# 性能配置
performance:
  parallel_processing: true
  memory_optimization: true
  index_preloading: true
"""


def get_log_path(config: Dict[str, Any]) -> str:
    """
    获取日志文件路径
    
    Args:
        config: 配置字典
        
    Returns:
        日志文件路径
    """
    log_file = config.get('logging', {}).get('file', '{runtime_dir}/logs/app.log')
    return resolve_path_template(log_file, config)


def get_cache_dir(config: Dict[str, Any]) -> str:
    """
    获取缓存目录路径
    
    Args:
        config: 配置字典
        
    Returns:
        缓存目录路径
    """
    cache_dir = config.get('cache', {}).get('cache_dir') or config.get('paths', {}).get('cache_dir', '{runtime_dir}/cache')
    return resolve_path_template(cache_dir, config)


def get_backup_dir(config: Dict[str, Any]) -> str:
    """
    获取备份目录路径
    
    Args:
        config: 配置字典
        
    Returns:
        备份目录路径
    """
    backup_dir = config.get('database', {}).get('backup_path') or config.get('paths', {}).get('backup_dir', '{runtime_dir}/backups')
    return resolve_path_template(backup_dir, config)


def get_temp_dir(config: Dict[str, Any]) -> str:
    """
    获取临时目录路径
    
    Args:
        config: 配置字典
        
    Returns:
        临时目录路径
    """
    temp_dir = config.get('paths', {}).get('temp_dir', '{runtime_dir}/tmp')
    return resolve_path_template(temp_dir, config)