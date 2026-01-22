"""
可逆技能

支持正向执行和反向推理的技能对。

注意: 这是 Adjunction (伴随函子) 的工程简化版本。
真正的伴随需要 Hom-集自然同构，这里简化为可逆映射 + 置信度。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from returns.result import Result, Success, Failure

if TYPE_CHECKING:
    from catskill.core.skill import Skill
    from catskill.core.category import Object


@dataclass(frozen=True)
class ReversibleSkill:
    """
    可逆技能对
    
    表示一对可以双向使用的技能：
    - forward: A → B (正向执行)
    - backward: B → A (反向推理)
    - confidence: 反向推理的置信度
    
    示例:
    - geocode (地址→坐标) / reverse_geocode (坐标→地址)
    - encode (明文→密文) / decode (密文→明文)
    
    注意置信度:
    - 1.0: 完全可逆，无信息损失
    - 0.8: 高置信度，可能有少量信息损失
    - 0.5: 中等置信度，反向推理可能不准确
    - < 0.5: 低置信度，仅供参考
    """
    forward: Skill
    backward: Skill
    confidence: float = 1.0
    
    def __post_init__(self):
        # 验证类型匹配
        if self.forward.output_type != self.backward.input_type:
            raise ValueError(
                f"类型不匹配: forward 输出 {self.forward.output_type.name} "
                f"!= backward 输入 {self.backward.input_type.name}"
            )
        if self.forward.input_type != self.backward.output_type:
            raise ValueError(
                f"类型不匹配: forward 输入 {self.forward.input_type.name} "
                f"!= backward 输出 {self.backward.output_type.name}"
            )
        
        # 验证置信度范围
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"置信度必须在 0-1 之间: {self.confidence}")
    
    @property
    def source_type(self) -> Object:
        """源类型 (forward 的输入)"""
        return self.forward.input_type
    
    @property
    def target_type(self) -> Object:
        """目标类型 (forward 的输出)"""
        return self.forward.output_type
    
    def is_perfect_inverse(self) -> bool:
        """是否完全可逆 (无信息损失)"""
        return self.confidence >= 1.0


@dataclass
class InputRequirement:
    """
    输入需求 - 反向推理的结果
    
    描述达到目标所需的输入条件。
    """
    type_name: str
    required_fields: dict[str, any]  # 必需的字段值
    optional_fields: dict[str, any]  # 可选的字段值
    confidence: float = 1.0
    source_skill: str = ""  # 推导出此需求的技能
    
    def merge(self, other: InputRequirement) -> Result[InputRequirement, str]:
        """
        合并两个输入需求
        
        用于多路径推理时合并约束条件。
        """
        if self.type_name != other.type_name:
            return Failure(f"类型不匹配: {self.type_name} vs {other.type_name}")
        
        # 检查必需字段冲突
        for key in self.required_fields:
            if key in other.required_fields:
                if self.required_fields[key] != other.required_fields[key]:
                    return Failure(
                        f"字段冲突 {key}: "
                        f"{self.required_fields[key]} vs {other.required_fields[key]}"
                    )
        
        merged = InputRequirement(
            type_name=self.type_name,
            required_fields={**self.required_fields, **other.required_fields},
            optional_fields={**self.optional_fields, **other.optional_fields},
            confidence=min(self.confidence, other.confidence),
            source_skill=f"{self.source_skill}, {other.source_skill}"
        )
        return Success(merged)
