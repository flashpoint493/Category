"""
Schema Loader - 配置文件加载器

支持从 YAML/JSON 文件加载技能配置。
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

import yaml
from returns.result import Result, Success, Failure
from returns.maybe import Maybe, Some, Nothing

from catskill.core.category import Object
from catskill.core.skill import Skill, SkillType, SkillSource, SkillRelation
from catskill.engine.registry import SkillRegistry
from catskill.schema.models import (
    ConfigSchema,
    DomainSchema,
    SkillSchema,
    TypeSchema,
    SkillTypeSchema,
    SkillSourceSchema,
    RelationTypeSchema,
)


def _map_skill_type(schema_type: SkillTypeSchema) -> SkillType:
    """映射 Schema 枚举到核心枚举"""
    mapping = {
        SkillTypeSchema.QUERY: SkillType.QUERY,
        SkillTypeSchema.TRANSFORM: SkillType.TRANSFORM,
        SkillTypeSchema.CONSTRAIN: SkillType.CONSTRAIN,
        SkillTypeSchema.INFER: SkillType.INFER,
        SkillTypeSchema.GENERATE: SkillType.GENERATE,
        SkillTypeSchema.VALIDATE: SkillType.VALIDATE,
    }
    return mapping[schema_type]


def _map_skill_source(schema_source: SkillSourceSchema) -> SkillSource:
    """映射来源枚举"""
    mapping = {
        SkillSourceSchema.MCP: SkillSource.MCP,
        SkillSourceSchema.OPENAI: SkillSource.OPENAI,
        SkillSourceSchema.LANGCHAIN: SkillSource.LANGCHAIN,
        SkillSourceSchema.CUSTOM_API: SkillSource.CUSTOM_API,
        SkillSourceSchema.LOCAL: SkillSource.LOCAL,
    }
    return mapping[schema_source]


def _map_relation_type(schema_type: RelationTypeSchema) -> SkillRelation.RelationType:
    """映射关系类型枚举"""
    mapping = {
        RelationTypeSchema.AFFECTS: SkillRelation.RelationType.AFFECTS,
        RelationTypeSchema.DEPENDS: SkillRelation.RelationType.DEPENDS,
        RelationTypeSchema.CONFLICTS: SkillRelation.RelationType.CONFLICTS,
        RelationTypeSchema.EQUIVALENT: SkillRelation.RelationType.EQUIVALENT,
    }
    return mapping[schema_type]


class SchemaLoader:
    """Schema 加载器"""
    
    def __init__(self):
        self._type_cache: dict[str, Object] = {}
    
    def load_file(self, path: Union[str, Path]) -> Result[ConfigSchema, str]:
        """从文件加载配置"""
        path = Path(path)
        
        if not path.exists():
            return Failure(f"配置文件不存在: {path}")
        
        try:
            content = path.read_text(encoding="utf-8")
            
            if path.suffix in (".yaml", ".yml"):
                data = yaml.safe_load(content)
            elif path.suffix == ".json":
                import json
                data = json.loads(content)
            else:
                return Failure(f"不支持的文件格式: {path.suffix}")
            
            config = ConfigSchema.model_validate(data)
            return Success(config)
            
        except yaml.YAMLError as e:
            return Failure(f"YAML 解析错误: {e}")
        except Exception as e:
            return Failure(f"配置加载失败: {e}")
    
    def load_string(self, content: str, format: str = "yaml") -> Result[ConfigSchema, str]:
        """从字符串加载配置"""
        try:
            if format == "yaml":
                data = yaml.safe_load(content)
            elif format == "json":
                import json
                data = json.loads(content)
            else:
                return Failure(f"不支持的格式: {format}")
            
            config = ConfigSchema.model_validate(data)
            return Success(config)
            
        except Exception as e:
            return Failure(f"配置解析失败: {e}")
    
    def build_registry(self, config: ConfigSchema) -> Result[SkillRegistry, str]:
        """从配置构建技能注册表"""
        registry = SkillRegistry()
        self._type_cache.clear()
        
        # 先处理所有类型定义
        for domain in config.domains:
            for type_schema in domain.types:
                obj = self._create_object(type_schema)
                self._type_cache[type_schema.name] = obj
        
        # 再处理所有技能定义
        for domain in config.domains:
            for skill_schema in domain.skills:
                skill_result = self._create_skill(skill_schema)
                if isinstance(skill_result, Failure):
                    return skill_result
                
                reg_result = registry.register_skill(skill_result.unwrap())
                if isinstance(reg_result, Failure):
                    return reg_result
        
        return Success(registry)
    
    def _create_object(self, type_schema: TypeSchema) -> Object:
        """从 Schema 创建 Object"""
        # 注意: 当前 Object 不支持 parent，属性转为 frozenset
        return Object(
            name=type_schema.name,
            description=type_schema.description,
            attributes=frozenset(type_schema.attributes.keys()),
        )
    
    def _create_skill(self, skill_schema: SkillSchema) -> Result[Skill, str]:
        """从 Schema 创建 Skill"""
        # 获取或创建输入类型
        input_type = self._get_or_create_type(skill_schema.input)
        output_type = self._get_or_create_type(skill_schema.output)
        
        # 映射技能类型
        skill_types = frozenset(_map_skill_type(t) for t in skill_schema.types)
        
        # 映射关系
        relations = frozenset(
            SkillRelation(
                relation_type=_map_relation_type(r.type),
                target_skill=r.target,
                description=r.description,
            )
            for r in skill_schema.relations
        )
        
        skill = Skill(
            name=skill_schema.name,
            input_type=input_type,
            output_type=output_type,
            description=skill_schema.description,
            skill_types=skill_types,
            relations=relations,
            source_type=_map_skill_source(skill_schema.source),
            source_metadata=skill_schema.metadata,
        )
        
        return Success(skill)
    
    def _get_or_create_type(self, name: str) -> Object:
        """获取或创建类型"""
        if name not in self._type_cache:
            self._type_cache[name] = Object(name=name)
        return self._type_cache[name]


def load_config(path: Union[str, Path]) -> Result[SkillRegistry, str]:
    """便捷函数：从文件加载配置并构建注册表"""
    loader = SchemaLoader()
    config_result = loader.load_file(path)
    
    if isinstance(config_result, Failure):
        return config_result
    
    return loader.build_registry(config_result.unwrap())
