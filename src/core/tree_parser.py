#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TreeSitter 代码解析模块
用于解析不同编程语言的代码结构，提取函数、类等信息
"""

import os
import tree_sitter
from tree_sitter import Language, Parser
import yaml
from typing import List, Dict, Any, Optional


class TreeSitterParser:
    """TreeSitter 代码解析器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化解析器
        
        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self.languages = {}
        self.parsers = {}
        self._init_languages()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        加载配置文件
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            配置字典
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _init_languages(self):
        """初始化支持的编程语言"""
        try:
            # 使用tree-sitter-languages包提供的便捷方法
            from tree_sitter_languages import get_language, get_parser
            
            for lang in self.config['languages']:
                try:
                    # 使用tree-sitter-languages包的便捷方法
                    language = get_language(lang)
                    parser = get_parser(lang)
                    
                    self.languages[lang] = language
                    self.parsers[lang] = parser
                    
                    print(f"✅ 已加载 {lang} 语言支持")
                except Exception as e:
                    print(f"❌ 加载 {lang} 语言失败: {e}")
                    continue
                    
        except ImportError:
            # 如果没有tree-sitter-languages包，回退到原始方法
            print("⚠️ 未找到tree-sitter-languages包，使用原始方法")
            self._init_languages_fallback()
    
    def _init_languages_fallback(self):
        """回退的语言初始化方法"""
        # 语言模块映射
        language_modules = {
            'python': 'tree_sitter_python',
            'javascript': 'tree_sitter_javascript', 
            'java': 'tree_sitter_java',
            'go': 'tree_sitter_go'
        }
        
        for lang in self.config['languages']:
            try:
                # 动态导入语言模块
                module_name = language_modules.get(lang)
                if module_name:
                    try:
                        # 导入对应的tree-sitter语言模块
                        module = __import__(module_name)
                        
                        # 使用正确的Language构造函数（传递PyCapsule和语言名称）
                        language = Language(module.language(), lang)
                        self.languages[lang] = language
                        
                        # 创建解析器并设置语言
                        parser = Parser(language)
                        self.parsers[lang] = parser
                        
                        print(f"✅ 已加载 {lang} 语言支持")
                    except ImportError:
                        print(f"❌ 未找到 {lang} 语言模块: {module_name}")
                        continue
                else:
                    print(f"❌ 不支持的语言: {lang}")
            except Exception as e:
                print(f"❌ 加载 {lang} 语言失败: {e}")
                continue
    
    def parse_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        解析单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            解析结果字典，包含函数、类等信息
        """
        # 根据文件扩展名确定语言
        lang = self._detect_language(file_path)
        if not lang or lang not in self.parsers:
            return None
        
        try:
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 解析代码
            tree = self.parsers[lang].parse(bytes(content, 'utf-8'))
            
            # 提取代码结构
            result = {
                'file_path': file_path,
                'language': lang,
                'content': content,
                'functions': [],
                'classes': [],
                'imports': [],
                'comments': []
            }
            
            # 遍历语法树提取信息
            self._extract_code_elements(tree.root_node, content, result)
            
            return result
            
        except Exception as e:
            print(f"解析文件 {file_path} 失败: {e}")
            return None
    
    def _detect_language(self, file_path: str) -> Optional[str]:
        """
        根据文件扩展名检测编程语言
        
        Args:
            file_path: 文件路径
            
        Returns:
            语言名称
        """
        ext = os.path.splitext(file_path)[1].lower()
        
        for lang, extensions in self.config['file_extensions'].items():
            if ext in extensions:
                return lang
        
        return None
    
    def _extract_code_elements(self, node, content: str, result: Dict[str, Any]):
        """
        从语法树节点中提取代码元素
        
        Args:
            node: 语法树节点
            content: 文件内容
            result: 结果字典
        """
        # 根据节点类型提取不同的代码元素
        if node.type == 'function_definition':
            self._extract_function(node, content, result)
        elif node.type == 'class_definition':
            self._extract_class(node, content, result)
        elif node.type in ['import_statement', 'import_from_statement']:
            self._extract_import(node, content, result)
        elif node.type == 'comment':
            self._extract_comment(node, content, result)
        
        # 递归处理子节点
        for child in node.children:
            self._extract_code_elements(child, content, result)
    
    def _extract_function(self, node, content: str, result: Dict[str, Any]):
        """
        提取函数信息
        
        Args:
            node: 函数节点
            content: 文件内容
            result: 结果字典
        """
        try:
            # 获取函数名
            name_node = node.child_by_field_name('name')
            if name_node:
                # 使用UTF-8编码的字节来正确提取文本
                content_bytes = content.encode('utf-8')
                func_name = content_bytes[name_node.start_byte:name_node.end_byte].decode('utf-8')
                
                # 获取函数体
                func_body = content_bytes[node.start_byte:node.end_byte].decode('utf-8')
                
                # 计算行号
                start_line = content[:node.start_byte].count('\n') + 1
                end_line = content[:node.end_byte].count('\n') + 1
                
                # 提取参数
                parameters = self._extract_parameters(node, content)
                
                # 提取文档字符串
                docstring = self._extract_docstring(node, content)
                
                result['functions'].append({
                    'name': func_name,
                    'start_line': start_line,
                    'end_line': end_line,
                    'parameters': parameters,
                    'docstring': docstring,
                    'body': func_body
                })
                
        except Exception as e:
            print(f"提取函数信息失败: {e}")
    
    def _extract_class(self, node, content: str, result: Dict[str, Any]):
        """
        提取类信息
        
        Args:
            node: 类节点
            content: 文件内容
            result: 结果字典
        """
        try:
            # 获取类名
            name_node = node.child_by_field_name('name')
            if name_node:
                # 使用UTF-8编码的字节来正确提取文本
                content_bytes = content.encode('utf-8')
                class_name = content_bytes[name_node.start_byte:name_node.end_byte].decode('utf-8')
                
                # 计算行号
                start_line = content[:node.start_byte].count('\n') + 1
                end_line = content[:node.end_byte].count('\n') + 1
                
                # 获取类体
                class_body = content_bytes[node.start_byte:node.end_byte].decode('utf-8')
                
                result['classes'].append({
                    'name': class_name,
                    'start_line': start_line,
                    'end_line': end_line,
                    'body': class_body
                })
                
        except Exception as e:
            print(f"提取类信息失败: {e}")
    
    def _extract_import(self, node, content: str, result: Dict[str, Any]):
        """
        提取导入信息
        
        Args:
            node: 导入节点
            content: 文件内容
            result: 结果字典
        """
        try:
            import_text = content[node.start_byte:node.end_byte]
            start_line = content[:node.start_byte].count('\n') + 1
            
            result['imports'].append({
                'text': import_text,
                'line': start_line
            })
            
        except Exception as e:
            print(f"提取导入信息失败: {e}")
    
    def _extract_comment(self, node, content: str, result: Dict[str, Any]):
        """
        提取注释信息
        
        Args:
            node: 注释节点
            content: 文件内容
            result: 结果字典
        """
        try:
            comment_text = content[node.start_byte:node.end_byte]
            start_line = content[:node.start_byte].count('\n') + 1
            
            result['comments'].append({
                'text': comment_text,
                'line': start_line
            })
            
        except Exception as e:
            print(f"提取注释信息失败: {e}")
    
    def _extract_parameters(self, func_node, content: str) -> List[str]:
        """
        提取函数参数
        
        Args:
            func_node: 函数节点
            content: 文件内容
            
        Returns:
            参数列表
        """
        parameters = []
        try:
            params_node = func_node.child_by_field_name('parameters')
            if params_node:
                for child in params_node.children:
                    if child.type == 'identifier':
                        param_name = content[child.start_byte:child.end_byte]
                        parameters.append(param_name)
        except Exception as e:
            print(f"提取参数失败: {e}")
        
        return parameters
    
    def _extract_docstring(self, func_node, content: str) -> Optional[str]:
        """
        提取函数文档字符串
        
        Args:
            func_node: 函数节点
            content: 文件内容
            
        Returns:
            文档字符串
        """
        try:
            # 查找函数体中的第一个字符串字面量
            body_node = func_node.child_by_field_name('body')
            if body_node and body_node.children:
                first_stmt = body_node.children[0]
                if first_stmt.type == 'expression_statement':
                    expr = first_stmt.children[0]
                    if expr.type == 'string':
                        return content[expr.start_byte:expr.end_byte]
        except Exception as e:
            print(f"提取文档字符串失败: {e}")
        
        return None


if __name__ == "__main__":
    # 测试代码
    parser = TreeSitterParser()
    
    # 创建测试文件
    test_file = "test_example.py"
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write('''
def hello_world(name: str) -> str:
    """
    打招呼函数
    
    Args:
        name: 姓名
        
    Returns:
        问候语
    """
    return f"Hello, {name}!"

class Calculator:
    """简单计算器类"""
    
    def add(self, a: int, b: int) -> int:
        """加法运算"""
        return a + b
''')
    
    # 解析测试文件
    result = parser.parse_file(test_file)
    if result:
        print("解析结果:")
        print(f"文件: {result['file_path']}")
        print(f"语言: {result['language']}")
        print(f"函数数量: {len(result['functions'])}")
        print(f"类数量: {len(result['classes'])}")
        
        for func in result['functions']:
            print(f"  函数: {func['name']} (行 {func['start_line']}-{func['end_line']})")
        
        for cls in result['classes']:
            print(f"  类: {cls['name']} (行 {cls['start_line']}-{cls['end_line']})")
    
    # 清理测试文件
    os.remove(test_file)