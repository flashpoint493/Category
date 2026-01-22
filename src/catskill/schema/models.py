"""
Schema Models - Pydantic 数据模型

用于从 YAML/JSON 配置文件加载技能定义。
"""

from __future__ import annotations

from typing import Any, Optional
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class SkillTypeSchema(str, Enum):
    """技能类型"""
    QUERY = "query"
    TRANSFORM = "transform"
    CONSTRAIN = "constrain"
    INFER = "infer"
    GENERATE = "generate"
    VALIDATE = "validate"


class SkillSourceSchema(str, Enum):
    """技能来源"""
    MCP = "mcp"
    OPENAI = "openai"
    LANGCHAIN = "langchain"
    CUSTOM_API = "custom_api"
    LOCAL = "local"


class RelationTypeSchema(str, Enum):
    """关系类型"""
    AFFECTS = "affects"
    DEPENDS = "depends"
    CONFLICTS = "conflicts"
    EQUIVALENT = "equivalent"


class RelationSchema(BaseModel):
    """技能关系定义"""
    type: RelationTypeSchema
    target: str = Field(..., description="目标技能名称")
    description: str = ""


class TypeSchema(BaseModel):
    """类型定义"""
    name: str = Field(..., min_length=1)
    description: str = ""
    parent: Optional[str] = Field(None, description="父类型名称（继承）")
    attributes: dict[str, str] = Field(default_factory=dict, description="类型属性")
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """验证类型名称格式"""
        if not v[0].isupper():
            raise ValueError("类型名称应以大写字母开头")
        return v


class SkillSchema(BaseModel):
    """技能定义"""
    name: str = Field(..., min_length=1)
    input: str = Field(..., description="输入类型名称")
    output: str = Field(..., description="输出类型名称")
    description: str = ""
    types: list[SkillTypeSchema] = Field(default_factory=list)
    source: SkillSourceSchema = SkillSourceSchema.LOCAL
    relations: list[RelationSchema] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class DomainSchema(BaseModel):
    """领域 Schema 定义"""
    name: str = Field(..., min_length=1)
    version: str = "1.0"
    description: str = ""
    types: list[TypeSchema] = Field(default_factory=list)
    skills: list[SkillSchema] = Field(default_factory=list)
    
    @field_validator("version")
    @classmethod
    def validate_version(cls, v: str) -> str:
        """简单版本格式验证"""
        parts = v.split(".")
        if not all(p.isdigit() for p in parts):
            raise ValueError("版本号格式应为 x.y 或 x.y.z")
        return v


class ConfigSchema(BaseModel):
    """完整配置文件 Schema"""
    domains: list[DomainSchema] = Field(default_factory=list)
    imports: list[str] = Field(default_factory=list, description="导入其他配置文件")
