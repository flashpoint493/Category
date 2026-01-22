"""
约束求解器

带约束条件的路径搜索。

注意: 这不是范畴论中的"极限 (Limit)"概念。
极限需要泛性质，这里是实用的约束过滤 + 评分排序。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

from returns.result import Result, Success, Failure

from catskill.core.category import Object
from catskill.core.skill import Skill, SkillChain
from catskill.core.constraint import (
    Constraint,
    ConstraintContext,
    ConstraintResult,
)
from catskill.engine.registry import SkillRegistry
from catskill.engine.pathfinder import PathFinder


@dataclass
class ScoredPath:
    """带分数的路径"""
    chain: SkillChain
    score: float
    constraint_results: dict[str, ConstraintResult] = field(default_factory=dict)
    
    def __lt__(self, other: ScoredPath) -> bool:
        return self.score < other.score


class ConstraintSolver:
    """
    约束求解器
    
    在 PathFinder 基础上添加约束过滤和评分：
    1. 找到所有可行路径
    2. 过滤不满足硬约束的路径
    3. 对剩余路径进行软约束评分
    4. 返回按分数排序的结果
    """
    
    def __init__(
        self, 
        registry: SkillRegistry,
        default_cost_metric: str = "steps"
    ):
        self._registry = registry
        self._finder = PathFinder(registry=registry)
        self._default_cost_metric = default_cost_metric
    
    def solve(
        self,
        source: Object,
        target: Object,
        constraints: list[Constraint],
        max_depth: int = 5,
        max_results: int = 10,
    ) -> Result[list[ScoredPath], str]:
        """
        求解满足约束的路径
        
        Args:
            source: 源类型
            target: 目标类型
            constraints: 约束列表
            max_depth: 最大搜索深度
            max_results: 最大返回数量
            
        Returns:
            按分数降序排列的路径列表
        """
        # 检查可达性
        if not self._finder.can_reach(source, target):
            return Failure(f"无法从 {source.name} 到达 {target.name}")
        
        # 获取所有路径
        all_paths = list(self._finder.find_all_paths(source, target, max_depth))
        
        if not all_paths:
            return Failure("未找到任何路径")
        
        # 过滤和评分
        scored_paths: list[ScoredPath] = []
        
        for path_result in all_paths:
            if isinstance(path_result, Failure):
                continue
                
            chain = path_result.unwrap()
            scored = self._evaluate_path(chain, constraints)
            
            if scored is not None:
                scored_paths.append(scored)
        
        if not scored_paths:
            return Failure("所有路径都不满足硬约束")
        
        # 按分数降序排序
        scored_paths.sort(key=lambda p: p.score, reverse=True)
        
        return Success(scored_paths[:max_results])
    
    def solve_best(
        self,
        source: Object,
        target: Object,
        constraints: list[Constraint],
        max_depth: int = 5,
    ) -> Result[ScoredPath, str]:
        """求解最优路径"""
        result = self.solve(source, target, constraints, max_depth, max_results=1)
        
        if isinstance(result, Failure):
            return result
        
        paths = result.unwrap()
        if not paths:
            return Failure("未找到满足约束的路径")
        
        return Success(paths[0])
    
    def _evaluate_path(
        self, 
        chain: SkillChain, 
        constraints: list[Constraint]
    ) -> ScoredPath | None:
        """
        评估路径是否满足约束
        
        Returns:
            ScoredPath 如果满足所有硬约束
            None 如果不满足任何硬约束
        """
        # 构建上下文
        context = self._build_context(chain)
        
        # 检查所有约束
        results: dict[str, ConstraintResult] = {}
        total_score = 0.0
        total_weight = 0.0
        
        for constraint in constraints:
            result = constraint.check(context)
            results[constraint.name] = result
            
            # 硬约束不满足直接返回 None
            if constraint.constraint_type == "hard" and not result.satisfied:
                return None
            
            # 累计软约束分数
            if constraint.constraint_type == "soft":
                total_score += result.score * constraint.weight
                total_weight += constraint.weight
        
        # 计算最终分数
        if total_weight > 0:
            final_score = total_score / total_weight
        else:
            final_score = 1.0  # 没有软约束时默认满分
        
        return ScoredPath(
            chain=chain,
            score=final_score,
            constraint_results=results
        )
    
    def _build_context(self, chain: SkillChain) -> ConstraintContext:
        """构建约束检查上下文"""
        # 收集路径类型
        types = [chain.input_type.name]
        for skill in chain.skills:
            types.append(skill.output_type.name)
        
        # 收集技能名
        skills = [s.name for s in chain.skills]
        
        # 计算成本
        costs = {
            "steps": float(len(chain.skills)),
        }
        
        # 累加技能的自定义成本
        for skill in chain.skills:
            if hasattr(skill, 'cost') and isinstance(skill.cost, dict):
                for metric, value in skill.cost.items():
                    costs[metric] = costs.get(metric, 0.0) + value
        
        return ConstraintContext(
            path_types=types,
            path_skills=skills,
            total_cost=costs
        )
    
    def explain(self, scored_path: ScoredPath) -> str:
        """生成路径评估解释"""
        lines = [
            f"路径: {' -> '.join(s.name for s in scored_path.chain.skills)}",
            f"总分: {scored_path.score:.2f}",
            "",
            "约束检查结果:"
        ]
        
        for name, result in scored_path.constraint_results.items():
            status = "OK" if result.satisfied else "FAIL"
            lines.append(f"  [{status}] {name}: {result.score:.2f} - {result.message}")
        
        return "\n".join(lines)
