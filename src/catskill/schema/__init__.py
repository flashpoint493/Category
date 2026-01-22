"""
CatSkill Schema 模块

领域 Schema 定义与验证。
"""

from catskill.schema.models import (
    ConfigSchema,
    DomainSchema,
    SkillSchema,
    TypeSchema,
    SkillTypeSchema,
    SkillSourceSchema,
    RelationSchema,
    RelationTypeSchema,
)
from catskill.schema.loader import SchemaLoader, load_config

__all__ = [
    "ConfigSchema",
    "DomainSchema",
    "SkillSchema",
    "TypeSchema",
    "SkillTypeSchema",
    "SkillSourceSchema",
    "RelationSchema",
    "RelationTypeSchema",
    "SchemaLoader",
    "load_config",
]
