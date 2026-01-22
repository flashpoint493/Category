"""
SkillAdapter - 技能适配器基类

定义从外部技能来源到 CatSkill Skill 的转换接口。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, TypeVar, Generic

from returns.result import Result
from returns.io import IOResult

from catskill.core.skill import Skill


T = TypeVar("T")  # 外部技能类型


class SkillAdapter(ABC, Generic[T]):
    """
    技能适配器基类
    
    负责将外部技能来源转换为 CatSkill 的 Skill。
    使用 IOResult 标记副作用（如网络请求、文件读取）。
    """
    
    @abstractmethod
    def adapt(self, external_skill: T) -> IOResult[Skill, Exception]:
        """
        将外部技能转换为 CatSkill Skill
        
        Args:
            external_skill: 外部技能定义
            
        Returns:
            IOResult[Skill, Exception]: 转换结果，包装在 IO 中表示可能有副作用
        """
        ...
    
    @abstractmethod
    def adapt_many(self, external_skills: list[T]) -> IOResult[list[Skill], Exception]:
        """
        批量转换外部技能
        
        Args:
            external_skills: 外部技能列表
            
        Returns:
            IOResult[list[Skill], Exception]: 转换结果列表
        """
        ...
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """适配器来源名称"""
        ...
