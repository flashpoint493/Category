"""
核心模块测试

测试范畴论抽象的正确性:
- Object 的创建和比较
- Morphism 的组合律
- Category 的基本操作
"""

import pytest
from returns.result import Success, Failure

from catskill.core.category import Object, Morphism, Category, identity
from catskill.core.skill import Skill, SkillType, SkillChain


class TestObject:
    """Object 测试"""
    
    def test_create_object(self):
        """测试对象创建"""
        obj = Object(name="Location", description="地理位置")
        assert obj.name == "Location"
        assert obj.description == "地理位置"
    
    def test_object_equality(self):
        """测试对象相等性"""
        obj1 = Object(name="Location")
        obj2 = Object(name="Location")
        obj3 = Object(name="Weather")
        
        assert obj1 == obj2
        assert obj1 != obj3
    
    def test_object_hash(self):
        """测试对象可哈希"""
        obj1 = Object(name="Location")
        obj2 = Object(name="Location")
        
        s = {obj1, obj2}
        assert len(s) == 1
    
    def test_subtype_check(self):
        """测试子类型检查"""
        parent = Object(name="Location", attributes=frozenset({"lat", "lon"}))
        child = Object(name="City", attributes=frozenset({"lat", "lon", "name", "country"}))
        
        assert child.is_subtype_of(parent)
        assert not parent.is_subtype_of(child)


class TestMorphism:
    """Morphism 测试"""
    
    def test_create_morphism(self):
        """测试态射创建"""
        source = Object(name="Location")
        target = Object(name="Weather")
        
        m = Morphism(name="get_weather", source=source, target=target)
        
        assert m.name == "get_weather"
        assert m.source == source
        assert m.target == target
    
    def test_morphism_composition(self):
        """测试态射组合"""
        a = Object(name="A")
        b = Object(name="B")
        c = Object(name="C")
        
        f = Morphism(name="f", source=a, target=b)
        g = Morphism(name="g", source=b, target=c)
        
        result = f.compose(g)
        
        assert isinstance(result, Success)
        composed = result.unwrap()
        assert composed.source == a
        assert composed.target == c
    
    def test_morphism_composition_type_mismatch(self):
        """测试类型不匹配的组合"""
        a = Object(name="A")
        b = Object(name="B")
        c = Object(name="C")
        
        f = Morphism(name="f", source=a, target=b)
        g = Morphism(name="g", source=c, target=a)  # 类型不匹配
        
        result = f.compose(g)
        
        assert isinstance(result, Failure)
    
    def test_identity_morphism(self):
        """测试单位态射"""
        a = Object(name="A")
        id_a = identity(a)
        
        assert id_a.source == a
        assert id_a.target == a


class TestCategory:
    """Category 测试"""
    
    def test_add_object(self):
        """测试添加对象"""
        cat = Category(name="test")
        obj = Object(name="A")
        
        result = cat.add_object(obj)
        
        assert isinstance(result, Success)
        assert len(cat.objects) == 1
    
    def test_add_duplicate_object(self):
        """测试添加重复对象"""
        cat = Category(name="test")
        obj = Object(name="A")
        
        cat.add_object(obj)
        result = cat.add_object(obj)
        
        assert isinstance(result, Failure)
    
    def test_add_morphism(self):
        """测试添加态射"""
        cat = Category(name="test")
        a = Object(name="A")
        b = Object(name="B")
        
        cat.add_object(a)
        cat.add_object(b)
        
        m = Morphism(name="f", source=a, target=b)
        result = cat.add_morphism(m)
        
        assert isinstance(result, Success)
        assert len(cat.morphisms) == 1


class TestSkill:
    """Skill 测试"""
    
    def test_create_skill(self):
        """测试技能创建"""
        input_type = Object(name="Location")
        output_type = Object(name="Weather")
        
        skill = Skill(
            name="get_weather",
            input_type=input_type,
            output_type=output_type,
            description="获取天气信息",
            skill_types=frozenset({SkillType.QUERY}),
        )
        
        assert skill.name == "get_weather"
        assert skill.input_type == input_type
        assert skill.output_type == output_type
        assert SkillType.QUERY in skill.skill_types
    
    def test_skill_to_morphism(self):
        """测试技能转态射"""
        input_type = Object(name="Location")
        output_type = Object(name="Weather")
        
        skill = Skill(
            name="get_weather",
            input_type=input_type,
            output_type=output_type,
        )
        
        morphism = skill.to_morphism()
        
        assert morphism.source == input_type
        assert morphism.target == output_type
    
    def test_skill_chain_creation(self):
        """测试技能链创建"""
        a = Object(name="A")
        b = Object(name="B")
        c = Object(name="C")
        
        skill1 = Skill(name="s1", input_type=a, output_type=b)
        skill2 = Skill(name="s2", input_type=b, output_type=c)
        
        result = SkillChain.create(skill1, skill2)
        
        assert isinstance(result, Success)
        chain = result.unwrap()
        assert chain.input_type == a
        assert chain.output_type == c
    
    def test_skill_chain_type_mismatch(self):
        """测试类型不匹配的技能链"""
        a = Object(name="A")
        b = Object(name="B")
        c = Object(name="C")
        
        skill1 = Skill(name="s1", input_type=a, output_type=b)
        skill2 = Skill(name="s2", input_type=c, output_type=a)  # 类型不匹配
        
        result = SkillChain.create(skill1, skill2)
        
        assert isinstance(result, Failure)
