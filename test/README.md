# 测试文件目录

本目录包含项目的所有测试文件和测试相关资源。

## 文件说明

### 测试脚本
- `test_basic.py` - 基础功能测试
- `test_comprehensive.py` - 综合功能测试
- `test_database.py` - 数据库功能测试
- `test_integration.py` - 集成测试
- `test_performance.py` - 性能测试
- `test_semantic_search.py` - 语义搜索测试
- `test_web.py` - Web接口测试

### 测试工具
- `add_test_data.py` - 添加测试数据的工具脚本

### 测试报告
- `test_stats.html` - 测试统计报告（HTML格式）
- `test_summary.md` - 测试总结报告（Markdown格式）

## 运行测试

在项目根目录下运行：

```bash
# 运行所有测试
python -m pytest test/

# 运行特定测试文件
python test/test_basic.py

# 运行性能测试
python test/test_performance.py
```

## 注意事项

- 运行测试前请确保已安装所有依赖：`pip install -r requirements.txt`
- 某些测试可能需要数据库文件，请先运行 `add_test_data.py` 初始化测试数据
- 性能测试可能需要较长时间，请耐心等待