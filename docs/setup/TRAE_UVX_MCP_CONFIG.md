# TRAE AI 中使用 uvx 配置 MCP 服务器指南

## 概述

本指南详细介绍如何在 TRAE AI 中使用 `uvx` 工具配置和运行 intelligent-codelens MCP 服务器。uvx 是一个现代的 Python 包执行工具，可以直接从 PyPI 运行 Python 应用程序，无需本地安装。

## 什么是 uvx？

uvx 是 uv 工具链的一部分，专门用于执行 Python 应用程序：
- **无需本地安装**：直接从 PyPI 运行应用程序
- **自动依赖管理**：自动处理依赖关系和虚拟环境
- **版本控制**：可以指定特定版本运行
- **快速启动**：缓存机制确保快速重复执行

## 前置要求

1. **安装 uv 工具链**：
   ```bash
   # macOS
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # 或使用 Homebrew
   brew install uv
   ```

2. **验证安装**：
   ```bash
   uv --version
   uvx --version
   ```

## TRAE AI 配置步骤

### 方法 1：直接运行（推荐用于测试）

```bash
# 使用最新版本
uvx --from intelligent-codelens codelens-mcp --config config/mcp_config.yaml

# 使用特定版本（推荐 1.0.6 或更高版本）
uvx --from intelligent-codelens==1.0.6 codelens-mcp --config config/mcp_config.yaml
```

### 方法 2：在 TRAE AI 中配置 MCP

1. **打开 TRAE AI 设置**
2. **导航到 MCP 配置**
3. **添加新的 MCP 服务器配置**：

```json
{
  "mcpServers": {
    "intelligent-codelens": {
      "command": "uvx",
      "args": [
        "--from", 
        "intelligent-codelens==1.0.6",
        "codelens-mcp",
        "--config",
        "/path/to/your/config/mcp_config.yaml"
      ],
      "env": {
        "PYTHONPATH": "/path/to/your/project"
      }
    }
  }
}
```

### 方法 3：使用配置文件

创建 `mcp.json` 配置文件：

```json
{
  "mcpServers": {
    "intelligent-codelens": {
      "command": "uvx",
      "args": [
        "--from",
        "intelligent-codelens==1.0.6", 
        "codelens-mcp",
        "--config",
        "config/mcp_config.yaml"
      ],
      "cwd": "/Users/your-username/your-project-path",
      "env": {
        "PYTHONPATH": "/Users/your-username/your-project-path"
      }
    }
  }
}
```

## 验证配置

### 1. 测试命令行运行

```bash
# 测试帮助信息
uvx --from intelligent-codelens==1.0.6 codelens-mcp --help

# 测试配置文件加载
uvx --from intelligent-codelens==1.0.6 codelens-mcp --config config/mcp_config.yaml
```

### 2. 检查版本信息

```bash
# 查看可用版本
python -m pip index versions intelligent-codelens

# 验证最新版本
uvx --from intelligent-codelens codelens-mcp --version
```

## 可用工具

MCP 服务器提供以下工具：

- **search_code**: 智能代码搜索
- **analyze_code**: 代码分析和理解
- **get_file_structure**: 获取项目结构
- **semantic_search**: 语义搜索功能

## 使用 uvx 的优势

1. **无需本地安装**：不会污染系统 Python 环境
2. **版本隔离**：每次运行使用独立的虚拟环境
3. **自动更新**：可以轻松切换到不同版本
4. **快速部署**：适合 CI/CD 和容器化环境
5. **依赖管理**：自动处理复杂的依赖关系

## 高级配置

### 指定 Python 版本

```bash
uvx --python 3.11 --from intelligent-codelens==1.0.6 codelens-mcp
```

### 使用环境变量

```bash
export CODELENS_CONFIG_PATH="/path/to/config"
uvx --from intelligent-codelens==1.0.6 codelens-mcp --config $CODELENS_CONFIG_PATH/mcp_config.yaml
```

### 版本固定

为了确保稳定性，建议在生产环境中固定版本：

```json
{
  "command": "uvx",
  "args": [
    "--from", 
    "intelligent-codelens==1.0.6",
    "codelens-mcp"
  ]
}
```

## 故障排除

### 常见问题

1. **NumPy 兼容性问题**：
   - 确保使用版本 1.0.6 或更高版本
   - 该版本已修复 NumPy 2.x 兼容性问题

2. **配置文件未找到**：
   ```bash
   # 检查配置文件路径
   ls -la config/mcp_config.yaml
   
   # 使用绝对路径
   uvx --from intelligent-codelens==1.0.6 codelens-mcp --config /absolute/path/to/config/mcp_config.yaml
   ```

3. **依赖安装缓慢**：
   ```bash
   # 清理缓存
   uv cache clean
   
   # 重新运行
   uvx --from intelligent-codelens==1.0.6 codelens-mcp
   ```

4. **权限问题**：
   ```bash
   # 检查 uv 缓存目录权限
   ls -la ~/.cache/uv/
   
   # 如有必要，重置权限
   chmod -R 755 ~/.cache/uv/
   ```

### 调试模式

启用详细日志输出：

```bash
# 使用详细模式
uvx --verbose --from intelligent-codelens==1.0.6 codelens-mcp --config config/mcp_config.yaml

# 或设置环境变量
export UV_VERBOSE=1
uvx --from intelligent-codelens==1.0.6 codelens-mcp
```

## 性能优化

### 缓存优化

```bash
# 预热缓存
uvx --from intelligent-codelens==1.0.6 codelens-mcp --help

# 检查缓存状态
uv cache info
```

### 网络优化

```bash
# 使用国内镜像（如果需要）
export UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple/
uvx --from intelligent-codelens==1.0.6 codelens-mcp
```

## 最佳实践

1. **版本管理**：
   - 在生产环境中始终指定具体版本
   - 定期更新到最新稳定版本
   - 测试新版本后再部署

2. **配置管理**：
   - 使用绝对路径指定配置文件
   - 将配置文件纳入版本控制
   - 为不同环境准备不同配置

3. **监控和日志**：
   - 启用适当的日志级别
   - 监控服务器启动时间
   - 定期检查依赖更新

4. **安全考虑**：
   - 定期更新依赖包
   - 使用最新版本的 uv 工具
   - 避免在配置中硬编码敏感信息

## 版本历史

- **1.0.6**: 修复 NumPy 2.x 兼容性问题，推荐版本
- **1.0.5**: 添加 jieba 依赖支持
- **1.0.4**: 改进错误处理
- **1.0.3**: 性能优化

## 相关文档

- [TRAE MCP 配置指南](TRAE_MCP_CONFIG.md)
- [AI 编辑器集成指南](../AI_EDITOR_INTEGRATION.md)
- [MCP 设置指南](../MCP_SETUP_GUIDE.md)
- [用户指南](../USER_GUIDE.md)

## 支持

如遇问题，请：
1. 检查版本是否为最新（1.0.6+）
2. 查看故障排除部分
3. 提交 Issue 到项目仓库