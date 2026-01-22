"""
CatSkill CLI 主入口

使用 Typer 构建命令行界面。
"""

from typing import Optional
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

app = typer.Typer(
    name="catskill",
    help="基于范畴论的 AI 技能组合引擎",
    no_args_is_help=True,
)
console = Console(force_terminal=True)

# Windows 兼容符号
OK = "[green]OK[/green]"
FAIL = "[red]FAIL[/red]"


@app.command()
def version():
    """显示版本信息"""
    from catskill import __version__
    console.print(f"[bold blue]CatSkill[/bold blue] v{__version__}")


@app.command()
def info():
    """显示项目信息"""
    from catskill import __version__
    
    console.print(Panel.fit(
        "[bold]CatSkill[/bold] - 基于范畴论的 AI 技能组合引擎\n\n"
        "让 AI 理解'技能之间如何协作'而非仅仅'调用什么技能'",
        title="About",
        border_style="blue",
    ))
    
    table = Table(show_header=True, header_style="bold")
    table.add_column("特性", style="cyan")
    table.add_column("说明")
    
    table.add_row("自动路径发现", "不用手动编排，自动找到从 A 到 B 的所有可行技能组合")
    table.add_row("编译期类型检查", "组合错误在开发时发现，而非运行时")
    table.add_row("双向推理", "支持从结果反推输入条件")
    table.add_row("多约束求解", "同时满足多个条件，自动找最优解")
    table.add_row("声明式 Schema", "新领域接入无需改代码，只需写配置")
    
    console.print(table)


@app.command()
def validate(
    config: Path = typer.Argument(
        ...,
        help="配置文件路径 (YAML/JSON)",
        exists=True,
    ),
):
    """验证技能配置文件"""
    from catskill.schema import SchemaLoader
    from returns.result import Failure
    
    console.print(f"[yellow]验证配置文件:[/yellow] {config}")
    
    loader = SchemaLoader()
    result = loader.load_file(config)
    
    if isinstance(result, Failure):
        console.print(f"{FAIL} 验证失败: {result.failure()}")
        raise typer.Exit(1)
    
    config_obj = result.unwrap()
    
    # 显示统计信息
    total_types = sum(len(d.types) for d in config_obj.domains)
    total_skills = sum(len(d.skills) for d in config_obj.domains)
    
    console.print(f"{OK} 配置文件格式正确")
    console.print(f"  域: {len(config_obj.domains)}")
    console.print(f"  类型: {total_types}")
    console.print(f"  技能: {total_skills}")


@app.command()
def graph(
    config: Path = typer.Option(
        ...,
        "--config", "-c",
        help="配置文件路径",
        exists=True,
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output", "-o", 
        help="输出文件路径 (支持 .png/.svg/.dot)",
    ),
    format: str = typer.Option(
        "text",
        "--format", "-f",
        help="输出格式: text, dot, mermaid",
    ),
):
    """可视化技能图"""
    from catskill.schema import load_config
    from returns.result import Failure
    
    result = load_config(config)
    if isinstance(result, Failure):
        console.print(f"{FAIL} 加载失败: {result.failure()}")
        raise typer.Exit(1)
    
    registry = result.unwrap()
    
    if format == "text":
        # 文本格式输出
        table = Table(title="技能图", show_header=True, header_style="bold")
        table.add_column("技能", style="cyan")
        table.add_column("输入", style="green")
        table.add_column("输出", style="yellow")
        
        for skill in registry.get_all_skills():
            table.add_row(skill.name, skill.input_type.name, skill.output_type.name)
        
        console.print(table)
        
    elif format == "mermaid":
        # Mermaid 格式
        lines = ["graph LR"]
        for skill in registry.get_all_skills():
            lines.append(f"    {skill.input_type.name} -->|{skill.name}| {skill.output_type.name}")
        
        mermaid_code = "\n".join(lines)
        
        if output:
            output.write_text(mermaid_code)
            console.print(f"{OK} Mermaid 图已保存到 {output}")
        else:
            console.print(Panel(mermaid_code, title="Mermaid", border_style="blue"))
            
    elif format == "dot":
        # DOT 格式 (Graphviz)
        lines = [
            "digraph SkillGraph {",
            "    rankdir=LR;",
            "    node [shape=box];",
        ]
        for skill in registry.get_all_skills():
            lines.append(f'    "{skill.input_type.name}" -> "{skill.output_type.name}" [label="{skill.name}"];')
        lines.append("}")
        
        dot_code = "\n".join(lines)
        
        if output:
            output.write_text(dot_code)
            console.print(f"{OK} DOT 图已保存到 {output}")
        else:
            console.print(Panel(dot_code, title="DOT", border_style="blue"))
    else:
        console.print(f"{FAIL} 不支持的格式: {format}")
        raise typer.Exit(1)


@app.command()
def find_path(
    source: str = typer.Argument(..., help="源类型名称"),
    target: str = typer.Argument(..., help="目标类型名称"),
    config: Path = typer.Option(
        ...,
        "--config", "-c",
        help="配置文件路径",
        exists=True,
    ),
    all_paths: bool = typer.Option(
        False,
        "--all", "-a",
        help="显示所有路径",
    ),
    max_depth: int = typer.Option(
        5,
        "--max-depth", "-d",
        help="最大搜索深度",
    ),
    require_type: Optional[list[str]] = typer.Option(
        None,
        "--require-type", "-rt",
        help="必须经过的类型 (可多次指定)",
    ),
    exclude_type: Optional[list[str]] = typer.Option(
        None,
        "--exclude-type", "-et",
        help="必须避开的类型 (可多次指定)",
    ),
    require_skill: Optional[list[str]] = typer.Option(
        None,
        "--require-skill", "-rs",
        help="必须使用的技能 (可多次指定)",
    ),
    exclude_skill: Optional[list[str]] = typer.Option(
        None,
        "--exclude-skill", "-es",
        help="必须避开的技能 (可多次指定)",
    ),
    max_steps: Optional[int] = typer.Option(
        None,
        "--max-steps", "-ms",
        help="最大步数限制",
    ),
):
    """查找从源类型到目标类型的技能路径 (支持约束)"""
    from catskill.schema import load_config
    from catskill.engine import PathFinder, ConstraintSolver
    from catskill.core import TypeConstraint, SkillConstraint, CostConstraint
    from returns.result import Failure
    
    console.print(f"[yellow]查找路径:[/yellow] {source} -> {target}")
    
    # 加载配置
    result = load_config(config)
    if isinstance(result, Failure):
        console.print(f"{FAIL} 加载失败: {result.failure()}")
        raise typer.Exit(1)
    
    registry = result.unwrap()
    
    # 获取类型对象
    source_obj = registry.get_type_by_name(source)
    target_obj = registry.get_type_by_name(target)
    
    if source_obj is None:
        console.print(f"{FAIL} 未找到类型: {source}")
        raise typer.Exit(1)
    if target_obj is None:
        console.print(f"{FAIL} 未找到类型: {target}")
        raise typer.Exit(1)
    
    # 构建约束列表
    constraints = []
    
    if require_type or exclude_type:
        constraints.append(TypeConstraint(
            name="type_constraint",
            required_types=frozenset(require_type or []),
            excluded_types=frozenset(exclude_type or []),
        ))
    
    if require_skill or exclude_skill:
        constraints.append(SkillConstraint(
            name="skill_constraint",
            required_skills=frozenset(require_skill or []),
            excluded_skills=frozenset(exclude_skill or []),
        ))
    
    if max_steps:
        constraints.append(CostConstraint(
            name="step_limit",
            max_cost=float(max_steps),
            cost_metric="steps",
        ))
    
    # 有约束时使用 ConstraintSolver，否则使用 PathFinder
    if constraints:
        console.print(f"[dim]约束: {len(constraints)} 条[/dim]")
        solver = ConstraintSolver(registry)
        
        if all_paths:
            solve_result = solver.solve(
                source=source_obj,
                target=target_obj,
                constraints=constraints,
                max_depth=max_depth,
                max_results=20,
            )
            
            if isinstance(solve_result, Failure):
                console.print(f"{FAIL} {solve_result.failure()}")
                raise typer.Exit(1)
            
            scored_paths = solve_result.unwrap()
            console.print(f"{OK} 找到 {len(scored_paths)} 条满足约束的路径:\n")
            
            for i, sp in enumerate(scored_paths, 1):
                skills_str = " -> ".join(s.name for s in sp.chain.skills)
                score_str = f"[dim](score: {sp.score:.2f})[/dim]"
                console.print(f"  [{i}] {skills_str} {score_str}")
        else:
            solve_result = solver.solve_best(
                source=source_obj,
                target=target_obj,
                constraints=constraints,
                max_depth=max_depth,
            )
            
            if isinstance(solve_result, Failure):
                console.print(f"{FAIL} {solve_result.failure()}")
                raise typer.Exit(1)
            
            sp = solve_result.unwrap()
            console.print(f"{OK} 最优路径 (score: {sp.score:.2f}):\n")
            
            table = Table(show_header=True, header_style="bold")
            table.add_column("#", style="dim")
            table.add_column("技能", style="cyan")
            table.add_column("输入", style="green")
            table.add_column("输出", style="yellow")
            
            for i, skill in enumerate(sp.chain.skills, 1):
                table.add_row(str(i), skill.name, skill.input_type.name, skill.output_type.name)
            
            console.print(table)
    else:
        # 无约束，使用原有 PathFinder
        finder = PathFinder(registry=registry)
        
        if not finder.can_reach(source_obj, target_obj):
            console.print(f"{FAIL} 无法从 {source} 到达 {target}")
            raise typer.Exit(1)
        
        if all_paths:
            paths_gen = finder.find_all_paths(source_obj, target_obj, max_depth=max_depth)
            paths = []
            for path_result in paths_gen:
                if isinstance(path_result, Failure):
                    continue
                paths.append(path_result.unwrap())
            
            if not paths:
                console.print(f"{FAIL} 未找到有效路径")
                raise typer.Exit(1)
            
            console.print(f"{OK} 找到 {len(paths)} 条路径:\n")
            
            for i, chain in enumerate(paths, 1):
                skills_str = " -> ".join(s.name for s in chain.skills)
                console.print(f"  [{i}] {skills_str}")
        else:
            path_result = finder.find_shortest_path(source_obj, target_obj)
            if isinstance(path_result, Failure):
                console.print(f"{FAIL} {path_result.failure()}")
                raise typer.Exit(1)
            
            chain = path_result.unwrap()
            console.print(f"{OK} 最短路径 ({len(chain.skills)} 步):\n")
            
            table = Table(show_header=True, header_style="bold")
            table.add_column("#", style="dim")
            table.add_column("技能", style="cyan")
            table.add_column("输入", style="green")
            table.add_column("输出", style="yellow")
            
            for i, skill in enumerate(chain.skills, 1):
                table.add_row(str(i), skill.name, skill.input_type.name, skill.output_type.name)
            
            console.print(table)


@app.command()
def infer(
    target: str = typer.Argument(..., help="目标类型名称"),
    config: Path = typer.Option(
        ...,
        "--config", "-c",
        help="配置文件路径",
        exists=True,
    ),
    constraint: Optional[list[str]] = typer.Option(
        None,
        "--constraint", "-C",
        help="目标约束 (格式: key=value)",
    ),
):
    """反向推理: 从目标类型反推所需输入"""
    from catskill.schema import load_config
    from catskill.engine import BackwardReasoner
    from returns.result import Failure
    
    console.print(f"[yellow]反向推理:[/yellow] ? -> {target}")
    
    # 加载配置
    result = load_config(config)
    if isinstance(result, Failure):
        console.print(f"{FAIL} 加载失败: {result.failure()}")
        raise typer.Exit(1)
    
    registry = result.unwrap()
    
    # 获取目标类型
    target_obj = registry.get_type_by_name(target)
    if target_obj is None:
        console.print(f"{FAIL} 未找到类型: {target}")
        raise typer.Exit(1)
    
    # 解析约束
    target_constraints = {}
    if constraint:
        for c in constraint:
            if "=" in c:
                k, v = c.split("=", 1)
                target_constraints[k.strip()] = v.strip()
    
    if target_constraints:
        console.print(f"[dim]目标约束: {target_constraints}[/dim]")
    
    # 执行反向推理
    reasoner = BackwardReasoner(registry)
    infer_result = reasoner.infer_inputs(
        target=target_obj,
        target_constraints=target_constraints,
    )
    
    if isinstance(infer_result, Failure):
        console.print(f"{FAIL} {infer_result.failure()}")
        raise typer.Exit(1)
    
    requirements = infer_result.unwrap()
    
    console.print(f"{OK} 推断出 {len(requirements)} 个输入需求:\n")
    
    table = Table(show_header=True, header_style="bold")
    table.add_column("类型", style="cyan")
    table.add_column("必需字段", style="green")
    table.add_column("置信度", style="yellow")
    
    for req in requirements:
        fields_str = ", ".join(f"{k}={v}" for k, v in req.required_fields.items()) or "-"
        conf_str = f"{req.confidence:.0%}"
        table.add_row(req.type_name, fields_str, conf_str)
    
    console.print(table)


def main():
    """CLI 入口点"""
    app()


if __name__ == "__main__":
    main()
