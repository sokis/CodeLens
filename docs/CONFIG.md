# 代码搜索系统配置文档

## 概述

本文档说明了代码搜索系统当前版本实际支持的配置选项和使用方法。

> **注意**: 本文档只包含当前版本实际使用的配置项。config.yaml 中可能包含更多配置项，但它们可能是为未来版本预留的，当前版本不会使用。

## 核心配置项

### 数据库配置

```yaml
database:
  # 数据库文件路径（必需）
  file: ".codelens/search.db"
  path: ".codelens/search.db"  # 兼容旧版本，与 file 等效
  
  # 连接超时（可选，默认30秒）
  timeout: 30
```

### 仓库配置

```yaml
repository:
  # 仓库根路径（必需）
  path: "."
  
  # 搜索目录列表（可选）
  search_directories:
    - "src"
    - "lib"
    - "docs"
```

### 支持的编程语言

```yaml
# 支持的编程语言列表
languages:
  - "python"
  - "javascript" 
  - "typescript"
  - "java"
  - "cpp"
  - "c"
  - "go"
  - "rust"
  - "php"
  - "ruby"
  - "swift"
  - "kotlin"
  - "scala"
```

### 索引器配置

```yaml
indexing:
  # 批处理大小（可选，默认100）
  batch_size: 100
  
  # 最大文件大小（可选，默认1MB）
  max_file_size: 1048576
  
  # 排除目录（可选）
  exclude_dirs:
    - "__pycache__"
    - "node_modules"
    - ".git"
    - "dist"
    - "build"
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
| file | string | ".codelens/search.db" | 数据库文件路径 |
| path | string | ".codelens/search.db" | 数据库文件路径（兼容旧版本） |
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
  file: ".codelens/search.db"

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
  file: ".codelens/search.db"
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