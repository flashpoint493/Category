# CatSkill 决策记录

## 待确认决策

### DECISION-002: M2 约束系统与双向推理设计 🟡
- **等级**: A (架构决策)
- **角色**: [ARCH]
- **状态**: PROPOSED
- **提出时间**: 2026-01-22

#### 背景

M2 需要实现两个核心能力：
1. **多约束求解 (极限/Limit)** - 同时满足多个条件，找最优解
2. **双向推理 (伴随函子/Adjunction)** - 从结果反推输入条件

#### 方案设计

**1. 约束系统模型**

```python
@dataclass
class Constraint:
    """约束基类"""
    name: str
    constraint_type: Literal["hard", "soft"]  # 硬约束必须满足，软约束尽量满足
    weight: float = 1.0  # 软约束权重

@dataclass  
class TypeConstraint(Constraint):
    """类型约束 - 要求路径经过/避开特定类型"""
    required_types: set[str]  # 必须经过的类型
    excluded_types: set[str]  # 必须避开的类型

@dataclass
class SkillConstraint(Constraint):
    """技能约束 - 要求使用/排除特定技能"""
    required_skills: set[str]
    excluded_skills: set[str]

@dataclass
class CostConstraint(Constraint):
    """成本约束 - 路径总成本限制"""
    max_cost: float
    cost_metric: str  # "steps", "time", "money", etc.
```

**2. 极限求解器 (Limit Solver)**

```python
class LimitSolver:
    """多约束求解器 - 实现范畴论中的极限概念"""
    
    def solve(
        self, 
        source: Object, 
        target: Object,
        constraints: list[Constraint]
    ) -> Result[list[SkillChain], str]:
        """
        求解满足所有约束的路径
        
        极限 = 满足所有约束的"最优"对象
        - 硬约束: 必须全部满足
        - 软约束: 加权评分，选最优
        """
```

**3. 伴随函子 (双向推理)**

```python
@dataclass
class Adjunction:
    """
    伴随函子对 (F, G) 其中 F ⊣ G
    
    - F: 左伴随 (正向推理)
    - G: 右伴随 (反向推理)
    
    满足自然同构: Hom(F(A), B) ≅ Hom(A, G(B))
    """
    forward: Skill      # F: A → B (正向执行)
    backward: Skill     # G: B → A (反向推理)
    confidence: float   # 反向推理置信度

class BackwardReasoner:
    """反向推理器"""
    
    def infer_inputs(
        self,
        target: Object,
        target_constraints: dict[str, Any]
    ) -> Result[list[InputRequirement], str]:
        """
        给定目标类型和约束，推断所需输入
        
        例: 要获得"北京明天的天气"，需要输入什么？
        → 需要 Location(city="北京") + Time(date="明天")
        """
```

**4. 技能扩展 - 添加双向信息**

```yaml
# weather.yaml 扩展
skills:
  - name: get_weather
    input: Location
    output: Weather
    # 新增: 双向关系
    reversible: true
    inverse_confidence: 0.8  # 反向推理置信度
    # 新增: 成本信息
    cost:
      time: 1.0
      api_calls: 1
```

#### 技术选型

| 组件 | 方案 | 理由 |
|-----|------|------|
| 约束表达 | Pydantic 模型 | 与现有 Schema 一致 |
| 求解算法 | 带权重的 BFS/Dijkstra | 简单高效，满足 1000 技能规模 |
| 图结构 | networkx | 已集成，支持加权边 |

#### 新增模块

```
catskill/
├── core/
│   ├── constraint.py    # 约束定义 (NEW)
│   └── adjunction.py    # 伴随函子 (NEW)
├── engine/
│   ├── limit_solver.py  # 极限求解器 (NEW)
│   └── backward.py      # 反向推理器 (NEW)
```

#### 接口示例

```python
# 约束求解
solver = LimitSolver(registry)
result = solver.solve(
    source=location,
    target=weather,
    constraints=[
        TypeConstraint(required_types={"Coordinates"}),  # 必须经过坐标
        CostConstraint(max_cost=3, cost_metric="steps"),  # 最多3步
    ]
)

# 反向推理  
reasoner = BackwardReasoner(registry)
requirements = reasoner.infer_inputs(
    target=weather_type,
    target_constraints={"city": "北京", "date": "明天"}
)
# → [InputRequirement(type=Location, fields={"city": "北京"}),
#    InputRequirement(type=Time, fields={"date": "明天"})]
```

#### 请确认 (回复 Y/N/讨论点)

1. 约束分类 (hard/soft) 是否合适？
2. 伴随函子模型是否过于复杂，是否先简化为"可逆技能"？
3. 成本模型是否需要更灵活？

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
