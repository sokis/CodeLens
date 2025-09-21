# 配置文件说明

本项目采用简化的配置文件结构，所有配置都集中在几个核心文件中。

## 配置文件结构

```
config/
├── README.md           # 配置说明文档
├── config.yaml         # 主配置文件（包含所有核心配置）
├── development.yaml    # 开发环境配置
└── production.yaml     # 生产环境配置
```

## 配置文件说明

### 基础配置 (config.yaml)
包含所有服务共用的基础设置：
- 项目基本信息
- 数据库配置
- 日志配置
- 缓存配置
- 性能配置
- 安全配置

### 服务配置 (services/)

#### MCP服务配置 (services/mcp.yaml)
专为AI编辑器的MCP协议服务优化：
- MCP服务器设置
- 工具配置
- AI编辑器优化
- 上下文感知搜索

#### API服务配置 (services/api.yaml)
用于Web API和HTTP服务：
- HTTP服务器设置
- API端点配置
- 认证配置
- 中间件配置

#### 命令行工具配置 (services/cli.yaml)
用于命令行界面和脚本工具：
- CLI界面设置
- 命令配置
- 交互模式配置
- 开发工具集成

### 搜索引擎配置 (search/)

#### 搜索引擎核心配置 (search/engine.yaml)
包含搜索引擎的核心参数和算法配置：
- 搜索引擎设置
- 索引配置
- 搜索算法配置
- 查询处理配置

#### 搜索权重配置 (search/weights.yaml)
定义各种搜索因子的权重和评分规则：
- 基础权重配置
- 高级权重配置
- 特殊匹配权重
- 语言权重配置

#### 搜索策略配置 (search/strategies.yaml)
定义各种搜索策略和算法选择：
- 搜索策略配置
- 策略选择器配置
- 策略评估配置
- 策略缓存配置

### 数据配置 (data/)

#### 关键词配置 (data/keywords.yaml)
定义搜索关键词和权重：
- 高优先级关键词
- 中等优先级关键词
- 低优先级关键词
- 特殊关键词

#### 术语映射配置 (data/mappings.yaml)
定义同义词、缩写和术语转换规则：
- 编程语言同义词
- 框架和库映射
- 技术概念映射
- 缩写映射

### 环境配置 (environments/)

#### 开发环境配置 (environments/development.yaml)
用于本地开发和调试：
- 开发服务器配置
- 调试配置
- 开发工具配置
- 测试配置

#### 生产环境配置 (environments/production.yaml)
用于生产部署和正式环境：
- 生产服务器配置
- 监控配置
- 备份配置
- 安全配置

## 配置继承机制

新的配置系统支持配置继承，通过 `extends` 字段可以继承其他配置文件：

```yaml
# 继承基础配置
extends: "../config.yaml"

# 覆盖或添加特定配置
specific_config:
  key: value
```

### 配置加载顺序
1. 基础配置 (config.yaml)
2. 服务特定配置 (services/*.yaml)
3. 环境配置 (environments/*.yaml)
4. 用户自定义配置（如果存在）

## 使用方法

### 1. MCP服务
```bash
# 使用MCP服务配置
python -m src.mcp.mcp_server --config config.yaml
```

### 2. Web API服务
```bash
# 使用API服务配置
python -m src.api.server --config config.yaml
```

### 3. 命令行工具
```bash
# 使用CLI配置
python -m src.cli.main --config config.yaml
```

### 4. 指定环境
```bash
# 开发环境
python -m src.main --config development.yaml

# 生产环境
python -m src.main --config production.yaml
```

## 自定义配置

### 创建用户配置
可以创建用户自定义配置文件来覆盖默认设置：

```yaml
# user_config.yaml
extends: "config/config.yaml"

# 自定义设置
database:
  file: "my_custom.db"
  
search:
  max_results: 500
```

### 环境变量支持
配置文件支持环境变量替换：

```yaml
database:
  file: "${DB_FILE:-.codelens/search.db}"
  
api:
  host: "${API_HOST:-localhost}"
  port: "${API_PORT:-8080}"
```

## 配置验证

系统会在启动时验证配置文件的正确性：
- 检查必需字段
- 验证数据类型
- 检查文件路径
- 验证配置组合

## 迁移指南

### 从旧配置迁移
如果你使用的是旧的配置文件，可以按以下步骤迁移：

1. **备份现有配置**
   ```bash
   cp config.yml config.yml.backup
   ```

2. **使用新配置结构**
   - 将通用设置移到 `config.yaml`
   - 将服务特定设置移到对应的 `services/*.yaml`
   - 将环境特定设置移到 `environments/*.yaml`

3. **更新代码引用**
   - 更新配置文件路径
   - 使用新的配置加载方式

### 兼容性说明
- 系统会尝试向后兼容旧的配置文件
- 建议逐步迁移到新的配置结构
- 过渡期内可以同时使用新旧配置

## 最佳实践

1. **配置分离**：将不同环境的配置分离到不同文件
2. **继承使用**：充分利用配置继承减少重复
3. **环境变量**：敏感信息使用环境变量
4. **版本控制**：配置文件纳入版本控制
5. **文档更新**：配置变更时及时更新文档

## 故障排除

### 常见问题
1. **配置文件找不到**：检查文件路径是否正确
2. **配置格式错误**：使用YAML验证工具检查语法
3. **继承循环**：检查extends字段是否形成循环引用
4. **权限问题**：确保配置文件有正确的读取权限

### 调试配置
启用调试模式查看配置加载过程：
```bash
python -m src.main --config config/config.yaml --debug-config
```

## 更新日志

### v2.0.0 (当前版本)
- 重新组织配置文件结构
- 按使用场景分类配置
- 支持配置继承机制
- 消除重复配置
- 添加环境配置支持

### v1.0.0 (旧版本)
- 单一配置文件结构
- 基础配置功能