"""
M2 约束系统测试
"""

import pytest
from catskill.core.category import Object
from catskill.core.skill import Skill, SkillChain
from catskill.core.constraint import (
    Constraint,
    ConstraintContext,
    ConstraintResult,
    TypeConstraint,
    SkillConstraint,
    CostConstraint,
    PreferenceConstraint,
)
from catskill.core.reversible import ReversibleSkill, InputRequirement
from catskill.engine.registry import SkillRegistry
from catskill.engine.constraint_solver import ConstraintSolver, ScoredPath
from catskill.engine.backward import BackwardReasoner, ReversibleRegistry
from returns.result import Success, Failure


# Fixtures
@pytest.fixture
def types():
    """测试类型"""
    return {
        "Location": Object(name="Location", attributes=frozenset({"city"})),
        "Coordinates": Object(name="Coordinates", attributes=frozenset({"lat", "lon"})),
        "Weather": Object(name="Weather", attributes=frozenset({"temp", "city"})),
        "Forecast": Object(name="Forecast", attributes=frozenset({"days"})),
    }


@pytest.fixture
def skills(types):
    """测试技能"""
    return {
        "geocode": Skill(
            name="geocode",
            input_type=types["Location"],
            output_type=types["Coordinates"],
        ),
        "get_weather": Skill(
            name="get_weather",
            input_type=types["Coordinates"],
            output_type=types["Weather"],
        ),
        "direct_weather": Skill(
            name="direct_weather",
            input_type=types["Location"],
            output_type=types["Weather"],
        ),
        "get_forecast": Skill(
            name="get_forecast",
            input_type=types["Weather"],
            output_type=types["Forecast"],
        ),
    }


@pytest.fixture
def registry(types, skills):
    """测试注册表"""
    reg = SkillRegistry(name="test")
    for t in types.values():
        reg.register_type(t)
    for s in skills.values():
        reg.register_skill(s)
    return reg


# === Constraint Tests ===

class TestTypeConstraint:
    """类型约束测试"""
    
    def test_required_types_satisfied(self):
        """必需类型存在"""
        constraint = TypeConstraint(
            name="require_coords",
            required_types=frozenset({"Coordinates"}),
        )
        context = ConstraintContext(
            path_types=["Location", "Coordinates", "Weather"],
            path_skills=["geocode", "get_weather"],
        )
        result = constraint.check(context)
        assert result.satisfied
        assert result.score == 1.0
    
    def test_required_types_missing(self):
        """必需类型缺失"""
        constraint = TypeConstraint(
            name="require_coords",
            required_types=frozenset({"Coordinates"}),
        )
        context = ConstraintContext(
            path_types=["Location", "Weather"],
            path_skills=["direct_weather"],
        )
        result = constraint.check(context)
        assert not result.satisfied
        assert "Coordinates" in result.message
    
    def test_excluded_types_present(self):
        """禁止类型存在"""
        constraint = TypeConstraint(
            name="no_coords",
            excluded_types=frozenset({"Coordinates"}),
        )
        context = ConstraintContext(
            path_types=["Location", "Coordinates", "Weather"],
            path_skills=["geocode", "get_weather"],
        )
        result = constraint.check(context)
        assert not result.satisfied


class TestSkillConstraint:
    """技能约束测试"""
    
    def test_required_skills_satisfied(self):
        """必需技能存在"""
        constraint = SkillConstraint(
            name="require_geocode",
            required_skills=frozenset({"geocode"}),
        )
        context = ConstraintContext(
            path_types=["Location", "Coordinates"],
            path_skills=["geocode"],
        )
        result = constraint.check(context)
        assert result.satisfied
    
    def test_excluded_skills_present(self):
        """禁止技能存在"""
        constraint = SkillConstraint(
            name="no_direct",
            excluded_skills=frozenset({"direct_weather"}),
        )
        context = ConstraintContext(
            path_types=["Location", "Weather"],
            path_skills=["direct_weather"],
        )
        result = constraint.check(context)
        assert not result.satisfied


class TestCostConstraint:
    """成本约束测试"""
    
    def test_under_limit(self):
        """成本在限制内"""
        constraint = CostConstraint(
            name="max_steps",
            max_cost=3,
            cost_metric="steps",
        )
        context = ConstraintContext(
            path_types=["A", "B", "C"],
            path_skills=["s1", "s2"],
            total_cost={"steps": 2.0},
        )
        result = constraint.check(context)
        assert result.satisfied
    
    def test_over_limit(self):
        """成本超限"""
        constraint = CostConstraint(
            name="max_steps",
            max_cost=2,
            cost_metric="steps",
        )
        context = ConstraintContext(
            path_types=["A", "B", "C", "D"],
            path_skills=["s1", "s2", "s3"],
            total_cost={"steps": 3.0},
        )
        result = constraint.check(context)
        assert not result.satisfied


class TestPreferenceConstraint:
    """偏好约束测试"""
    
    def test_preference_scoring(self):
        """偏好评分"""
        constraint = PreferenceConstraint(
            name="prefer_geocode",
            preferred_skills=frozenset({"geocode", "validate"}),
        )
        context = ConstraintContext(
            path_types=["Location", "Coordinates"],
            path_skills=["geocode"],
        )
        result = constraint.check(context)
        assert result.satisfied  # 偏好总是满足
        assert result.score == 0.5  # 匹配 1/2 个偏好


# === ConstraintSolver Tests ===

class TestConstraintSolver:
    """约束求解器测试"""
    
    def test_solve_with_hard_constraint(self, registry, types):
        """硬约束求解"""
        solver = ConstraintSolver(registry)
        
        # 要求必须经过 Coordinates
        constraints = [
            TypeConstraint(
                name="require_coords",
                required_types=frozenset({"Coordinates"}),
                constraint_type="hard",
            )
        ]
        
        result = solver.solve(
            source=types["Location"],
            target=types["Weather"],
            constraints=constraints,
        )
        
        assert isinstance(result, Success)
        paths = result.unwrap()
        
        # 只有经过 Coordinates 的路径
        for scored in paths:
            assert "Coordinates" in [s.output_type.name for s in scored.chain.skills] or \
                   "Coordinates" in [s.input_type.name for s in scored.chain.skills]
    
    def test_solve_with_soft_constraint(self, registry, types):
        """软约束排序"""
        solver = ConstraintSolver(registry)
        
        # 偏好短路径
        constraints = [
            CostConstraint(
                name="prefer_short",
                max_cost=10,
                cost_metric="steps",
                constraint_type="soft",
            )
        ]
        
        result = solver.solve(
            source=types["Location"],
            target=types["Weather"],
            constraints=constraints,
        )
        
        assert isinstance(result, Success)
        paths = result.unwrap()
        
        # 分数应该是降序
        scores = [p.score for p in paths]
        assert scores == sorted(scores, reverse=True)
    
    def test_solve_no_valid_path(self, registry, types):
        """无有效路径"""
        solver = ConstraintSolver(registry)
        
        # 同时要求经过和避开同一类型（矛盾）
        constraints = [
            TypeConstraint(
                name="require_coords",
                required_types=frozenset({"Coordinates"}),
            ),
            TypeConstraint(
                name="exclude_coords",
                excluded_types=frozenset({"Coordinates"}),
            ),
        ]
        
        result = solver.solve(
            source=types["Location"],
            target=types["Weather"],
            constraints=constraints,
        )
        
        # direct_weather 不经过 Coordinates，但被排除
        # geocode + get_weather 经过 Coordinates，但也被排除
        assert isinstance(result, Failure)


# === ReversibleSkill Tests ===

class TestReversibleSkill:
    """可逆技能测试"""
    
    def test_create_reversible(self, types):
        """创建可逆技能"""
        forward = Skill(
            name="geocode",
            input_type=types["Location"],
            output_type=types["Coordinates"],
        )
        backward = Skill(
            name="reverse_geocode",
            input_type=types["Coordinates"],
            output_type=types["Location"],
        )
        
        rev = ReversibleSkill(
            forward=forward,
            backward=backward,
            confidence=0.9,
        )
        
        assert rev.source_type == types["Location"]
        assert rev.target_type == types["Coordinates"]
        assert rev.confidence == 0.9
    
    def test_type_mismatch(self, types):
        """类型不匹配"""
        forward = Skill(
            name="geocode",
            input_type=types["Location"],
            output_type=types["Coordinates"],
        )
        backward = Skill(
            name="bad_reverse",
            input_type=types["Weather"],  # 错误类型
            output_type=types["Location"],
        )
        
        with pytest.raises(ValueError):
            ReversibleSkill(forward=forward, backward=backward)
    
    def test_invalid_confidence(self, types):
        """无效置信度"""
        forward = Skill(
            name="geocode",
            input_type=types["Location"],
            output_type=types["Coordinates"],
        )
        backward = Skill(
            name="reverse_geocode",
            input_type=types["Coordinates"],
            output_type=types["Location"],
        )
        
        with pytest.raises(ValueError):
            ReversibleSkill(forward=forward, backward=backward, confidence=1.5)


# === BackwardReasoner Tests ===

class TestBackwardReasoner:
    """反向推理器测试"""
    
    def test_infer_simple(self, registry, types):
        """简单反向推理"""
        reasoner = BackwardReasoner(registry)
        
        result = reasoner.infer_inputs(
            target=types["Weather"],
            target_constraints={"city": "北京"},
        )
        
        assert isinstance(result, Success)
        requirements = result.unwrap()
        assert len(requirements) >= 1
    
    def test_infer_with_reversible(self, registry, types):
        """使用可逆技能反推"""
        # 创建可逆技能
        forward = Skill(
            name="geocode",
            input_type=types["Location"],
            output_type=types["Coordinates"],
        )
        backward = Skill(
            name="reverse_geocode",
            input_type=types["Coordinates"],
            output_type=types["Location"],
        )
        rev = ReversibleSkill(forward=forward, backward=backward, confidence=0.9)
        
        reasoner = BackwardReasoner(registry)
        reasoner.register_reversible(rev)
        
        result = reasoner.infer_inputs(
            target=types["Coordinates"],
            target_constraints={"lat": 39.9, "lon": 116.4},
        )
        
        assert isinstance(result, Success)


class TestInputRequirement:
    """输入需求测试"""
    
    def test_merge_compatible(self):
        """合并兼容需求"""
        req1 = InputRequirement(
            type_name="Location",
            required_fields={"city": "北京"},
            optional_fields={},
        )
        req2 = InputRequirement(
            type_name="Location",
            required_fields={"country": "中国"},
            optional_fields={},
        )
        
        result = req1.merge(req2)
        assert isinstance(result, Success)
        merged = result.unwrap()
        assert merged.required_fields == {"city": "北京", "country": "中国"}
    
    def test_merge_conflict(self):
        """合并冲突需求"""
        req1 = InputRequirement(
            type_name="Location",
            required_fields={"city": "北京"},
            optional_fields={},
        )
        req2 = InputRequirement(
            type_name="Location",
            required_fields={"city": "上海"},  # 冲突
            optional_fields={},
        )
        
        result = req1.merge(req2)
        assert isinstance(result, Failure)
    
    def test_merge_type_mismatch(self):
        """合并类型不匹配"""
        req1 = InputRequirement(
            type_name="Location",
            required_fields={},
            optional_fields={},
        )
        req2 = InputRequirement(
            type_name="Weather",  # 不同类型
            required_fields={},
            optional_fields={},
        )
        
        result = req1.merge(req2)
        assert isinstance(result, Failure)
