"""
引擎模块测试

测试:
- SkillRegistry 技能注册
- PathFinder 路径发现
"""

import pytest
from returns.result import Success, Failure

from catskill.core.category import Object
from catskill.core.skill import Skill, SkillType
from catskill.engine.registry import SkillRegistry
from catskill.engine.pathfinder import PathFinder


@pytest.fixture
def sample_types():
    """示例类型"""
    return {
        "location": Object(name="Location", description="地理位置"),
        "weather": Object(name="Weather", description="天气信息"),
        "activity": Object(name="Activity", description="活动建议"),
        "outfit": Object(name="Outfit", description="穿搭建议"),
    }


@pytest.fixture
def sample_skills(sample_types):
    """示例技能"""
    t = sample_types
    return [
        Skill(
            name="get_weather",
            input_type=t["location"],
            output_type=t["weather"],
            description="根据位置获取天气",
            skill_types=frozenset({SkillType.QUERY}),
        ),
        Skill(
            name="suggest_activity",
            input_type=t["weather"],
            output_type=t["activity"],
            description="根据天气推荐活动",
            skill_types=frozenset({SkillType.INFER}),
        ),
        Skill(
            name="suggest_outfit",
            input_type=t["weather"],
            output_type=t["outfit"],
            description="根据天气推荐穿搭",
            skill_types=frozenset({SkillType.INFER}),
        ),
    ]


class TestSkillRegistry:
    """SkillRegistry 测试"""
    
    def test_register_skill(self, sample_skills):
        """测试注册技能"""
        registry = SkillRegistry()
        skill = sample_skills[0]
        
        result = registry.register_skill(skill)
        
        assert isinstance(result, Success)
        assert len(registry.skills) == 1
        assert len(registry.types) == 2  # Location + Weather
    
    def test_register_multiple_skills(self, sample_skills):
        """测试注册多个技能"""
        registry = SkillRegistry()
        
        for skill in sample_skills:
            registry.register_skill(skill)
        
        assert len(registry.skills) == 3
        assert len(registry.types) == 4  # Location, Weather, Activity, Outfit
    
    def test_get_skills_by_input(self, sample_skills, sample_types):
        """测试按输入类型查询技能"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        weather_skills = registry.get_skills_by_input(sample_types["weather"])
        
        assert len(weather_skills) == 2  # suggest_activity, suggest_outfit
    
    def test_get_skills_by_type(self, sample_skills):
        """测试按语义类型查询技能"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        query_skills = registry.get_skills_by_type(SkillType.QUERY)
        infer_skills = registry.get_skills_by_type(SkillType.INFER)
        
        assert len(query_skills) == 1
        assert len(infer_skills) == 2


class TestPathFinder:
    """PathFinder 测试"""
    
    def test_can_reach(self, sample_skills, sample_types):
        """测试可达性检查"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        finder = PathFinder(registry=registry)
        
        assert finder.can_reach(sample_types["location"], sample_types["weather"])
        assert finder.can_reach(sample_types["location"], sample_types["activity"])
        assert not finder.can_reach(sample_types["activity"], sample_types["location"])
    
    def test_find_shortest_path(self, sample_skills, sample_types):
        """测试最短路径查找"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        finder = PathFinder(registry=registry)
        
        result = finder.find_shortest_path(
            sample_types["location"],
            sample_types["activity"],
        )
        
        assert isinstance(result, Success)
        chain = result.unwrap()
        assert chain.input_type == sample_types["location"]
        assert chain.output_type == sample_types["activity"]
        assert len(chain.skills) == 2
    
    def test_find_all_paths(self, sample_skills, sample_types):
        """测试所有路径枚举"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        finder = PathFinder(registry=registry)
        
        paths = list(finder.find_all_paths(
            sample_types["location"],
            sample_types["activity"],
        ))
        
        assert len(paths) == 1  # 只有一条路径
    
    def test_get_reachable_types(self, sample_skills, sample_types):
        """测试获取可达类型"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        finder = PathFinder(registry=registry)
        
        reachable = finder.get_reachable_types(sample_types["location"])
        reachable_names = {t.name for t in reachable}
        
        assert "Weather" in reachable_names
        assert "Activity" in reachable_names
        assert "Outfit" in reachable_names
    
    def test_get_required_inputs(self, sample_skills, sample_types):
        """测试反向查询"""
        registry = SkillRegistry()
        for skill in sample_skills:
            registry.register_skill(skill)
        
        finder = PathFinder(registry=registry)
        
        required = finder.get_required_inputs(sample_types["activity"])
        required_names = {t.name for t in required}
        
        assert "Location" in required_names
        assert "Weather" in required_names
