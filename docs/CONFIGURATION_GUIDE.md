# 配置指南

## 概述

本文档说明了 fastmcp_server.py 和 web.py 两个模块的统一配置方案，确保配置的一致性和功能的匹配。

## 配置文件结构

### 统一配置文件路径
- 默认配置文件：`.codelens/config.yml`
- 两个模块使用相同的配置文件和配置结构

### 核心配置项

```yaml
# 服务器配置
server:
  ai_optimized: true
  name: "AI编辑器专用代码搜索服务器"
  version: "2.0.0"

# 数据库配置
database:
  file: ".codelens/search.db"  # 统一使用 file 字段
  timeout: 30

# 搜索配置
search:
  max_results: 20
  default_limit: 15

# 仓库配置
repository:
  path: "."
  search_directories:
    - "src"
    - "lib"

# Web服务配置（统一结构）
web:
  service:
    enabled: false
    host: "localhost"
    port: 5000
    debug: false

# AI编辑器优化配置
ai_editor:
  response_timeout: 15
  max_context_lines: 50
  include_docstrings: true
  include_comments: true
  syntax_highlighting: true
  code_structure_analysis: true
  auto_completion_hints: true

# 性能配置
performance:
  parallel_processing: true
  memory_optimization: true
  index_preloading: true
```

## 模块功能对比

### fastmcp_server.py
**主要功能：**
- MCP (Model Context Protocol) 服务器
- 提供 4 个 MCP 工具：
  - `search_code`: 代码搜索
  - `get_file_content`: 获取文件内容
  - `get_function_details`: 获取函数详情
  - `get_database_stats`: 获取数据库统计
- AI编辑器优化的搜索引擎
- 可选的Web服务启动功能

**配置使用：**
- 使用 `load_ai_editor_config()` 加载配置
- 使用 `get_database_path()` 获取数据库路径
- Web服务配置：`config['web']['service']`

### web.py
**主要功能：**
- Flask Web界面和API
- 提供搜索API端点
- 代码片段展示和语法高亮
- 跨域请求支持 (CORS)
- 安全路径检查

**配置使用：**
- 使用相同的 `load_ai_editor_config()` 函数
- 使用相同的 `get_database_path()` 函数
- Web服务配置：`config['web']['service']`

## 配置一致性保证

### 1. 统一的配置工具模块
- 位置：`src/utils/config_utils.py`
- 提供统一的配置加载和路径解析函数
- 两个模块都使用相同的配置工具

### 2. 数据库路径一致性
```python
# 统一的数据库路径获取
from utils.config_utils import get_database_path

db_path = get_database_path(config)
```

### 3. Web服务配置一致性
```python
# 统一的Web服务配置结构
web_config = config.get('web', {}).get('service', {})
host = web_config.get('host', 'localhost')
port = web_config.get('port', 5000)
debug = web_config.get('debug', False)
```

## 配置验证

### 自动验证
配置文件加载时会自动验证：
- 必需配置项的存在性
- 配置值的有效性
- 路径的可访问性

### 手动验证
```python
from utils.config_utils import validate_config

config = load_ai_editor_config()
is_valid = validate_config(config)
```

## 配置迁移

### 从旧版本迁移
系统支持以下旧配置格式的自动迁移：

1. **数据库配置**
   ```yaml
   # 旧格式
   db_file: ".codelens/search.db"
   database:
     path: ".codelens/search.db"
   
   # 新格式（推荐）
   database:
     file: ".codelens/search.db"
   ```

2. **Web服务配置**
   ```yaml
   # 旧格式
   web_service:
     enabled: true
     host: "localhost"
   
   # 新格式（推荐）
   web:
     service:
       enabled: true
       host: "localhost"
   ```

## 故障排除

### 常见配置问题

1. **配置文件不存在**
   - 系统会自动创建默认配置文件
   - 检查 `.codelens/config.yml` 是否存在

2. **配置格式错误**
   - 检查YAML语法是否正确
   - 使用配置模板重新生成

3. **路径配置错误**
   - 确保数据库路径可写
   - 确保搜索目录存在

4. **Web服务启动失败**
   - 检查端口是否被占用
   - 确认Web服务已启用：`web.service.enabled: true`

### 调试命令

```bash
# 测试配置文件
python src/mcp/fastmcp_server.py --test --config .codelens/config.yml

# 启动Web服务（调试模式）
python src/api/web.py --config .codelens/config.yml --debug

# 验证配置
python -c "
from src.utils.config_utils import load_ai_editor_config, validate_config
config = load_ai_editor_config()
print('配置有效:', validate_config(config))
"
```

## 最佳实践

1. **使用统一配置文件**
   - 所有模块使用相同的 `.codelens/config.yml`
   - 避免创建多个配置文件

2. **配置版本控制**
   - 将配置文件模板加入版本控制
   - 实际配置文件添加到 `.gitignore`

3. **环境特定配置**
   - 开发环境：启用调试模式
   - 生产环境：禁用调试，优化性能

4. **定期验证配置**
   - 升级后验证配置兼容性
   - 使用配置验证工具检查

## 配置模板

可以使用以下命令生成配置模板：

```python
from src.utils.config_utils import get_config_template

template = get_config_template()
with open('.codelens/config.yml', 'w') as f:
    f.write(template)
```