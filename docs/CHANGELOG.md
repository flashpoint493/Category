# CatSkill 变更日志

## [Unreleased]

### Added
- 项目初始化
- 生成 CONTRIBUTING_AI.md 协作规则
- 配置 vibe-collab 协作流程
- 同步 PRD 信息到项目配置
- 更新 project.yaml 添加技术栈配置 (Python/pytest)
- 更新 CONTEXT.md 添加项目概述和里程碑规划
- 更新 ROADMAP.md 添加完整里程碑规划 (M1-M6)
- **DECISION-001**: 技术栈选型与架构设计（已确认）
- 建立项目结构 (pyproject.toml)
- **core/category.py**: Object, Morphism, Category 范畴论抽象
- **core/skill.py**: Skill, SkillChain 技能抽象
- **engine/registry.py**: SkillRegistry 技能注册表
- **engine/pathfinder.py**: PathFinder 路径发现（基于 networkx）
- **cli/main.py**: Typer CLI 框架
- **adapters/base.py**: SkillAdapter 适配器基类
- 测试用例 (24 tests, 75% coverage)
- **schema/models.py**: Pydantic 数据模型 (TypeSchema, SkillSchema, DomainSchema)
- **schema/loader.py**: YAML/JSON 配置文件加载器
- **CLI validate**: 配置文件验证命令
- **CLI graph**: 技能图可视化 (text/mermaid/dot)
- **CLI find-path**: 路径查找命令 (最短路径/所有路径)
- **examples/weather.yaml**: 天气查询示例配置
- Schema 测试用例 (11 tests)

### Dependencies
- returns>=0.22.0 (函数式编程)
- networkx>=3.0 (图算法)
- typer>=0.9.0 (CLI)
- rich>=13.0 (终端美化)
- pydantic>=2.0 (数据验证)
- pyyaml>=6.0 (YAML 解析)

---
