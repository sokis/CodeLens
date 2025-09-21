from tree_parser import TreeSitterParser
import tree_sitter

def debug_node(node, content, depth=0):
    """递归打印节点信息"""
    indent = "  " * depth
    node_text = content[node.start_byte:node.end_byte]
    node_text_clean = node_text[:50].replace('\n', '\\n')
    print(f"{indent}{node.type}: '{node_text_clean}'")
    
    if node.type == 'class_definition':
        print(f"{indent}  -> 类定义节点")
        name_node = node.child_by_field_name('name')
        if name_node:
            name_text = content[name_node.start_byte:name_node.end_byte]
            print(f"{indent}  -> 类名节点: '{name_text}'")
    
    if node.type == 'function_definition':
        print(f"{indent}  -> 函数定义节点")
        name_node = node.child_by_field_name('name')
        if name_node:
            name_text = content[name_node.start_byte:name_node.end_byte]
            print(f"{indent}  -> 函数名节点: '{name_text}'")
    
    if depth < 3:  # 限制深度
        for child in node.children:
            debug_node(child, content, depth + 1)

# 测试解析
parser = TreeSitterParser()
with open('examples/demo_repo/user_auth.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 获取语言解析器
language = parser.languages.get('python')
if language:
    ts_parser = tree_sitter.Parser()
    ts_parser.set_language(language)
    tree = ts_parser.parse(bytes(content, 'utf8'))
    
    print("=== 调试TreeSitter节点结构 ===")
    debug_node(tree.root_node, content)