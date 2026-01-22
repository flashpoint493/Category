"""
SkillRegistry - 技能注册表

管理所有已注册的技能，并维护底层的 Category 结构。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

from returns.result import Result, Success, Failure
from returns.maybe import Maybe, Some, Nothing

from catskill.core.category import Category, Object, Morphism
from catskill.core.skill import Skill, SkillType


@dataclass
class SkillRegistry:
    """
    技能注册表
    
    负责:
    - 注册技能
    - 维护类型系统（Objects）
    - 维护技能图（Morphisms）
    - 提供技能查询接口
    """
    name: str = "default"
    _category: Category = field(default_factory=lambda: Category(name="skills"))
    _skills: dict[str, Skill] = field(default_factory=dict)
    _types: dict[str, Object] = field(default_factory=dict)
    
    def register_type(self, obj: Object) -> Result[Object, str]:
        """注册一个类型（对象）"""
        if obj.name in self._types:
            # 如果已存在相同名称的类型，检查是否一致
            existing = self._types[obj.name]
            if existing != obj:
                return Failure(f"类型 '{obj.name}' 已存在但定义不同")
            return Success(existing)
        
        result = self._category.add_object(obj)
        if isinstance(result, Success):
            self._types[obj.name] = obj
        return result
    
    def register_skill(self, skill: Skill) -> Result[Skill, str]:
        """
        注册一个技能
        
        会自动:
        1. 注册输入/输出类型
        2. 创建对应的态射
        """
        if skill.name in self._skills:
            return Failure(f"技能 '{skill.name}' 已存在")
        
        # 注册输入类型
        input_result = self.register_type(skill.input_type)
        if isinstance(input_result, Failure):
            return input_result
        
        # 注册输出类型
        output_result = self.register_type(skill.output_type)
        if isinstance(output_result, Failure):
            return output_result
        
        # 创建并添加态射
        morphism = skill.to_morphism()
        morphism_result = self._category.add_morphism(morphism)
        if isinstance(morphism_result, Failure):
            return Failure(f"添加态射失败: {morphism_result.failure()}")
        
        self._skills[skill.name] = skill
        return Success(skill)
    
    def get_skill(self, name: str) -> Maybe[Skill]:
        """获取技能"""
        if name in self._skills:
            return Some(self._skills[name])
        return Nothing
    
    def get_type(self, name: str) -> Maybe[Object]:
        """获取类型"""
        return self._category.get_object(name)
    
    def get_skills_by_input(self, input_type: Object) -> list[Skill]:
        """获取所有接受指定输入类型的技能"""
        return [
            skill for skill in self._skills.values()
            if skill.input_type == input_type
        ]
    
    def get_skills_by_output(self, output_type: Object) -> list[Skill]:
        """获取所有产出指定输出类型的技能"""
        return [
            skill for skill in self._skills.values()
            if skill.output_type == output_type
        ]
    
    def get_skills_by_type(self, skill_type: SkillType) -> list[Skill]:
        """获取所有具有指定语义类型的技能"""
        return [
            skill for skill in self._skills.values()
            if skill_type in skill.skill_types
        ]
    
    @property
    def skills(self) -> list[Skill]:
        """所有已注册的技能"""
        return list(self._skills.values())
    
    @property
    def types(self) -> list[Object]:
        """所有已注册的类型"""
        return list(self._types.values())
    
    @property
    def category(self) -> Category:
        """底层范畴结构"""
        return self._category
    
    def get_all_skills(self) -> list[Skill]:
        """获取所有技能（供 CLI 使用）"""
        return list(self._skills.values())
    
    def get_type_by_name(self, name: str) -> Object | None:
        """按名称获取类型"""
        return self._types.get(name)
    
    def __iter__(self) -> Iterator[Skill]:
        return iter(self._skills.values())
    
    def __len__(self) -> int:
        return len(self._skills)
