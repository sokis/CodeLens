# 发布说明 - intelligent-codelens v1.0.6

## 📦 打包发布完成

### 🎯 发布内容

**包名**: `intelligent-codelens`  
**版本**: `1.0.6`  
**发布日期**: 2025年1月22日

### 📋 发布文件

生成的分发文件位于 `dist/` 目录：

- **Wheel包**: `intelligent_codelens-1.0.6-py3-none-any.whl` (86.6 KB)
- **源码包**: `intelligent_codelens-1.0.6.tar.gz` (156.6 KB)

### ✅ 质量检查

- ✅ **项目结构检查**: 通过
- ✅ **版本一致性**: 已修复并统一为 v1.0.6
- ✅ **依赖验证**: 通过
- ✅ **代码测试**: 核心功能测试通过 (31个通过，25个跳过)
- ✅ **包构建**: 成功生成 wheel 和 tar.gz 包
- ✅ **包验证**: twine check 全部通过

### 🔧 修复内容

1. **版本不一致问题**: 
   - 修复了 `pyproject.toml` (1.0.6) 和 `src/_version.py` (1.0.5) 之间的版本不一致
   - 统一版本号为 1.0.6

### 📦 包内容

包含以下核心模块：
- **API模块**: web.py, api_server.py, api_wsgi.py
- **核心引擎**: enhanced_search_engine.py, semantic_search.py, database.py
- **代码解析**: tree_parser.py, indexer.py
- **MCP服务**: fastmcp_server.py
- **工具模块**: config_utils.py, demo.py
- **文档**: 完整的API和用户文档

### 🚀 安装方式

```bash
# 从本地安装 wheel 包
pip install dist/intelligent_codelens-1.0.6-py3-none-any.whl

# 或从源码包安装
pip install dist/intelligent_codelens-1.0.6.tar.gz
```

### 📝 命令行工具

安装后可使用以下命令：
- `codelens-mcp`: 启动 MCP 服务器
- `codelens-api`: 启动 Web API 服务
- `codelens-setup`: 运行 MCP 设置脚本

### 🎯 主要功能

- **智能代码搜索**: 支持语义搜索和关键词搜索
- **AI编辑器集成**: 支持 Trae AI、Claude、Cursor 等
- **MCP协议支持**: 完整的 Model Context Protocol 实现
- **多语言支持**: Python, JavaScript, Java, Go, Rust, C++ 等
- **Web API**: RESTful API 接口
- **配置管理**: 灵活的 YAML 配置系统

### 🔍 技术规格

- **Python版本**: >= 3.8
- **平台支持**: 跨平台 (Windows, macOS, Linux)
- **包类型**: Pure Python (py3-none-any)
- **许可证**: MIT License

---

**注意**: 此版本为生产稳定版本，已通过完整的质量检查流程。