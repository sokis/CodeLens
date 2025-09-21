#!/usr/bin/env python3
"""
文件依赖关系分析脚本
分析项目中文件间的引用关系，识别无引用的文件
"""

import os
import re
import ast
import json
from typing import Dict, Set, List, Tuple
from pathlib import Path

class DependencyAnalyzer:
    """
    依赖关系分析器
    """
    
    def __init__(self, root_dir: str):
        """
        初始化分析器
        
        Args:
            root_dir: 项目根目录
        """
        self.root_dir = Path(root_dir)
        self.python_files = []
        self.dependencies = {}  # 文件 -> 依赖的文件列表
        self.referenced_by = {}  # 文件 -> 被哪些文件引用
        self.all_files = set()
        
    def scan_files(self) -> None:
        """
        扫描所有Python文件
        """
        print("🔍 扫描Python文件...")
        
        # 扫描根目录下的Python文件
        for file_path in self.root_dir.glob("*.py"):
            if file_path.is_file():
                self.python_files.append(file_path)
                self.all_files.add(file_path.name)
        
        # 扫描子目录中的Python文件
        for file_path in self.root_dir.rglob("*.py"):
            if file_path.is_file() and file_path not in self.python_files:
                self.python_files.append(file_path)
                # 使用相对路径
                rel_path = file_path.relative_to(self.root_dir)
                self.all_files.add(str(rel_path))
        
        print(f"  找到 {len(self.python_files)} 个Python文件")
    
    def analyze_imports(self, file_path: Path) -> Set[str]:
        """
        分析文件的导入语句
        
        Args:
            file_path: 文件路径
            
        Returns:
            依赖的文件集合
        """
        dependencies = set()
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析AST
            try:
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            module_name = alias.name
                            # 检查是否是本地模块
                            local_file = self._resolve_local_import(module_name)
                            if local_file:
                                dependencies.add(local_file)
                    
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            module_name = node.module
                            # 检查是否是本地模块
                            local_file = self._resolve_local_import(module_name)
                            if local_file:
                                dependencies.add(local_file)
            
            except SyntaxError:
                # 如果AST解析失败，使用正则表达式
                dependencies.update(self._analyze_imports_regex(content))
        
        except Exception as e:
            print(f"  ⚠️  分析 {file_path.name} 时出错: {e}")
        
        return dependencies
    
    def _analyze_imports_regex(self, content: str) -> Set[str]:
        """
        使用正则表达式分析导入语句（备用方法）
        
        Args:
            content: 文件内容
            
        Returns:
            依赖的文件集合
        """
        dependencies = set()
        
        # 匹配 import 语句
        import_patterns = [
            r'^import\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'^from\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+import',
        ]
        
        for line in content.split('\n'):
            line = line.strip()
            for pattern in import_patterns:
                match = re.match(pattern, line)
                if match:
                    module_name = match.group(1)
                    local_file = self._resolve_local_import(module_name)
                    if local_file:
                        dependencies.add(local_file)
        
        return dependencies
    
    def _resolve_local_import(self, module_name: str) -> str:
        """
        解析本地导入，检查是否对应本地文件
        
        Args:
            module_name: 模块名
            
        Returns:
            本地文件名（如果存在）
        """
        # 检查根目录下的文件
        py_file = f"{module_name}.py"
        if py_file in self.all_files:
            return py_file
        
        # 检查子目录中的文件
        for file_str in self.all_files:
            if file_str.endswith(f"/{module_name}.py") or file_str.endswith(f"\\{module_name}.py"):
                return file_str
        
        return None
    
    def analyze_all_dependencies(self) -> None:
        """
        分析所有文件的依赖关系
        """
        print("\n📊 分析文件依赖关系...")
        
        for file_path in self.python_files:
            file_key = file_path.name if file_path.parent == self.root_dir else str(file_path.relative_to(self.root_dir))
            
            dependencies = self.analyze_imports(file_path)
            self.dependencies[file_key] = list(dependencies)
            
            # 建立反向引用关系
            for dep in dependencies:
                if dep not in self.referenced_by:
                    self.referenced_by[dep] = []
                self.referenced_by[dep].append(file_key)
        
        print(f"  分析完成，共 {len(self.dependencies)} 个文件")
    
    def find_unreferenced_files(self) -> List[str]:
        """
        查找无引用的文件
        
        Returns:
            无引用的文件列表
        """
        print("\n🔍 查找无引用文件...")
        
        # 获取根目录下的所有Python文件
        root_files = []
        for file_path in self.python_files:
            if file_path.parent == self.root_dir:
                root_files.append(file_path.name)
        
        # 查找无引用的文件
        unreferenced = []
        
        for file_name in root_files:
            # 检查是否被其他文件引用
            if file_name not in self.referenced_by or len(self.referenced_by[file_name]) == 0:
                # 检查是否是入口文件（包含 if __name__ == "__main__"）
                file_path = self.root_dir / file_name
                if not self._is_entry_file(file_path):
                    # 检查是否是重要的配置或服务文件
                    if not self._is_important_file(file_name):
                        unreferenced.append(file_name)
        
        return unreferenced
    
    def _is_entry_file(self, file_path: Path) -> bool:
        """
        检查是否是入口文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否是入口文件
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否包含 if __name__ == "__main__"
            if 'if __name__ == "__main__"' in content:
                return True
            
            # 检查是否是可执行文件
            if file_path.stat().st_mode & 0o111:  # 检查执行权限
                return True
        
        except Exception:
            pass
        
        return False
    
    def _is_important_file(self, file_name: str) -> bool:
        """
        检查是否是重要文件（不应移动的文件）
        
        Args:
            file_name: 文件名
            
        Returns:
            是否是重要文件
        """
        important_patterns = [
            'setup.py',
            'config',
            'server',
            'main',
            'app',
            'wsgi',
            'database',
            'indexer',
            'semantic_search',
            'enhanced_search_engine',
            'tree_parser',
            'web'
        ]
        
        file_lower = file_name.lower()
        for pattern in important_patterns:
            if pattern in file_lower:
                return True
        
        return False
    
    def generate_report(self) -> Dict:
        """
        生成分析报告
        
        Returns:
            分析报告
        """
        unreferenced = self.find_unreferenced_files()
        
        # 统计信息
        total_files = len([f for f in self.python_files if f.parent == self.root_dir])
        referenced_files = total_files - len(unreferenced)
        
        report = {
            'summary': {
                'total_files': total_files,
                'referenced_files': referenced_files,
                'unreferenced_files': len(unreferenced),
                'unreferenced_percentage': len(unreferenced) / total_files * 100 if total_files > 0 else 0
            },
            'unreferenced_files': unreferenced,
            'dependencies': self.dependencies,
            'referenced_by': self.referenced_by
        }
        
        return report
    
    def print_report(self, report: Dict) -> None:
        """
        打印分析报告
        
        Args:
            report: 分析报告
        """
        print(f"\n📋 依赖关系分析报告")
        print("=" * 50)
        
        summary = report['summary']
        print(f"📊 统计信息:")
        print(f"  总文件数: {summary['total_files']}")
        print(f"  被引用文件: {summary['referenced_files']}")
        print(f"  无引用文件: {summary['unreferenced_files']}")
        print(f"  无引用比例: {summary['unreferenced_percentage']:.1f}%")
        
        if report['unreferenced_files']:
            print(f"\n🗂️  无引用文件列表:")
            for i, file_name in enumerate(report['unreferenced_files'], 1):
                print(f"  {i}. {file_name}")
        else:
            print(f"\n✅ 所有文件都有引用关系")
        
        print(f"\n🔗 主要依赖关系:")
        for file_name, deps in report['dependencies'].items():
            if deps and '/' not in file_name:  # 只显示根目录文件
                print(f"  {file_name} -> {', '.join(deps[:3])}" + ("..." if len(deps) > 3 else ""))

def main():
    """
    主函数
    """
    print("🔍 文件依赖关系分析")
    print("时间:", __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    # 创建分析器
    analyzer = DependencyAnalyzer('.')
    
    # 扫描文件
    analyzer.scan_files()
    
    # 分析依赖关系
    analyzer.analyze_all_dependencies()
    
    # 生成报告
    report = analyzer.generate_report()
    
    # 打印报告
    analyzer.print_report(report)
    
    # 保存报告
    with open('dependency_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 详细报告已保存到 dependency_analysis.json")
    
    return report

if __name__ == "__main__":
    main()