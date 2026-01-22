# CatSkill 当前上下文

## 项目概述
基于范畴论的 AI 技能组合引擎，让 AI 理解"技能之间如何协作"而非仅仅"调用什么技能"。

### 核心价值
| 当前痛点 | CatSkill 方案 |
|---------|--------------|
| 技能组合靠硬编码 | 自动发现可行路径 |
| 接口不匹配运行时才发现 | 编译期类型检查 |
| 只能前向执行 | 支持反向推理 |
| 多约束手动处理 | 自动求解最优方案 |
| 新领域需要重新开发 | 声明式 Schema 接入 |

## 当前状态
- **阶段**: M1 - 核心引擎
- **生命周期**: Demo (原型验证)
- **进度**: 基础结构已建立，核心模块已实现

## 技术栈 (DECISION-001 已确认)
| 库 | 用途 | 状态 |
|---|------|------|
| `returns` | 函数式编程 | ✅ 已集成 |
| `networkx` | 图算法 | ✅ 已集成 |
| `typer` + `rich` | CLI | ✅ 已集成 |
| `pydantic` | Schema | ✅ 已集成 |
| `mypy` | 类型检查 | ✅ 已配置 |

## 里程碑规划
| 阶段 | 内容 |
|-----|------|
| **M1** | 核心引擎：技能注册、复合、路径搜索 |
| **M2** | 高阶能力：约束求解、双向推理 |
| **M3** | 验证能力：一致性检查、信息补全 |
| **M4** | 技能来源适配器（MCP/Function Calling/自定义） |
| **M5** | 工具链：CLI、可视化 |
| **M6** | 文档与示例 |

## 下一步 (M2 完成, 准备验收)
- [x] 定义约束系统 (core/constraint.py)
- [x] 实现约束求解器 (engine/constraint_solver.py)
- [x] 实现可逆技能 (core/reversible.py)
- [x] 实现反向推理器 (engine/backward.py)
- [x] CLI 集成约束求解命令 (find-path --require-type/--exclude-type/--max-steps)
- [x] CLI 添加反向推理命令 (infer)
- [x] Schema 支持约束配置 (ConstraintSchema, CostSchema, ReversibleSchema)

## 待决策事项
- [ ] 适配器接口设计

## 已完成事项
- [x] 项目初始化
- [x] 生成 CONTRIBUTING_AI.md
- [x] 配置 vibe-collab 协作流程
- [x] 同步 PRD 信息到协作配置
- [x] 调研专业能力栈（范畴论/函数式/SDK/CLI）
- [x] 提出并确认 DECISION-001 技术选型方案
- [x] 建立项目结构 (pyproject.toml, src/catskill/)
- [x] 实现核心模块 (core/category.py, core/skill.py)
- [x] 实现引擎模块 (engine/registry.py, engine/pathfinder.py)
- [x] 实现 CLI 框架 (cli/main.py)
- [x] 编写测试用例 (24 tests, 75% coverage)
- [x] 集成 Pydantic Schema 加载 (schema/models.py, schema/loader.py)
- [x] 完善 CLI 命令 (validate, graph, find-path)
- [x] 创建示例配置 (examples/weather.yaml)
- [x] Schema 模块测试 (11 tests)
- [x] **M1 里程碑验收 (v0.1.0)**
- [x] DECISION-002: M2 设计方案 (经 category-theory-advisor 评审)
- [x] 约束系统实现 (core/constraint.py)
- [x] 约束求解器 (engine/constraint_solver.py)
- [x] 可逆技能 (core/reversible.py)
- [x] 反向推理器 (engine/backward.py)
- [x] M2 测试用例 (19 tests, 总计 54 tests)

---
*最后更新: 2026-01-22*
