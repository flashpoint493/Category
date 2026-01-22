"""
范畴论核心抽象

Category（范畴）= Objects（对象）+ Morphisms（态射）+ 组合律 + 单位律

在 CatSkill 中:
- Object 对应数据类型（技能的输入/输出类型）
- Morphism 对应技能/转换（从 A 类型到 B 类型的操作）
- 组合对应技能串联（A→B + B→C = A→C）
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, TypeVar, Callable, FrozenSet, Mapping
from abc import ABC, abstractmethod

from returns.result import Result, Success, Failure
from returns.maybe import Maybe, Some, Nothing

# 类型变量
A = TypeVar("A")  # 源对象类型
B = TypeVar("B")  # 目标对象类型
C = TypeVar("C")  # 中间对象类型


@dataclass(frozen=True)
class Object:
    """
    范畴中的对象 - 对应数据类型
    
    在 CatSkill 中，Object 表示技能的输入/输出类型。
    使用 frozen=True 保证不可变性。
    """
    name: str
    description: str = ""
    # 类型的属性/字段（用于结构化类型匹配）
    attributes: FrozenSet[str] = field(default_factory=frozenset)
    # 语义标签（用于语义匹配）
    tags: FrozenSet[str] = field(default_factory=frozenset)
    
    def __hash__(self) -> int:
        return hash(self.name)
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Object):
            return NotImplemented
        return self.name == other.name
    
    def is_subtype_of(self, other: Object) -> bool:
        """
        检查 self 是否是 other 的子类型
        子类型需要包含父类型的所有属性
        """
        return self.attributes >= other.attributes


@dataclass(frozen=True)
class Morphism(Generic[A, B]):
    """
    范畴中的态射 - 对应技能/转换
    
    态射是从源对象到目标对象的映射。
    在 CatSkill 中，每个技能都是一个态射。
    
    核心性质:
    - 可组合: f: A→B, g: B→C => g∘f: A→C
    - 有单位元: id_A: A→A，对任意 f: A→B，有 f∘id_A = f = id_B∘f
    """
    name: str
    source: Object  # 域（输入类型）
    target: Object  # 余域（输出类型）
    description: str = ""
    # 语义标签
    tags: FrozenSet[str] = field(default_factory=frozenset)
    
    def __hash__(self) -> int:
        return hash((self.name, self.source, self.target))
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Morphism):
            return NotImplemented
        return (
            self.name == other.name
            and self.source == other.source
            and self.target == other.target
        )
    
    def can_compose_with(self, other: Morphism[B, C]) -> bool:
        """检查是否可以与另一个态射组合 (self 先执行)"""
        return self.target == other.source
    
    def compose(self, other: Morphism[B, C]) -> Result[Morphism[A, C], str]:
        """
        态射组合: self: A→B, other: B→C => result: A→C
        
        组合律确保: (h∘g)∘f = h∘(g∘f)
        """
        if not self.can_compose_with(other):
            return Failure(
                f"类型不匹配: {self.name}的输出类型 '{self.target.name}' "
                f"与 {other.name}的输入类型 '{other.source.name}' 不一致"
            )
        
        composed = Morphism(
            name=f"{self.name} >> {other.name}",
            source=self.source,
            target=other.target,
            description=f"组合: {self.description} → {other.description}",
            tags=self.tags | other.tags,
        )
        return Success(composed)


def identity(obj: Object) -> Morphism[A, A]:
    """
    单位态射: id_A: A→A
    
    对任意态射 f: A→B:
    - f ∘ id_A = f
    - id_B ∘ f = f
    """
    return Morphism(
        name=f"id_{obj.name}",
        source=obj,
        target=obj,
        description=f"{obj.name} 的单位态射",
    )


@dataclass
class Category:
    """
    范畴 = 对象集合 + 态射集合 + 组合操作
    
    范畴需要满足:
    1. 组合律: (h∘g)∘f = h∘(g∘f)
    2. 单位律: f∘id = f = id∘f
    """
    name: str
    description: str = ""
    _objects: dict[str, Object] = field(default_factory=dict)
    _morphisms: dict[str, Morphism] = field(default_factory=dict)
    
    def add_object(self, obj: Object) -> Result[Object, str]:
        """添加对象到范畴"""
        if obj.name in self._objects:
            return Failure(f"对象 '{obj.name}' 已存在")
        self._objects[obj.name] = obj
        return Success(obj)
    
    def add_morphism(self, morphism: Morphism) -> Result[Morphism, str]:
        """添加态射到范畴"""
        # 检查源和目标对象是否在范畴中
        if morphism.source.name not in self._objects:
            return Failure(f"源对象 '{morphism.source.name}' 不在范畴中")
        if morphism.target.name not in self._objects:
            return Failure(f"目标对象 '{morphism.target.name}' 不在范畴中")
        
        key = f"{morphism.source.name}->{morphism.target.name}:{morphism.name}"
        if key in self._morphisms:
            return Failure(f"态射 '{morphism.name}' 已存在")
        
        self._morphisms[key] = morphism
        return Success(morphism)
    
    def get_object(self, name: str) -> Maybe[Object]:
        """获取对象"""
        if name in self._objects:
            return Some(self._objects[name])
        return Nothing
    
    def get_morphisms_from(self, source: Object) -> list[Morphism]:
        """获取从指定对象出发的所有态射"""
        return [m for m in self._morphisms.values() if m.source == source]
    
    def get_morphisms_to(self, target: Object) -> list[Morphism]:
        """获取到达指定对象的所有态射"""
        return [m for m in self._morphisms.values() if m.target == target]
    
    def find_morphism(self, source: Object, target: Object) -> Maybe[Morphism]:
        """查找从 source 到 target 的直接态射"""
        for m in self._morphisms.values():
            if m.source == source and m.target == target:
                return Some(m)
        return Nothing
    
    @property
    def objects(self) -> list[Object]:
        """所有对象"""
        return list(self._objects.values())
    
    @property
    def morphisms(self) -> list[Morphism]:
        """所有态射"""
        return list(self._morphisms.values())
