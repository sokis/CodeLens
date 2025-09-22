# 代码搜索系统配置文档

## 概述

本文档说明了代码搜索系统当前版本实际支持的配置选项和使用方法。

> **注意**: 本文档只包含当前版本实际使用的配置项。config.yaml 中可能包含更多配置项，但它们可能是为未来版本预留的，当前版本不会使用。

## 核心配置项

### 数据库配置

# 配置文件说明

本文档详细说明了 AI 编辑器代码搜索系统的配置选项。

## 基本配置结构

```yaml
# 运行时目录配置
paths:
  runtime_dir: ".codelens"  # 运行时数据根目录，可自定义

# 数据库配置
database:
  # 数据库文件路径（必需）
  file: "search.db"
  path: "search.db"  # 兼容旧版本，与 file 等效
  
  # 连接超时（可选，默认30秒）
  timeout: 30

# 仓库配置
repository:
  # 仓库根目录（必需）
  path: "."
  
  # 包含的文件模式（可选）
  include_patterns:
    - "*.py"
    - "*.js"
    - "*.ts"
    - "*.java"
    - "*.cpp"
    - "*.c"
    - "*.h"
    - "*.go"
    - "*.rs"
    - "*.php"
    - "*.rb"
    - "*.swift"
    - "*.kt"
    - "*.scala"
    - "*.cs"
    - "*.vb"
    - "*.sql"
    - "*.html"
    - "*.css"
    - "*.scss"
    - "*.less"
    - "*.vue"
    - "*.jsx"
    - "*.tsx"
    - "*.md"
    - "*.yml"
    - "*.yaml"
    - "*.json"
    - "*.xml"
    - "*.toml"
    - "*.ini"
    - "*.cfg"
    - "*.conf"
    - "*.sh"
    - "*.bat"
    - "*.ps1"
    - "*.dockerfile"
    - "Dockerfile"
    - "Makefile"
    - "*.mk"
    - "*.cmake"
    - "CMakeLists.txt"
  
  # 排除的文件模式（可选）
  exclude_patterns:
    - "*.pyc"
    - "*.pyo"
    - "*.pyd"
    - "__pycache__/*"
    - "*.so"
    - "*.dylib"
    - "*.dll"
    - "*.exe"
    - "*.o"
    - "*.obj"
    - "*.class"
    - "*.jar"
    - "*.war"
    - "*.ear"
    - "node_modules/*"
    - ".git/*"
    - ".svn/*"
    - ".hg/*"
    - ".bzr/*"
    - "*.log"
    - "*.tmp"
    - "*.temp"
    - "*.cache"
    - "*.bak"
    - "*.swp"
    - "*.swo"
    - "*~"

# 搜索配置
search:
  # 最大搜索结果数（可选，默认10）
  max_results: 10
  
  # 搜索超时时间（可选，默认30秒）
  timeout: 30

# 日志配置
logging:
  # 日志级别（可选，默认INFO）
  level: "INFO"
  
  # 日志文件路径（可选）
  file: "{runtime_dir}/logs/app.log"
```

## 配置参数详解

### 运行时目录配置 (paths)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| runtime_dir | string | ".codelens" | 运行时数据根目录，所有运行时文件将存储在此目录下 |

### 数据库配置 (database)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| file | string | "search.db" | 数据库文件路径 |
| path | string | "search.db" | 数据库文件路径（兼容旧版本） |
| timeout | int | 30 | 数据库连接超时时间（秒） |

### 仓库配置 (repository)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| path | string | "." | 仓库根目录路径 |
| include_patterns | list | 见上方示例 | 包含的文件模式列表 |
| exclude_patterns | list | 见上方示例 | 排除的文件模式列表 |

### 搜索配置 (search)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| max_results | int | 10 | 最大搜索结果数 |
| timeout | int | 30 | 搜索超时时间（秒） |

### 日志配置 (logging)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| level | string | "INFO" | 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL） |
| file | string | "{runtime_dir}/logs/app.log" | 日志文件路径 |

## 配置示例

### 最小配置
```yaml
# 最小配置
database:
  file: "search.db"

repository:
  path: "."
```

### 完整配置示例
```yaml
# 完整配置示例
database:
  file: "search.db"
  timeout: 30

repository:
  path: "."
  include_patterns:
    - "*.py"
    - "*.js"
    - "*.ts"
  exclude_patterns:
    - "node_modules/*"
    - ".git/*"

search:
  max_results: 20
  timeout: 60

logging:
  level: "DEBUG"
  file: "{runtime_dir}/logs/debug.log"
```

## 路径模板变量

配置文件支持以下模板变量：

- `{runtime_dir}`: 运行时数据根目录，对应 `paths.runtime_dir` 配置项

使用模板变量可以让配置更加灵活，便于在不同环境中部署。

## 注意事项

1. **路径配置**: 所有路径都支持相对路径和绝对路径
2. **模板变量**: 路径配置支持 `{runtime_dir}` 模板变量
3. **向后兼容**: 支持旧版本的 `path` 字段配置
4. **文件模式**: 支持 glob 模式匹配
5. **运行时目录**: 默认为 `.codelens`，可通过 `paths.runtime_dir` 自定义

## 环境变量支持

配置文件支持环境变量替换，格式为 `${VAR_NAME:default_value}`：

```yaml
database:
  file: "${DB_FILE:-search.db}"

repository:
  path: "${REPO_PATH:-.}"
```

### 搜索配置

```yaml
search:
  # 最大搜索结果数（可选，默认10）
  max_results: 50
```

## 配置参数详解

### 数据库配置 (database)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| file | string | "search.db" | 数据库文件路径 |
| path | string | "search.db" | 数据库文件路径（兼容旧版本） |
| timeout | int | 30 | 数据库连接超时时间（秒） |

### 仓库配置 (repository)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| path | string | "." | 仓库根路径 |
| search_directories | list | [] | 搜索目录列表 |

### 索引器配置 (indexing)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| batch_size | int | 100 | 批处理大小 |
| max_file_size | int | 1048576 | 最大文件大小（字节） |
| exclude_dirs | list | [] | 排除目录列表 |

### 搜索配置 (search)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| max_results | int | 10 | 最大搜索结果数量 |

## 配置示例

### 基础配置示例

```yaml
# 最小配置
database:
  file: "search.db"

repository:
  path: "."

languages:
  - "python"
  - "javascript"
```

### 完整配置示例

```yaml
# 完整配置示例
database:
  file: "search.db"
  timeout: 30

repository:
  path: "."
  search_directories:
    - "src"
    - "lib"
    - "docs"

languages:
  - "python"
  - "javascript"
  - "typescript"
  - "java"
  - "cpp"
  - "go"

indexing:
  batch_size: 100
  max_file_size: 1048576
  exclude_dirs:
    - "__pycache__"
    - "node_modules"
    - ".git"
    - "dist"
    - "build"

search:
  max_results: 50
```

## 注意事项

1. **配置文件位置**: 配置文件应放置在项目根目录的 `config/config.yaml`
2. **路径格式**: 所有路径都支持相对路径和绝对路径
3. **语言支持**: 只有在 `languages` 列表中的语言才会被索引
4. **性能考虑**: 
   - 增大 `batch_size` 可以提高索引速度，但会占用更多内存
   - 设置合理的 `max_file_size` 可以避免索引过大的文件
   - 使用 `exclude_dirs` 排除不需要的目录可以提高性能

## 故障排除

### 常见问题

1. **数据库文件无法创建**
   - 检查 `database.file` 路径是否有写权限
   - 确保父目录存在

2. **搜索结果为空**
   - 检查 `repository.path` 是否正确
   - 确认 `languages` 配置包含项目使用的语言
   - 检查 `exclude_dirs` 是否误排除了重要目录

3. **索引速度慢**
   - 增加 `indexing.batch_size`
   - 减小 `indexing.max_file_size`
   - 添加更多目录到 `exclude_dirs`