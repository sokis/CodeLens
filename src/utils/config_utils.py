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


def load_ai_editor_config(config_path: str = ".codelens/config.yml") -> Dict[str, Any]:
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


def _process_search_directories(config_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    处理搜索目录配置，确保基于工作目录的绝对路径
    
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
    创建并保存默认配置文件
    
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
        'database': {'file': '.codelens/search.db'},
        'search': {'max_results': 20, 'default_limit': 15},
        'repository': {'search_directories': [current_dir]},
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
    获取后备默认配置（当无法创建配置文件时使用）
    
    Returns:
        后备配置字典
    """
    return {
        'database': {
            'path': '.codelens/search.db'
        },
        'search': {
            'model_name': 'sentence-transformers/all-MiniLM-L6-v2',
            'max_results': 50,
            'similarity_threshold': 0.3,
            'cache_size': 1000
        }
    }


def get_database_path(config: Dict[str, Any]) -> str:
    """
    获取数据库文件路径，支持新旧配置格式并基于工作目录
    
    Args:
        config: 配置字典
        
    Returns:
        数据库文件路径
    """
    # 支持旧格式的 db_file 字段
    if 'db_file' in config:
        db_file = config['db_file']
    # 支持新格式的 database.file 字段
    elif 'database' in config and 'file' in config['database']:
        db_file = config['database']['file']
    # 支持 database.path 字段（向后兼容）
    elif 'database' in config and 'path' in config['database']:
        db_file = config['database']['path']
    else:
        # 使用默认路径
        db_file = '.codelens/search.db'
    
    # 基于当前工作目录解析相对路径
    if not os.path.isabs(db_file):
        db_file = os.path.join(os.getcwd(), '.codelens', os.path.basename(db_file))
    
    # 确保目录存在
    os.makedirs(os.path.dirname(db_file), exist_ok=True)
    
    return db_file


def ensure_directory_exists(file_path: str) -> None:
    """
    确保文件路径的目录存在
    
    Args:
        file_path: 文件路径
    """
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
        logger.info(f"📁 已创建目录: {directory}")


def resolve_path(path: str, base_dir: Optional[str] = None) -> str:
    """
    解析路径，将相对路径转换为绝对路径
    
    Args:
        path: 要解析的路径
        base_dir: 基准目录，默认为当前工作目录
        
    Returns:
        解析后的绝对路径
    """
    if os.path.isabs(path):
        return path
    
    if base_dir is None:
        base_dir = os.getcwd()
    
    return os.path.join(base_dir, path)


def validate_config_structure(config: Dict[str, Any]) -> bool:
    """
    验证配置文件结构的基本有效性
    
    Args:
        config: 配置字典
        
    Returns:
        配置是否有效
    """
    required_sections = ['database', 'search']
    
    for section in required_sections:
        if section not in config:
            logger.warning(f"配置文件缺少必需的 '{section}' 部分")
            return False
    
    return True


def get_config_value(config: Dict[str, Any], key_path: str, default: Any = None) -> Any:
    """
    从配置字典中获取嵌套键值
    
    Args:
        config: 配置字典
        key_path: 键路径，使用点号分隔，如 'database.file'
        default: 默认值
        
    Returns:
        配置值或默认值
    """
    keys = key_path.split('.')
    value = config
    
    try:
        for key in keys:
            value = value[key]
        return value
    except (KeyError, TypeError):
        return default