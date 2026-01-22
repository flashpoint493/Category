"""
PathFinder - 路径发现算法

基于 networkx 实现技能图的路径搜索。
自动发现从源类型到目标类型的所有可行技能组合。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

import networkx as nx
from returns.result import Result, Success, Failure
from returns.maybe import Maybe, Some, Nothing

from catskill.core.category import Object
from catskill.core.skill import Skill, SkillChain
from catskill.engine.registry import SkillRegistry


@dataclass
class PathFinder:
    """
    路径发现器
    
    使用 networkx 构建技能图，实现:
    - 可达性分析
    - 最短路径搜索
    - 所有路径枚举
    """
    registry: SkillRegistry
    _graph: nx.DiGraph = field(default_factory=nx.DiGraph)
    _built: bool = False
    
    def _build_graph(self) -> None:
        """构建技能图"""
        if self._built:
            return
        
        self._graph.clear()
        
        # 添加所有类型作为节点
        for obj in self.registry.types:
            self._graph.add_node(obj.name, object=obj)
        
        # 添加所有技能作为边
        for skill in self.registry.skills:
            self._graph.add_edge(
                skill.input_type.name,
                skill.output_type.name,
                skill=skill,
                name=skill.name,
            )
        
        self._built = True
    
    def rebuild(self) -> None:
        """重建图（当注册表变化时调用）"""
        self._built = False
        self._build_graph()
    
    def can_reach(self, source: Object, target: Object) -> bool:
        """检查是否存在从 source 到 target 的路径"""
        self._build_graph()
        
        if source.name not in self._graph or target.name not in self._graph:
            return False
        
        return nx.has_path(self._graph, source.name, target.name)
    
    def find_shortest_path(
        self, 
        source: Object, 
        target: Object
    ) -> Result[SkillChain, str]:
        """
        查找从 source 到 target 的最短路径
        
        返回技能链（按执行顺序）
        """
        self._build_graph()
        
        if source.name not in self._graph:
            return Failure(f"源类型 '{source.name}' 不在注册表中")
        if target.name not in self._graph:
            return Failure(f"目标类型 '{target.name}' 不在注册表中")
        
        try:
            # 获取最短路径的节点序列
            path_nodes = nx.shortest_path(self._graph, source.name, target.name)
        except nx.NetworkXNoPath:
            return Failure(f"没有从 '{source.name}' 到 '{target.name}' 的路径")
        
        # 提取路径上的技能
        skills: list[Skill] = []
        for i in range(len(path_nodes) - 1):
            edge_data = self._graph.get_edge_data(path_nodes[i], path_nodes[i + 1])
            if edge_data and "skill" in edge_data:
                skills.append(edge_data["skill"])
        
        return SkillChain.create(*skills)
    
    def find_all_paths(
        self,
        source: Object,
        target: Object,
        max_depth: int = 5,
    ) -> Iterator[Result[SkillChain, str]]:
        """
        查找从 source 到 target 的所有路径
        
        Args:
            source: 源类型
            target: 目标类型
            max_depth: 最大搜索深度（防止组合爆炸）
        
        Yields:
            技能链结果
        """
        self._build_graph()
        
        if source.name not in self._graph or target.name not in self._graph:
            return
        
        try:
            # 枚举所有简单路径
            all_paths = nx.all_simple_paths(
                self._graph,
                source.name,
                target.name,
                cutoff=max_depth,
            )
            
            for path_nodes in all_paths:
                skills: list[Skill] = []
                valid = True
                
                for i in range(len(path_nodes) - 1):
                    edge_data = self._graph.get_edge_data(path_nodes[i], path_nodes[i + 1])
                    if edge_data and "skill" in edge_data:
                        skills.append(edge_data["skill"])
                    else:
                        valid = False
                        break
                
                if valid and skills:
                    yield SkillChain.create(*skills)
                    
        except nx.NetworkXError:
            return
    
    def get_reachable_types(self, source: Object) -> list[Object]:
        """获取从 source 可达的所有类型"""
        self._build_graph()
        
        if source.name not in self._graph:
            return []
        
        reachable_names = nx.descendants(self._graph, source.name)
        return [
            self._graph.nodes[name]["object"]
            for name in reachable_names
            if "object" in self._graph.nodes[name]
        ]
    
    def get_required_inputs(self, target: Object) -> list[Object]:
        """获取能到达 target 的所有类型（反向查询）"""
        self._build_graph()
        
        if target.name not in self._graph:
            return []
        
        ancestor_names = nx.ancestors(self._graph, target.name)
        return [
            self._graph.nodes[name]["object"]
            for name in ancestor_names
            if "object" in self._graph.nodes[name]
        ]
    
    @property
    def graph(self) -> nx.DiGraph:
        """获取底层图结构"""
        self._build_graph()
        return self._graph
