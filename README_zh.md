# CatSkill

> 基于范畴论的 AI 技能组合引擎

**CatSkill** 让 AI 理解"技能之间如何协作"而非仅仅"调用什么技能"。

## 🎯 核心价值

| 当前痛点 | CatSkill 方案 |
|---------|--------------|
| 技能组合靠硬编码 | 自动发现可行路径 |
| 接口不匹配运行时才发现 | 编译期类型检查 |
| 只能前向执行 | 支持反向推理 |
| 多约束手动处理 | 自动求解最优方案 |
| 新领域需要重新开发 | 声明式 Schema 接入 |

## ✨ 特性

- **自动路径发现**: 不用手动编排，自动找到从 A 到 B 的所有可行技能组合
- **编译期类型检查**: 组合错误在开发时发现，而非运行时
- **双向推理**: 支持从结果反推输入条件
- **多约束求解**: 同时满足多个条件，自动找最优解
- **声明式 Schema**: 新领域接入无需改代码，只需写配置

## 🚀 快速开始

### 安装

```bash
# 使用 uv (推荐)
uv pip install catskill

# 或使用 pip
pip install catskill
```

### 基本使用

1. **定义领域 Schema** (YAML 格式):

```yaml
# examples/weather.yaml
domains:
  - name: weather
    types:
      - name: Location
        description: "地理位置"
      - name: Weather
        description: "天气信息"
    skills:
      - name: get_weather
        input: Location
        output: Weather
        types: [query]
```

2. **使用 CLI 验证和探索**:

```bash
# 验证配置
catskill validate examples/weather.yaml

# 查找类型之间的路径
catskill find-path Location Weather --config examples/weather.yaml

# 可视化技能图
catskill graph --config examples/weather.yaml

# 反向推理
catskill infer Weather --config examples/weather.yaml
```

### 编程使用

```python
from catskill.schema import load_config
from catskill.engine import PathFinder

# 加载配置
registry = load_config("examples/weather.yaml").unwrap()

# 查找路径
finder = PathFinder(registry)
paths = finder.find_paths(
    source=registry.get_object("Location"),
    target=registry.get_object("Weather")
)

for path in paths:
    print(f"路径: {path}")
```

## 📖 文档

- [产品需求文档](PRD.md)
- [协作指南](CONTRIBUTING_AI.md)
- [上下文与状态](docs/CONTEXT.md)
- [设计决策](docs/DECISIONS.md)
- [路线图](docs/ROADMAP.md)

## 🏗️ 架构

```
catskill/
├── core/        # 纯范畴论抽象
├── engine/      # 编排引擎
├── adapters/    # 技能来源适配器
├── schema/      # 领域 Schema
├── cli/         # CLI 工具
└── sdk/         # 对外接口
```

## 🧪 测试

```bash
# 运行测试
pytest

# 带覆盖率
pytest --cov=catskill --cov-report=term-missing
```

## 📦 项目状态

- **版本**: v0.1.0
- **阶段**: Production (量产)
- **里程碑**:
  - ✅ M1: 核心引擎 (技能注册、复合、路径搜索)
  - ✅ M2: 高阶能力 (约束求解、双向推理)
  - 🚧 M3: 验证能力 (一致性检查、信息补全)
  - ⏳ M4: 适配器 (MCP/Function Calling/自定义)
  - ⏳ M5: 工具链 (CLI、可视化)
  - ⏳ M6: 文档与示例

## 🛠️ 开发

### 前置要求

- Python >= 3.10
- [uv](https://github.com/astral-sh/uv) (推荐) 或 pip
- Git >= 2.0

### 环境配置

#### Git 配置

```bash
# 设置本地 git 用户邮箱
git config --local user.email "ocarina1024@gmail.com"
git config --local user.name "ocarina1024"
```

#### 环境变量

为了访问 GitHub API 和其他集成，需要设置以下环境变量：

**Windows (PowerShell):**
```powershell
# 设置当前会话
$env:GITHUB_TOKEN="your_github_token_here"

# 永久设置（用户级别）
[System.Environment]::SetEnvironmentVariable('GITHUB_TOKEN', 'your_github_token_here', 'User')
```

**Linux/macOS:**
```bash
# 设置当前会话
export GITHUB_TOKEN="your_github_token_here"

# 永久设置（添加到 ~/.bashrc 或 ~/.zshrc）
echo 'export GITHUB_TOKEN="your_github_token_here"' >> ~/.bashrc
```

### 设置

```bash
# 克隆仓库
git clone https://github.com/ocarina1024/Category.git
cd Category

# 安装依赖
uv pip install -e ".[dev]"

# 运行测试
uvx pytest
```

### 代码规范

- 遵循 [Google Python 风格指南](https://google.github.io/styleguide/pyguide.html)
- 全面使用类型提示
- 使用 `ruff` 格式化
- 使用 `mypy` 进行类型检查

### 开发工作流

```bash
# 格式化代码
uvx ruff format .

# 代码检查
uvx ruff check .

# 类型检查
uvx mypy src/

# 运行测试（带覆盖率）
uvx pytest --cov=catskill --cov-report=term-missing

# 构建包
uvx nox -s build
```

## 📝 许可证

MIT License

## 🤝 贡献

请阅读 [CONTRIBUTING_AI.md](CONTRIBUTING_AI.md) 了解我们的协作协议。

## 🔗 链接

- **仓库**: https://github.com/ocarina1024/Category
- **问题**: https://github.com/ocarina1024/Category/issues

---

**CatSkill** - 让 AI 技能编排更智能、更可组合。
