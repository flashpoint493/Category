"""
CatSkill Core - 范畴论核心抽象

这一层是纯逻辑，无副作用。所有数据结构和操作都是不可变的。
"""

from catskill.core.category import Category, Object, Morphism
from catskill.core.skill import Skill, SkillType

__all__ = [
    "Category",
    "Object",
    "Morphism",
    "Skill",
    "SkillType",
]
