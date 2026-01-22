"""
CatSkill - 基于范畴论的 AI 技能组合引擎

让 AI 理解"技能之间如何协作"而非仅仅"调用什么技能"。
"""

__version__ = "0.1.0"

from catskill.core.category import Category, Object, Morphism
from catskill.core.skill import Skill, SkillType

__all__ = [
    "__version__",
    "Category",
    "Object", 
    "Morphism",
    "Skill",
    "SkillType",
]
