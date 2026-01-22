"""
约束系统

定义技能路径搜索的约束条件。
- 硬约束 (hard): 必须满足
- 软约束 (soft): 尽量满足，带权重评分
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Any
from abc import ABC, abstractmethod


@dataclass(frozen=True)
class Constraint(ABC):
    """
    约束基类
    
    约束用于限制路径搜索的结果：
    - hard: 必须满足，否则路径无效
    - soft: 尽量满足，用于评分排序
    """
    name: str
    constraint_type: Literal["hard", "soft"] = "hard"
    weight: float = 1.0  # 软约束权重
    
    @abstractmethod
    def check(self, context: ConstraintContext) -> ConstraintResult:
        """检查约束是否满足"""
        ...


@dataclass
class ConstraintContext:
    """约束检查上下文"""
    path_types: list[str]  # 路径经过的类型名
    path_skills: list[str]  # 路径使用的技能名
    total_cost: dict[str, float] = field(default_factory=dict)  # 各类成本


@dataclass
class ConstraintResult:
    """约束检查结果"""
    satisfied: bool
    score: float = 1.0  # 满足程度 0-1
    message: str = ""


@dataclass(frozen=True)
class TypeConstraint(Constraint):
    """
    类型约束 - 要求路径经过/避开特定类型
    
    用例:
    - 必须经过某个中间类型（如 Coordinates）
    - 不能经过敏感类型（如 RawPassword）
    """
    required_types: frozenset[str] = field(default_factory=frozenset)
    excluded_types: frozenset[str] = field(default_factory=frozenset)
    
    def check(self, context: ConstraintContext) -> ConstraintResult:
        path_set = set(context.path_types)
        
        # 检查必须经过的类型
        missing = self.required_types - path_set
        if missing:
            return ConstraintResult(
                satisfied=False,
                score=0.0,
                message=f"缺少必需类型: {missing}"
            )
        
        # 检查必须避开的类型
        forbidden = self.excluded_types & path_set
        if forbidden:
            return ConstraintResult(
                satisfied=False,
                score=0.0,
                message=f"包含禁止类型: {forbidden}"
            )
        
        return ConstraintResult(satisfied=True, score=1.0)


@dataclass(frozen=True)
class SkillConstraint(Constraint):
    """
    技能约束 - 要求使用/排除特定技能
    
    用例:
    - 必须使用某个验证技能
    - 不能使用某个已废弃的技能
    """
    required_skills: frozenset[str] = field(default_factory=frozenset)
    excluded_skills: frozenset[str] = field(default_factory=frozenset)
    
    def check(self, context: ConstraintContext) -> ConstraintResult:
        path_set = set(context.path_skills)
        
        missing = self.required_skills - path_set
        if missing:
            return ConstraintResult(
                satisfied=False,
                score=0.0,
                message=f"缺少必需技能: {missing}"
            )
        
        forbidden = self.excluded_skills & path_set
        if forbidden:
            return ConstraintResult(
                satisfied=False,
                score=0.0,
                message=f"包含禁止技能: {forbidden}"
            )
        
        return ConstraintResult(satisfied=True, score=1.0)


@dataclass(frozen=True)
class CostConstraint(Constraint):
    """
    成本约束 - 限制路径的总成本
    
    用例:
    - 最多 3 步
    - API 调用次数不超过 5
    - 总耗时不超过 10 秒
    """
    max_cost: float = 10.0  # 默认最大成本
    cost_metric: str = "steps"  # steps, time, api_calls, money, etc.
    
    def check(self, context: ConstraintContext) -> ConstraintResult:
        actual = context.total_cost.get(self.cost_metric, 0.0)
        
        if actual > self.max_cost:
            return ConstraintResult(
                satisfied=False,
                score=0.0,
                message=f"{self.cost_metric} 超限: {actual} > {self.max_cost}"
            )
        
        # 软约束时，越接近上限分数越低
        if self.constraint_type == "soft" and self.max_cost > 0:
            score = 1.0 - (actual / self.max_cost)
        else:
            score = 1.0
            
        return ConstraintResult(satisfied=True, score=score)


@dataclass(frozen=True)
class PreferenceConstraint(Constraint):
    """
    偏好约束 - 软约束，用于路径评分
    
    用例:
    - 优先使用更新的技能版本
    - 优先经过特定类型
    """
    preferred_types: frozenset[str] = field(default_factory=frozenset)
    preferred_skills: frozenset[str] = field(default_factory=frozenset)
    
    def __post_init__(self):
        # 偏好约束默认为软约束
        object.__setattr__(self, 'constraint_type', 'soft')
    
    def check(self, context: ConstraintContext) -> ConstraintResult:
        path_types = set(context.path_types)
        path_skills = set(context.path_skills)
        
        # 计算偏好匹配度
        type_match = len(self.preferred_types & path_types)
        skill_match = len(self.preferred_skills & path_skills)
        
        total_preferred = len(self.preferred_types) + len(self.preferred_skills)
        if total_preferred == 0:
            return ConstraintResult(satisfied=True, score=1.0)
        
        score = (type_match + skill_match) / total_preferred
        
        return ConstraintResult(
            satisfied=True,  # 偏好约束总是"满足"
            score=score
        )
