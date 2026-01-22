"""
CatSkill SDK - 对外公开接口

提供简洁的 API 供外部使用。
"""

from catskill.core.category import Category, Object, Morphism
from catskill.core.skill import Skill, SkillType, SkillChain
from catskill.engine.registry import SkillRegistry
from catskill.engine.pathfinder import PathFinder

__all__ = [
    # 核心类型
    "Category",
    "Object",
    "Morphism",
    # 技能
    "Skill",
    "SkillType",
    "SkillChain",
    # 引擎
    "SkillRegistry",
    "PathFinder",
]
