# CatSkill 决策记录

## 待确认决策

### DECISION-002: M2 约束系统与双向推理设计 ✅
- **等级**: A (架构决策)
- **角色**: [ARCH]
- **状态**: CONFIRMED
- **确认时间**: 2026-01-22
- **评审**: category-theory-advisor Skill

#### 确认方案 (经范畴论评审修订)

**1. 约束系统模型** (保持)

```python
@dataclass
class Constraint:
    """约束基类"""
    name: str
    constraint_type: Literal["hard", "soft"]
    weight: float = 1.0

@dataclass  
class TypeConstraint(Constraint):
    """类型约束"""
    required_types: set[str]
    excluded_types: set[str]

@dataclass
class SkillConstraint(Constraint):
    """技能约束"""
    required_skills: set[str]
    excluded_skills: set[str]

@dataclass
class CostConstraint(Constraint):
    """成本约束"""
    max_cost: float
    cost_metric: str
```

**2. 约束求解器** (重命名: LimitSolver → ConstraintSolver)

```python
class ConstraintSolver:
    """多约束路径求解器"""
    
    def solve(
        self, 
        source: Object, 
        target: Object,
        constraints: list[Constraint]
    ) -> Result[list[SkillChain], str]:
        """带约束的路径搜索 (非范畴论极限)"""
```

**3. 可逆技能** (简化: Adjunction → ReversibleSkill)

```python
@dataclass
class ReversibleSkill:
    """可逆技能对 - 支持正向执行和反向推理"""
    forward: Skill       # 正向: A → B
    backward: Skill      # 反向: B → A  
    confidence: float    # 反向推理置信度 (0-1)
```

**4. 反向推理器** (保持)

```python
class BackwardReasoner:
    """反向推理器 - 从目标反推输入"""
    
    def infer_inputs(
        self,
        target: Object,
        target_constraints: dict[str, Any]
    ) -> Result[list[InputRequirement], str]
```

#### 命名修正说明

| 原命名 | 修正后 | 理由 |
|-------|-------|------|
| `LimitSolver` | `ConstraintSolver` | 避免与范畴论极限概念混淆 |
| `Adjunction` | `ReversibleSkill` | 不满足伴随公理，简化命名 |

#### 新增模块

```
catskill/
├── core/
│   ├── constraint.py      # 约束定义
│   └── reversible.py      # 可逆技能
├── engine/
│   ├── constraint_solver.py  # 约束求解器
│   └── backward.py           # 反向推理器
```

---

## 已确认决策

### DECISION-001: 技术栈选型与架构设计 ✅
- **等级**: S (战略决策)
- **角色**: [ARCH]
- **状态**: CONFIRMED
- **确认时间**: 2026-01-22

#### 确认方案

**技术栈**
| 库 | 用途 |
|---|------|
| `dry-python/returns` | 函数式编程基础 (Maybe/Result/IO) |
| `typing` + `mypy` | 静态类型检查 |
| `networkx` | 图数据结构与路径搜索 |
| `typer` + `rich` | CLI 框架 |
| `pydantic` | Schema 验证 |

**架构**
```
catskill/
├── core/        # 纯范畴论抽象
├── engine/      # 编排引擎
├── adapters/    # 技能来源适配器
├── schema/      # 领域 Schema
├── cli/         # CLI 工具
└── sdk/         # 对外接口
```

---
*决策记录格式见 CONTRIBUTING_AI.md*
