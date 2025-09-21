# 发布 pip 包指南

本指南将帮助您将 MCP 代码搜索服务器项目发布为 pip 包。

## 1. 准备工作

### 1.1 安装必要的工具

```bash
# 安装构建和发布工具
pip install --upgrade pip setuptools wheel twine build

# 或者使用 requirements-dev.txt 中的开发依赖
pip install -r requirements-dev.txt
```

### 1.2 检查项目结构

确保项目具有以下结构：
```
local-code/
├── src/                    # 源代码目录
├── tests/                  # 测试目录
├── docs/                   # 文档目录
├── setup.py               # 安装配置（传统方式）
├── pyproject.toml         # 现代Python项目配置
├── MANIFEST.in            # 包含文件清单
├── README.md              # 项目说明
├── LICENSE                # 许可证
├── CHANGELOG.md           # 变更日志
└── requirements.txt       # 依赖列表
```

## 2. 配置文件检查

### 2.1 pyproject.toml 配置

项目已配置了现代的 `pyproject.toml` 文件，包含：
- 项目元数据（名称、版本、描述等）
- 依赖关系
- 构建系统配置
- 开发工具配置

### 2.2 setup.py 配置

项目同时保留了 `setup.py` 以确保向后兼容性。

### 2.3 版本管理

版本信息在 `src/_version.py` 中管理：
```python
__version__ = "1.0.0"
```

## 3. 构建包

### 3.1 清理旧的构建文件

```bash
# 清理旧的构建文件
rm -rf build/ dist/ *.egg-info/
```

### 3.2 构建分发包

```bash
# 使用现代构建工具
python -m build

# 或者使用传统方式
python setup.py sdist bdist_wheel
```

这将在 `dist/` 目录中生成：
- `*.tar.gz` - 源代码分发包
- `*.whl` - wheel 分发包

## 4. 测试包

### 4.1 本地测试安装

```bash
# 在虚拟环境中测试安装
python -m venv test_env
source test_env/bin/activate  # macOS/Linux
# 或 test_env\Scripts\activate  # Windows

# 安装构建的包
pip install dist/codelens-1.0.0-py3-none-any.whl

# 测试导入
python -c "import src; print('导入成功')"

# 测试命令行工具
codelens-mcp --help
codelens-api --help
```

### 4.2 运行测试

```bash
# 运行测试套件
python -m pytest tests/ -v

# 检查代码覆盖率
python -m pytest tests/ --cov=src --cov-report=html
```

## 5. 发布到 PyPI

### 5.1 注册 PyPI 账户

1. 访问 [PyPI](https://pypi.org/) 注册账户
2. 访问 [TestPyPI](https://test.pypi.org/) 注册测试账户（推荐先在测试环境发布）

### 5.2 配置认证

```bash
# 配置 PyPI 凭据（推荐使用 API token）
# 在 ~/.pypirc 文件中配置：
[distutils]
index-servers = 
    pypi
    testpypi

[pypi]
username = __token__
password = <your-api-token>

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = <your-test-api-token>
```

### 5.3 上传到 TestPyPI（推荐先测试）

```bash
# 上传到测试环境
python -m twine upload --repository testpypi dist/*

# 从测试环境安装验证
pip install --index-url https://test.pypi.org/simple/ codelens
```

### 5.4 上传到正式 PyPI

```bash
# 确认一切正常后，上传到正式 PyPI
python -m twine upload dist/*
```

## 6. 发布后验证

### 6.1 安装验证

```bash
# 从 PyPI 安装
pip install codelens

# 验证安装
python -c "import src; print('安装成功')"
codelens-mcp --version
```

### 6.2 更新文档

- 更新 README.md 中的安装说明
- 更新版本号和变更日志
- 创建 GitHub release（如果使用 GitHub）

## 7. 版本更新流程

### 7.1 更新版本号

```bash
# 更新 src/_version.py
__version__ = "1.0.1"

# 更新 pyproject.toml
version = "1.0.1"
```

### 7.2 更新变更日志

在 `CHANGELOG.md` 中记录变更：
```markdown
## [1.0.1] - 2024-01-XX
### Added
- 新功能描述

### Fixed
- 修复的问题描述
```

### 7.3 重新构建和发布

```bash
# 清理旧文件
rm -rf build/ dist/ *.egg-info/

# 重新构建
python -m build

# 发布新版本
python -m twine upload dist/*
```

## 8. 最佳实践

### 8.1 语义化版本控制

遵循 [语义化版本控制](https://semver.org/lang/zh-CN/)：
- `MAJOR.MINOR.PATCH`
- 主版本号：不兼容的 API 修改
- 次版本号：向下兼容的功能性新增
- 修订号：向下兼容的问题修正

### 8.2 自动化发布

考虑使用 GitHub Actions 或其他 CI/CD 工具自动化发布流程：

```yaml
# .github/workflows/publish.yml
name: Publish to PyPI
on:
  release:
    types: [published]
jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.8'
    - name: Install dependencies
      run: |
        pip install build twine
    - name: Build package
      run: python -m build
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: twine upload dist/*
```

### 8.3 安全注意事项

- 使用 API token 而不是用户名密码
- 不要在代码中硬编码凭据
- 定期更新依赖包
- 使用 `pip-audit` 检查安全漏洞

## 9. 故障排除

### 9.1 常见问题

1. **包名冲突**：选择唯一的包名
2. **依赖问题**：确保所有依赖都在 requirements.txt 中
3. **文件缺失**：检查 MANIFEST.in 配置
4. **权限问题**：确保有 PyPI 上传权限

### 9.2 调试命令

```bash
# 检查包内容
python -m tarfile -l dist/*.tar.gz

# 验证包元数据
python -m twine check dist/*

# 详细构建信息
python -m build --verbose
```

## 10. 相关资源

- [Python 打包用户指南](https://packaging.python.org/)
- [PyPI 官方文档](https://pypi.org/help/)
- [setuptools 文档](https://setuptools.pypa.io/)
- [twine 文档](https://twine.readthedocs.io/)