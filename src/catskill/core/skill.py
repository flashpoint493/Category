"""
Skill - 技能抽象

Skill 是 CatSkill 的核心概念，它是 Morphism 的具体化。
每个 Skill 都是一个从输入类型到输出类型的态射。

Skill 来源包括:
- MCP Tool
- OpenAI Function Calling
- LangChain Tool
- 自定义 API
- 本地函数
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Callable, FrozenSet, TypeVar

from returns.result import Result, Success, Failure
from returns.maybe import Maybe, Some, Nothing

from catskill.core.category import Object, Morphism


class SkillType(Enum):
    """技能类型/语义标签"""
    QUERY = auto()      # 查询类技能
    TRANSFORM = auto()  # 转换类技能
    CONSTRAIN = auto()  # 约束类技能
    INFER = auto()      # 推理类技能
    GENERATE = auto()   # 生成类技能
    VALIDATE = auto()   # 验证类技能


class SkillSource(Enum):
    """技能来源"""
    MCP = auto()           # MCP Server Tool
    OPENAI = auto()        # OpenAI Function Calling
    LANGCHAIN = auto()     # LangChain Tool
    CUSTOM_API = auto()    # 自定义 API
    LOCAL = auto()         # 本地函数


@dataclass(frozen=True)
class SkillRelation:
    """技能间的关系声明"""
    
    class RelationType(Enum):
        AFFECTS = auto()     # 影响：A 的输出会影响 B 的行为
        DEPENDS = auto()     # 依赖：A 需要 B 先执行
        CONFLICTS = auto()   # 冲突：A 和 B 不能同时使用
        EQUIVALENT = auto()  # 等价：A 和 B 产生相同效果
    
    relation_type: RelationType
    target_skill: str  # 目标技能名称
    description: str = ""


@dataclass(frozen=True)
class Skill:
    """
    技能 - Morphism 的具体实现
    
    一个技能包含:
    - 输入类型 (source)
    - 输出类型 (target)
    - 语义标签 (skill_types)
    - 关系声明 (relations)
    - 来源信息 (source_type)
    """
    name: str
    input_type: Object      # 输入类型 = Morphism.source
    output_type: Object     # 输出类型 = Morphism.target
    description: str = ""
    
    # 语义标签
    skill_types: FrozenSet[SkillType] = field(default_factory=frozenset)
    
    # 关系声明
    relations: FrozenSet[SkillRelation] = field(default_factory=frozenset)
    
    # 来源信息
    source_type: SkillSource = SkillSource.LOCAL
    source_metadata: dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self) -> int:
        return hash((self.name, self.input_type, self.output_type))
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Skill):
            return NotImplemented
        return (
            self.name == other.name
            and self.input_type == other.input_type
            and self.output_type == other.output_type
        )
    
    def to_morphism(self) -> Morphism:
        """将 Skill 转换为 Morphism"""
        return Morphism(
            name=self.name,
            source=self.input_type,
            target=self.output_type,
            description=self.description,
            tags=frozenset(st.name for st in self.skill_types),
        )
    
    def can_chain_with(self, other: Skill) -> bool:
        """检查是否可以与另一个技能串联"""
        return self.output_type == other.input_type
    
    def conflicts_with(self, other: Skill) -> bool:
        """检查是否与另一个技能冲突"""
        for rel in self.relations:
            if (
                rel.relation_type == SkillRelation.RelationType.CONFLICTS
                and rel.target_skill == other.name
            ):
                return True
        return False
    
    def depends_on(self, other: Skill) -> bool:
        """检查是否依赖另一个技能"""
        for rel in self.relations:
            if (
                rel.relation_type == SkillRelation.RelationType.DEPENDS
                and rel.target_skill == other.name
            ):
                return True
        return False


@dataclass(frozen=True)
class SkillChain:
    """
    技能链 - 多个技能的组合
    
    对应范畴论中的态射组合:
    f: A→B, g: B→C => g∘f: A→C
    """
    skills: tuple[Skill, ...]
    
    @property
    def input_type(self) -> Object:
        """链的输入类型"""
        return self.skills[0].input_type
    
    @property
    def output_type(self) -> Object:
        """链的输出类型"""
        return self.skills[-1].output_type
    
    @property
    def name(self) -> str:
        """链的名称"""
        return " >> ".join(s.name for s in self.skills)
    
    def to_morphism(self) -> Result[Morphism, str]:
        """将技能链转换为组合态射"""
        if not self.skills:
            return Failure("空技能链无法转换为态射")
        
        result = self.skills[0].to_morphism()
        for skill in self.skills[1:]:
            compose_result = result.compose(skill.to_morphism())
            if isinstance(compose_result, Failure):
                return compose_result
            result = compose_result.unwrap()
        
        return Success(result)
    
    @classmethod
    def create(cls, *skills: Skill) -> Result[SkillChain, str]:
        """创建技能链，验证类型兼容性"""
        if not skills:
            return Failure("至少需要一个技能")
        
        # 验证相邻技能的类型兼容性
        for i in range(len(skills) - 1):
            current = skills[i]
            next_skill = skills[i + 1]
            if not current.can_chain_with(next_skill):
                return Failure(
                    f"类型不匹配: {current.name} 的输出类型 '{current.output_type.name}' "
                    f"与 {next_skill.name} 的输入类型 '{next_skill.input_type.name}' 不一致"
                )
        
        # 检查冲突
        for i, skill in enumerate(skills):
            for other in skills[i + 1:]:
                if skill.conflicts_with(other):
                    return Failure(f"技能冲突: {skill.name} 与 {other.name} 不能同时使用")
        
        return Success(cls(skills=tuple(skills)))
