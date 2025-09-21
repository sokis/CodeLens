#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MCP代码搜索服务器
一个基于MCP协议的智能代码搜索服务器，提供语义搜索和代码理解功能。
"""

__version__ = "1.0.0"
__author__ = "Local Code Search Team"
__email__ = "support@localcodesearch.com"
__description__ = "MCP代码搜索服务器 - 智能代码搜索和理解工具"

# 导入核心模块
from .core.semantic_search import SemanticSearchEngine
from .core.database import CodeDatabase
from .core.enhanced_search_engine import EnhancedSearchEngine

# 导入MCP服务器
# from .mcp.mcp_server import SimpleMCPServer as MCPServer
# FastMCP服务器是基于函数的，不导入类
# from .mcp.fastmcp_server import FastMCPServer

# API服务器延迟导入，避免循环导入问题
# from .api.web import app as web_app

__all__ = [
    "__version__",
    "__author__", 
    "__email__",
    "__description__",
    "SemanticSearchEngine",
    "CodeDatabase", 
    "EnhancedSearchEngine",
    # "web_app"  # 延迟导入
]