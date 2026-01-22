# CatSkill 变更日志

## [0.1.0] - 2026-01-22

### M1 核心引擎 (已发布)
- **core/category.py**: Object, Morphism, Category 范畴论抽象
- **core/skill.py**: Skill, SkillChain 技能抽象
- **engine/registry.py**: SkillRegistry 技能注册表
- **engine/pathfinder.py**: PathFinder 路径发现（基于 networkx）
- **cli/main.py**: Typer CLI 框架 (validate, graph, find-path)
- **schema/**: Pydantic 数据模型和 YAML 加载器
- **examples/weather.yaml**: 天气查询示例配置
- 测试: 35 passed, 62% coverage

### M2 高阶能力 (已完成)
- **core/constraint.py**: 约束系统 (TypeConstraint, SkillConstraint, CostConstraint, PreferenceConstraint)
- **core/reversible.py**: 可逆技能 (ReversibleSkill, InputRequirement)
- **engine/constraint_solver.py**: 约束求解器 (ConstraintSolver)
- **engine/backward.py**: 反向推理器 (BackwardReasoner, ReversibleRegistry)
- **CLI 扩展**: find-path 约束选项 (--require-type, --exclude-type, --max-steps)
- **CLI 新增**: infer 命令 (反向推理)
- **Schema 扩展**: CostSchema, ReversibleSchema, ConstraintSchema
- 测试: 54 passed, 65% coverage

### 工具链
- **category-theory-advisor**: 范畴论评审 Skill
- vibe-collab 升级到 0.4.2
- 项目生涯: demo → production

### 架构决策
- **DECISION-001**: 技术栈选型（returns, networkx, typer, pydantic）
- **DECISION-002**: M2 设计方案（经 category-theory-advisor 评审修正）

### Dependencies
- returns>=0.22.0 (函数式编程)
- networkx>=3.0 (图算法)
- typer>=0.9.0 (CLI)
- rich>=13.0 (终端美化)
- pydantic>=2.0 (数据验证)
- pyyaml>=6.0 (YAML 解析)

---
