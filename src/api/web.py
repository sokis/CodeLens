#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web 搜索服务
基于 Flask 的代码搜索 Web 界面和 API
"""

import secrets
import os
import json
import sys
from pathlib import Path
import time
from flask import Flask, request, jsonify, render_template_string, send_from_directory

# 导入本地模块
# 添加核心模块路径
core_path = Path(__file__).parent.parent / "core"
utils_path = Path(__file__).parent.parent / "utils"
sys.path.insert(0, str(core_path))
sys.path.insert(0, str(utils_path))

# 直接使用绝对导入，避免相对导入问题
try:
    from core.semantic_search import SemanticSearchEngine
    from core.database import CodeDatabase
    from utils.config_utils import load_ai_editor_config, get_database_path
except ImportError:
    # 尝试相对导入
    try:
        from semantic_search import SemanticSearchEngine
        from database import CodeDatabase
        from config_utils import load_ai_editor_config, get_database_path
    except ImportError:
        # 最后尝试直接导入模块
        import semantic_search
        import database
        SemanticSearchEngine = semantic_search.SemanticSearchEngine
        CodeDatabase = database.CodeDatabase
        # 如果无法导入配置工具，设为None
        load_ai_editor_config = None
        get_database_path = None

import yaml


class CodeSearchWebApp:
    """代码搜索 Web 应用"""
    
    def __init__(self, config_path: str = "config/config.yaml") -> None:
        """
        初始化 Web 应用
        
        Args:
            config_path: 配置文件路径，默认使用统一的配置文件 config/config.yaml
        """
        # 使用统一的配置加载函数
        if load_ai_editor_config:
            self.config = load_ai_editor_config(config_path)
        else:
            # 备用实现（如果导入失败）
            self.config = self._load_ai_editor_config(config_path)
            
        self.search_engine = SemanticSearchEngine(config_path)
        
        # 获取数据库文件路径，支持新旧配置格式
        if get_database_path is not None:
            db_file = get_database_path(self.config)
        else:
            db_file = self._get_database_path()
            
        self.db = CodeDatabase(db_file)
        
        # 获取调试模式配置
        debug = self.config.get('web', {}).get('service', {}).get('debug', False)
        
        # 创建 Flask 应用
        self.app = Flask(__name__)
        # 安全配置：使用环境变量或生成随机密钥
        secret_key = os.environ.get('FLASK_SECRET_KEY')
        if not secret_key:
            # 生产环境警告
            if not debug:
                print("⚠️ 警告：生产环境未设置FLASK_SECRET_KEY环境变量，使用随机生成的密钥")
            secret_key = secrets.token_hex(32)  # 生成64字符的随机密钥
        
        self.app.secret_key = secret_key
        
        # 注册路由
        self._register_routes()
    
    def _load_ai_editor_config(self, config_path: str) -> dict:
        """
        加载AI编辑器优化的配置文件，与 MCP 服务器使用相同的配置策略
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            配置字典，包含AI编辑器专用设置
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
                
            # 验证AI编辑器配置
            if not config_data.get('server', {}).get('ai_optimized', False):
                print("警告: 配置文件未启用AI编辑器优化，建议更新配置")
                
            # 处理搜索目录配置，确保基于工作目录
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
                print(f"🔍 搜索目录已基于工作目录处理: {absolute_dirs}")
                
            # 设置默认的AI编辑器配置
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
            
        except FileNotFoundError:
            print(f"警告: 配置文件 {config_path} 不存在，使用默认配置")
            
            # 确保配置文件目录存在
            config_dir = os.path.dirname(config_path)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
                print(f"📁 已创建配置文件目录: {config_dir}")
            
            # 生成基于工作目录的默认配置
            current_dir = os.getcwd()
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
            default_config = {
                'database': {'file': 'search.db'},
                'search': {'max_results': 20, 'default_limit': 15},
                'repository': {'search_directories': [current_dir]},
                'ai_editor': ai_defaults['ai_editor'],
                'performance': ai_defaults['performance']
            }
            
            # 保存默认配置到文件
            try:
                with open(config_path, 'w', encoding='utf-8') as f:
                    yaml.dump(default_config, f, default_flow_style=False, allow_unicode=True, indent=2)
                print(f"📝 已生成默认配置文件: {config_path}")
            except Exception as e:
                print(f"警告: 无法保存默认配置文件: {e}")
            
            return default_config
        except yaml.YAMLError as e:
            print(f"错误: 配置文件格式错误: {e}")
            return self._get_default_config()
        except Exception as e:
            print(f"警告: 加载配置文件 {config_path} 失败: {e}，使用默认配置")
            return self._get_default_config()
    
    def _get_default_config(self) -> dict:
        """
        获取默认配置
        
        Returns:
            默认配置字典
        """
        return {
            'database': {
                'path': 'search.db'
            },
            'search': {
                'model_name': 'sentence-transformers/all-MiniLM-L6-v2',
                'max_results': 50,
                'similarity_threshold': 0.3,
                'cache_size': 1000
            }
        }
    
    def _get_database_path(self) -> str:
        """
        获取数据库文件路径
        
        Returns:
            数据库文件路径
        """
        # 如果有公共函数，使用公共函数
        if get_database_path:
            return get_database_path(self.config)
        
        # 否则使用本地实现（向后兼容）
        # 支持 database.file 字段
        if 'database' in self.config and 'file' in self.config['database']:
            db_file = self.config['database']['file']
        # 支持 database.path 字段（向后兼容）
        elif 'database' in self.config and 'path' in self.config['database']:
            db_file = self.config['database']['path']
        else:
            # 使用默认路径
            db_file = 'search.db'
        
        # 基于当前工作目录解析相对路径
        if not os.path.isabs(db_file):
            # 处理模板变量
            if '{runtime_dir}' in db_file:
                # 从配置中获取运行时目录，默认为 .codelens
                runtime_dir = self.config.get('paths', {}).get('runtime_dir', '.codelens')
                db_file = db_file.replace('{runtime_dir}', runtime_dir)
            
            # 确保数据库文件在运行时目录中
            if not (db_file.startswith('.codelens/') or db_file.startswith('{runtime_dir}/')):
                runtime_dir = self.config.get('paths', {}).get('runtime_dir', '.codelens')
                db_file = os.path.join(runtime_dir, os.path.basename(db_file))
            db_file = os.path.join(os.getcwd(), db_file)
        
        # 确保目录存在
        os.makedirs(os.path.dirname(db_file), exist_ok=True)
        
        return db_file
    
    def _register_routes(self) -> None:
        """注册 Flask 路由"""
        
        @self.app.route('/')
        def index():
            """主页"""
            return render_template_string(self._get_index_template())
        
        @self.app.route('/api/search', methods=['POST'])
        def api_search():
            """搜索 API"""
            try:
                # 首先尝试解析JSON，如果失败则返回400错误
                try:
                    data = request.get_json(force=True)
                except Exception as json_error:
                    return jsonify({'error': '无效的JSON格式'}), 400
                
                if not data or 'query' not in data:
                    return jsonify({'error': '缺少查询参数'}), 400
                
                query = data['query'].strip()
                if not query:
                    return jsonify({'error': '查询不能为空'}), 400
                
                limit = data.get('limit', self.config.get('max_results', 10))
                
                # 执行搜索
                start_time = time.time()
                results = self.search_engine.search(query, limit)
                search_time = time.time() - start_time
                
                # 格式化结果
                formatted_results = []
                for result in results:
                    formatted_result = {
                        'id': result['id'],
                        'name': result['name'],
                        'type': result['type'],
                        'file_path': result['file_path'],
                        'language': result['language'],
                        'start_line': result['start_line'],
                        'end_line': result['end_line'],
                        'relevance_score': round(result['relevance_score'], 2),
                        'docstring': result.get('docstring', ''),
                        'parameters': result.get('parameters', []),
                        'code_snippet': self._get_code_snippet(result)
                    }
                    formatted_results.append(formatted_result)
                
                return jsonify({
                    'query': query,
                    'results': formatted_results,
                    'total_count': len(formatted_results),
                    'search_time': round(search_time, 3)
                })
                
            except Exception as e:
                return jsonify({'error': f'搜索失败: {str(e)}'}), 500
        
        @self.app.route('/api/stats')
        def api_stats():
            """获取统计信息 API"""
            try:
                stats = self.db.get_stats()
                # 添加CORS头部以支持跨域请求
                response = jsonify(stats)
                response.headers.add('Access-Control-Allow-Origin', '*')
                return response
            except Exception as e:
                return jsonify({'error': f'获取统计信息失败: {str(e)}'}), 500
        
        @self.app.route('/api/history')
        def api_history():
            """获取搜索历史 API"""
            try:
                limit = request.args.get('limit', 20, type=int)
                history = self.db.get_search_history(limit)
                return jsonify(history)
            except Exception as e:
                return jsonify({'error': f'获取搜索历史失败: {str(e)}'}), 500
        
        @self.app.route('/api/file/<path:file_path>')
        def api_file_content(file_path):
            """获取文件内容 API"""
            try:
                # 安全检查：确保文件路径在允许的范围内
                if not self._is_safe_path(file_path):
                    return jsonify({'error': '文件路径不安全'}), 403
                
                if not os.path.exists(file_path):
                    return jsonify({'error': '文件不存在'}), 404
                
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                return jsonify({
                    'file_path': file_path,
                    'content': content,
                    'line_count': len(content.splitlines())
                })
                
            except Exception as e:
                return jsonify({'error': f'读取文件失败: {str(e)}'}), 500
        
        @self.app.errorhandler(404)
        def not_found(error):
            """404 错误处理"""
            return jsonify({'error': '页面未找到'}), 404
        
        @self.app.errorhandler(500)
        def internal_error(error):
            """500 错误处理"""
            return jsonify({'error': '服务器内部错误'}), 500
    
    def _get_code_snippet(self, result: dict, context_lines: int = 3) -> str:
        """
        获取代码片段
        
        Args:
            result: 搜索结果
            context_lines: 上下文行数
            
        Returns:
            代码片段
        """
        try:
            file_path = result['file_path']
            start_line = max(1, result['start_line'] - context_lines)
            end_line = result['end_line'] + context_lines
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                # 提取指定行范围
                snippet_lines = lines[start_line-1:end_line]
                snippet = ''.join(snippet_lines)
                
                return snippet
            
        except Exception as e:
            print(f"获取代码片段失败: {e}")
        
        return result.get('body', '')[:500] + '...' if result.get('body') else ''
    
    def _is_safe_path(self, file_path: str) -> bool:
        """
        检查文件路径是否安全
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否安全
        """
        # 基本安全检查
        if '..' in file_path or file_path.startswith('/'):
            return False
        
        # 检查是否在允许的目录范围内
        repo_path = self.config.get('repo_path', '')
        if repo_path and not file_path.startswith(repo_path):
            return False
        
        return True
    
    def _get_index_template(self) -> str:
        """
        获取主页 HTML 模板
        
        Returns:
            HTML 模板字符串
        """
        return '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>本地代码语义搜索</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            font-weight: 300;
        }
        
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .search-section {
            padding: 40px;
            background: #f8f9fa;
        }
        
        .search-box {
            display: flex;
            gap: 15px;
            margin-bottom: 30px;
        }
        
        .search-input {
            flex: 1;
            padding: 15px 20px;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        
        .search-input:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .search-btn {
            padding: 15px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        .search-btn:hover {
            transform: translateY(-2px);
        }
        
        .search-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .stats {
            display: flex;
            justify-content: space-around;
            margin-bottom: 30px;
            padding: 20px;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        
        .stat-item {
            text-align: center;
        }
        
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-label {
            color: #6c757d;
            margin-top: 5px;
        }
        
        .results {
            background: white;
            border-radius: 8px;
            overflow: hidden;
        }
        
        .result-item {
            padding: 20px;
            border-bottom: 1px solid #e9ecef;
            transition: background-color 0.2s;
        }
        
        .result-item:hover {
            background-color: #f8f9fa;
        }
        
        .result-item:last-child {
            border-bottom: none;
        }
        
        .result-header {
            display: flex;
            justify-content: between;
            align-items: center;
            margin-bottom: 10px;
        }
        
        .result-name {
            font-size: 1.2em;
            font-weight: bold;
            color: #2c3e50;
        }
        
        .result-type {
            background: #667eea;
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            margin-left: 10px;
        }
        
        .result-score {
            color: #28a745;
            font-weight: bold;
            margin-left: auto;
        }
        
        .result-meta {
            color: #6c757d;
            margin-bottom: 10px;
        }
        
        .result-description {
            color: #495057;
            margin-bottom: 10px;
            font-style: italic;
        }
        
        .result-code {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 4px;
            padding: 15px;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 0.9em;
            overflow-x: auto;
            white-space: pre;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            color: #6c757d;
        }
        
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 20px;
        }
        
        .search-info {
            text-align: center;
            color: #6c757d;
            margin-bottom: 20px;
        }
        
        @media (max-width: 768px) {
            .search-box {
                flex-direction: column;
            }
            
            .stats {
                flex-direction: column;
                gap: 20px;
            }
            
            .result-header {
                flex-direction: column;
                align-items: flex-start;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 本地代码语义搜索</h1>
            <p>TreeSitter + SQLite + NLP 驱动的智能代码搜索引擎</p>
        </div>
        
        <div class="search-section">
            <div class="search-box">
                <input type="text" class="search-input" id="searchInput" 
                       placeholder="输入搜索内容，如：支付状态更新函数、用户登录验证..." 
                       onkeypress="handleKeyPress(event)">
                <button class="search-btn" id="searchBtn" onclick="performSearch()">搜索</button>
            </div>
            
            <div class="stats" id="stats">
                <div class="stat-item">
                    <div class="stat-number" id="totalFiles">-</div>
                    <div class="stat-label">文件数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number" id="totalFunctions">-</div>
                    <div class="stat-label">函数数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number" id="totalClasses">-</div>
                    <div class="stat-label">类数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number" id="dbSize">-</div>
                    <div class="stat-label">索引大小</div>
                </div>
            </div>
            
            <div id="searchInfo" class="search-info" style="display: none;"></div>
            <div id="error" class="error" style="display: none;"></div>
            <div id="loading" class="loading" style="display: none;">
                <p>🔍 搜索中...</p>
            </div>
            
            <div id="results" class="results"></div>
        </div>
    </div>

    <script>
        // 页面加载时获取统计信息
        document.addEventListener('DOMContentLoaded', function() {
            loadStats();
        });
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                performSearch();
            }
        }
        
        async function loadStats() {
            try {
                console.log('开始加载统计信息...');
                const response = await fetch('/api/stats');
                const stats = await response.json();
                console.log('API返回数据:', stats);
                
                document.getElementById('totalFiles').textContent = stats.files || 0;
                document.getElementById('totalFunctions').textContent = stats.functions || 0;
                document.getElementById('totalClasses').textContent = stats.classes || 0;
                document.getElementById('dbSize').textContent = (stats.db_size_mb || 0).toFixed(1) + ' MB';
                console.log('统计信息更新完成');
            } catch (error) {
                console.error('加载统计信息失败:', error);
            }
        }
        
        async function performSearch() {
            const query = document.getElementById('searchInput').value.trim();
            if (!query) {
                showError('请输入搜索内容');
                return;
            }
            
            hideError();
            showLoading(true);
            
            try {
                const response = await fetch('/api/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ query: query })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    displayResults(data);
                } else {
                    showError(data.error || '搜索失败');
                }
            } catch (error) {
                showError('网络错误: ' + error.message);
            } finally {
                showLoading(false);
            }
        }
        
        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            const searchInfoDiv = document.getElementById('searchInfo');
            
            // 显示搜索信息
            searchInfoDiv.innerHTML = `找到 <strong>${data.total_count}</strong> 个结果，耗时 <strong>${data.search_time}</strong> 秒`;
            searchInfoDiv.style.display = 'block';
            
            if (data.results.length === 0) {
                resultsDiv.innerHTML = '<div class="loading"><p>😔 没有找到相关结果</p></div>';
                return;
            }
            
            let html = '';
            data.results.forEach(result => {
                html += `
                    <div class="result-item">
                        <div class="result-header">
                            <span class="result-name">${escapeHtml(result.name)}</span>
                            <span class="result-type">${result.type}</span>
                            <span class="result-score">分数: ${result.relevance_score}</span>
                        </div>
                        <div class="result-meta">
                            📁 ${escapeHtml(result.file_path)} (${result.language}) 
                            📍 第 ${result.start_line}-${result.end_line} 行
                        </div>
                        ${result.docstring ? `<div class="result-description">${escapeHtml(result.docstring)}</div>` : ''}
                        ${result.parameters && result.parameters.length > 0 ? 
                            `<div class="result-meta">参数: ${result.parameters.join(', ')}</div>` : ''}
                        ${result.code_snippet ? 
                            `<div class="result-code">${escapeHtml(result.code_snippet)}</div>` : ''}
                    </div>
                `;
            });
            
            resultsDiv.innerHTML = html;
        }
        
        function showLoading(show) {
            const loadingDiv = document.getElementById('loading');
            const searchBtn = document.getElementById('searchBtn');
            
            loadingDiv.style.display = show ? 'block' : 'none';
            searchBtn.disabled = show;
            searchBtn.textContent = show ? '搜索中...' : '搜索';
        }
        
        function showError(message) {
            const errorDiv = document.getElementById('error');
            errorDiv.textContent = message;
            errorDiv.style.display = 'block';
        }
        
        function hideError() {
            const errorDiv = document.getElementById('error');
            errorDiv.style.display = 'none';
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
    </script>
</body>
</html>
        '''
    
    def run(self, host: str = None, port: int = None, debug: bool = None) -> None:
        """
        启动Web服务器
        
        Args:
            host: 主机地址，默认从配置文件读取
            port: 端口号，默认从配置文件读取
            debug: 调试模式，默认从配置文件读取
        """
        # 使用统一配置文件的 web.service 配置结构，与 fastmcp_server.py 保持一致
        web_config = self.config.get('web', {}).get('service', {})
        
        host = host or web_config.get('host', 'localhost')
        port = port or web_config.get('port', 5000)
        debug = debug if debug is not None else web_config.get('debug', False)
        
        print(f"🚀 启动代码搜索服务...")
        print(f"📍 访问地址: http://{host}:{port}")
        
        # 获取数据库路径
        db_path = self._get_database_path()
        print(f"🔍 数据库: {db_path}")
        
        # 获取搜索目录
        search_dirs = self.config.get('repository', {}).get('search_directories', ['.'])
        print(f"📁 搜索目录: {search_dirs}")
        
        self.app.run(host=host, port=port, debug=debug)


def main() -> None:
    """主函数，启动 Web 应用"""
    import argparse
    
    parser = argparse.ArgumentParser(description='代码搜索 Web 服务')
    parser.add_argument('--config', default='config/config.yaml',
                        help='配置文件路径 (默认: config/config.yaml)')
    parser.add_argument('--host', help='服务器主机地址（覆盖配置文件）')
    parser.add_argument('--port', type=int, help='服务器端口（覆盖配置文件）')
    parser.add_argument('--debug', action='store_true', help='启用调试模式（覆盖配置文件）')
    
    args = parser.parse_args()
    
    try:
        app = CodeSearchWebApp(args.config)
        print(f"🚀 启动代码搜索 Web 服务...")
        print(f"📁 配置文件: {args.config}")
        
        # 运行服务器，命令行参数会覆盖配置文件
        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug if args.debug else None
        )
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)


# 创建全局app实例供导入使用（使用默认配置避免文件依赖）
try:
    app = CodeSearchWebApp()
except Exception:
    # 如果配置文件不存在，创建一个最小化的app实例
    app = None

if __name__ == "__main__":
    main()