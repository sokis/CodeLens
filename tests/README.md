# 代码搜索系统单元测试

本目录包含代码搜索系统的完整单元测试套件，按功能模块组织。

## 📁 目录结构

```
tests/
├── README.md              # 测试说明文档
├── conftest.py            # pytest配置和共享fixtures
├── pytest.ini            # pytest配置文件
├── run_tests.py           # 测试运行脚本
├── core/                  # 核心功能测试
│   └── test_semantic_search.py
├── database/              # 数据库模块测试
│   └── test_database.py
├── indexer/               # 索引器测试
│   └── test_indexer.py
├── parser/                # 树解析器测试
│   └── test_tree_parser.py
├── api/                   # API模块测试
│   └── test_api.py
└── mcp/                   # MCP服务器测试
    └── test_mcp_server.py
```

## 🧪 测试模块说明

### 1. 核心功能测试 (`core/test_semantic_search.py`)
- **测试对象**: `SemanticSearchEngine` 类
- **测试内容**:
  - 搜索引擎初始化
  - 语义搜索功能
  - 关键词管理
  - 缓存管理
  - 内部方法测试
  - 集成测试

### 2. 数据库模块测试 (`database/test_database.py`)
- **测试对象**: `CodeDatabase` 类
- **测试内容**:
  - 数据库连接和初始化
  - 文件、函数、类的增删改查
  - 导入和注释管理
  - 统计信息获取
  - 错误处理和事务回滚

### 3. 索引器测试 (`indexer/test_indexer.py`)
- **测试对象**: `CodeIndexer` 类
- **测试内容**:
  - 文件类型支持检查
  - 多语言代码索引
  - 目录遍历和索引
  - 编码问题处理
  - 并发索引测试

### 4. 树解析器测试 (`parser/test_tree_parser.py`)
- **测试对象**: `TreeParser` 类
- **测试内容**:
  - 语言检测
  - AST解析功能
  - 函数和类信息提取
  - 导入和注释解析
  - 复杂度计算

### 5. API模块测试 (`api/test_api.py`)
- **测试对象**: Web API接口
- **测试内容**:
  - 健康检查接口
  - 搜索接口
  - 统计信息接口
  - 关键词管理接口
  - CORS和错误处理

### 6. MCP服务器测试 (`mcp/test_mcp_server.py`)
- **测试对象**: MCP协议实现
- **测试内容**:
  - MCP服务器初始化
  - 协议处理器测试
  - 并发请求处理
  - 错误处理机制
  - 集成测试

## 🚀 运行测试

### 使用测试运行脚本（推荐）

```bash
# 检查测试环境
python tests/run_tests.py --check

# 运行所有测试
python tests/run_tests.py --all

# 运行单元测试
python tests/run_tests.py --unit

# 运行集成测试
python tests/run_tests.py --integration

# 运行特定模块测试
python tests/run_tests.py --module core
python tests/run_tests.py --module database
python tests/run_tests.py --module indexer

# 运行测试并生成覆盖率报告
python tests/run_tests.py --coverage

# 运行快速测试（排除慢速测试）
python tests/run_tests.py --quick

# 运行性能测试
python tests/run_tests.py --performance
```

### 直接使用pytest

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/core/test_semantic_search.py -v

# 运行特定测试类
pytest tests/database/test_database.py::TestCodeDatabase -v

# 运行特定测试方法
pytest tests/core/test_semantic_search.py::TestSemanticSearchEngine::test_initialization -v

# 运行带标记的测试
pytest tests/ -v -m unit
pytest tests/ -v -m integration
pytest tests/ -v -m "not slow"

# 生成覆盖率报告
pytest tests/ --cov=. --cov-report=html:tests/htmlcov --cov-report=term-missing
```

## 📊 测试标记

测试使用以下标记进行分类：

- `unit`: 单元测试
- `integration`: 集成测试
- `slow`: 慢速测试
- `api`: API测试
- `database`: 数据库测试
- `search`: 搜索功能测试
- `parser`: 解析器测试
- `indexer`: 索引器测试
- `mcp`: MCP服务器测试

## 🔧 测试配置

### pytest.ini
包含pytest的基本配置，如测试发现规则、输出格式、覆盖率设置等。

### conftest.py
包含共享的fixtures和测试配置：

- `test_data_dir`: 创建测试数据目录
- `temp_db`: 临时数据库
- `populated_db`: 填充测试数据的数据库
- `search_engine`: 搜索引擎实例
- `tree_parser`: 树解析器实例
- `code_indexer`: 代码索引器实例
- 示例代码fixtures

## 📈 覆盖率报告

运行覆盖率测试后，报告将生成在：
- HTML报告: `tests/htmlcov/index.html`
- XML报告: `coverage.xml`
- 终端报告: 直接显示在命令行

## 🐛 调试测试

### 运行单个测试并显示详细输出
```bash
pytest tests/core/test_semantic_search.py::TestSemanticSearchEngine::test_search_functionality -v -s
```

### 在测试失败时进入调试器
```bash
pytest tests/ --pdb
```

### 显示测试执行时间
```bash
pytest tests/ --durations=10
```

## 📝 编写新测试

### 测试文件命名规范
- 测试文件以 `test_` 开头
- 测试类以 `Test` 开头
- 测试方法以 `test_` 开头

### 使用fixtures
```python
def test_example(temp_db, sample_python_code):
    # 使用共享的fixtures
    assert temp_db is not None
    assert len(sample_python_code) > 0
```

### 异步测试
```python
@pytest.mark.asyncio
async def test_async_function():
    result = await some_async_function()
    assert result is not None
```

### 参数化测试
```python
@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("world", "WORLD"),
])
def test_uppercase(input, expected):
    assert input.upper() == expected
```

## 🔍 测试最佳实践

1. **独立性**: 每个测试应该独立运行，不依赖其他测试的结果
2. **可重复性**: 测试结果应该是可重复的
3. **清晰性**: 测试名称应该清楚地描述测试的内容
4. **完整性**: 测试应该覆盖正常情况、边界情况和异常情况
5. **性能**: 避免不必要的慢速操作，使用mock替代外部依赖

## 🚨 常见问题

### 1. 导入错误
确保项目根目录在Python路径中：
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
```

### 2. 数据库锁定
使用临时数据库并确保正确关闭：
```python
@pytest.fixture
def temp_db():
    # 创建临时数据库
    yield db
    db.close()  # 确保关闭
```

### 3. 异步测试问题
使用 `@pytest.mark.asyncio` 装饰器：
```python
@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result is not None
```

## 📞 支持

如果在运行测试时遇到问题，请检查：
1. Python版本是否兼容（推荐3.8+）
2. 所有依赖包是否已安装
3. 测试环境是否正确配置
4. 数据库文件权限是否正确