# Python 开发环境配置 (uv)

## 环境信息

- uv 版本: 0.9.28
- Python 版本: 3.12.12
- 虚拟环境路径: `.venv/`

## 搭建步骤

### 1. 创建虚拟环境

```bash
uv venv
```

### 2. 激活虚拟环境

```bash
source .venv/bin/activate
```

### 3. 安装常用开发工具

```bash
uv pip install --upgrade pip
uv pip install ipython pytest black ruff
```

## 已安装的工具

| 工具 | 用途 |
|------|------|
| **ipython** | 增强的交互式 Python |
| **pytest** | 测试框架 |
| **black** | 代码格式化 |
| **ruff** | Linter (更快的 flake8 替代) |

## 常用命令

### 包管理

```bash
uv pip install <包>              # 安装包
uv pip install -r requirements.txt  # 从文件安装
uv pip freeze                    # 查看已安装的包
uv add <包>                     # 安装并记录到 pyproject.toml
uv sync                         # 同步项目依赖
```

### 运行代码

```bash
uv run python script.py         # 使用虚拟环境的 Python 运行
uv run pytest                   # 运行测试
uv run black .                  # 格式化代码
uv run ruff check .             # 检查代码
```

### 虚拟环境管理

```bash
uv venv                         # 创建新虚拟环境
source .venv/bin/activate       # 激活 (Linux/macOS)
.venv\Scripts\activate          # 激活 (Windows)
deactivate                      # 退出虚拟环境
```

## 项目结构

```
.
└── .venv/                      # 虚拟环境目录
    ├── bin/                    # 可执行文件 (python, pip, pytest 等)
    ├── lib/                    # 库文件
    ├── pyvenv.cfg             # 虚拟环境配置
    └── CACHEDIR.TAG           # 缓存目录标记
```

## 最佳实践

1. **始终使用虚拟环境** - 每个项目使用独立的 `.venv`
2. **使用 `uv run`** - 无需激活即可运行: `uv run python script.py`
3. **锁定依赖版本** - 使用 `uv pip freeze > requirements.txt` 锁定版本
4. **提交 `.venv/` 到版本控制** - 团队成员可直接使用，无需重新配置
