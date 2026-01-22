"""
反向推理器

从目标反推输入需求。

支持:
1. 单步反向: 使用可逆技能反推
2. 多步反向: 沿路径逐步反推
3. 需求合并: 多路径时合并约束
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterator

from returns.result import Result, Success, Failure

from catskill.core.category import Object
from catskill.core.skill import Skill
from catskill.core.reversible import ReversibleSkill, InputRequirement
from catskill.engine.registry import SkillRegistry


@dataclass
class ReversibleRegistry:
    """可逆技能注册表"""
    _reversibles: dict[str, ReversibleSkill] = field(default_factory=dict)
    
    def register(self, reversible: ReversibleSkill) -> None:
        """注册可逆技能"""
        key = f"{reversible.source_type.name}->{reversible.target_type.name}"
        self._reversibles[key] = reversible
    
    def get(self, source: Object, target: Object) -> ReversibleSkill | None:
        """获取可逆技能"""
        key = f"{source.name}->{target.name}"
        return self._reversibles.get(key)
    
    def get_backward_from(self, target: Object) -> list[ReversibleSkill]:
        """获取所有可以从 target 反向推理的技能"""
        return [
            r for r in self._reversibles.values()
            if r.target_type == target
        ]
    
    def __len__(self) -> int:
        return len(self._reversibles)


class BackwardReasoner:
    """
    反向推理器
    
    从目标类型和约束条件，反推需要的输入。
    
    示例:
        目标: Weather(city="北京", date="明天")
        反推: 需要 Location(city="北京") + Time(date="明天")
    """
    
    def __init__(
        self,
        registry: SkillRegistry,
        reversible_registry: ReversibleRegistry | None = None
    ):
        self._registry = registry
        self._reversibles = reversible_registry or ReversibleRegistry()
    
    def register_reversible(self, reversible: ReversibleSkill) -> None:
        """注册可逆技能"""
        self._reversibles.register(reversible)
    
    def infer_inputs(
        self,
        target: Object,
        target_constraints: dict[str, Any] | None = None,
        max_depth: int = 3,
    ) -> Result[list[InputRequirement], str]:
        """
        从目标反推输入需求
        
        Args:
            target: 目标类型
            target_constraints: 目标的约束条件 (字段值)
            max_depth: 最大反推深度
            
        Returns:
            输入需求列表
        """
        target_constraints = target_constraints or {}
        
        # 收集所有输入需求
        requirements: list[InputRequirement] = []
        visited: set[str] = set()
        
        self._backward_search(
            current=target,
            constraints=target_constraints,
            depth=0,
            max_depth=max_depth,
            requirements=requirements,
            visited=visited,
            confidence=1.0
        )
        
        if not requirements:
            # 没有可逆路径，目标本身就是输入
            requirements.append(InputRequirement(
                type_name=target.name,
                required_fields=target_constraints,
                optional_fields={},
                confidence=1.0,
                source_skill="direct"
            ))
        
        return Success(requirements)
    
    def _backward_search(
        self,
        current: Object,
        constraints: dict[str, Any],
        depth: int,
        max_depth: int,
        requirements: list[InputRequirement],
        visited: set[str],
        confidence: float
    ) -> None:
        """递归反向搜索"""
        if depth >= max_depth:
            return
        
        if current.name in visited:
            return
        visited.add(current.name)
        
        # 查找可以反向到 current 的技能
        backward_skills = self._reversibles.get_backward_from(current)
        
        if not backward_skills:
            # 到达终点，添加输入需求
            requirements.append(InputRequirement(
                type_name=current.name,
                required_fields=constraints,
                optional_fields={},
                confidence=confidence,
                source_skill="terminal"
            ))
            return
        
        for rev_skill in backward_skills:
            # 使用反向技能
            new_confidence = confidence * rev_skill.confidence
            
            # 传播约束（简化版：直接传递）
            # TODO: 实现更复杂的约束传播逻辑
            propagated_constraints = self._propagate_constraints(
                rev_skill.backward,
                constraints
            )
            
            # 递归反推
            self._backward_search(
                current=rev_skill.source_type,
                constraints=propagated_constraints,
                depth=depth + 1,
                max_depth=max_depth,
                requirements=requirements,
                visited=visited.copy(),  # 分支独立的 visited
                confidence=new_confidence
            )
    
    def _propagate_constraints(
        self,
        skill: Skill,
        output_constraints: dict[str, Any]
    ) -> dict[str, Any]:
        """
        约束传播 - 从输出约束推导输入约束
        
        当前简化实现：直接传递同名字段
        TODO: 支持字段映射配置
        """
        # 获取输入类型的属性
        input_attrs = skill.input_type.attributes
        
        # 传递同名约束
        propagated = {
            k: v for k, v in output_constraints.items()
            if k in input_attrs
        }
        
        return propagated
    
    def explain_requirements(self, requirements: list[InputRequirement]) -> str:
        """生成需求解释"""
        lines = ["输入需求:"]
        
        for req in requirements:
            confidence_str = f"[{req.confidence:.0%}]" if req.confidence < 1.0 else ""
            lines.append(f"  - {req.type_name} {confidence_str}")
            
            if req.required_fields:
                for k, v in req.required_fields.items():
                    lines.append(f"      {k}: {v} (必需)")
            
            if req.optional_fields:
                for k, v in req.optional_fields.items():
                    lines.append(f"      {k}: {v} (可选)")
        
        return "\n".join(lines)
