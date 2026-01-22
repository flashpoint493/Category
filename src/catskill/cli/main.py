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
):
    """查找从源类型到目标类型的技能路径"""
    from catskill.schema import load_config
    from catskill.engine import PathFinder
    from catskill.core import Object
    from returns.result import Failure
    
    console.print(f"[yellow]查找路径:[/yellow] {source} -> {target}")
    
    # 加载配置
    result = load_config(config)
    if isinstance(result, Failure):
        console.print(f"{FAIL} 加载失败: {result.failure()}")
        raise typer.Exit(1)
    
    registry = result.unwrap()
    finder = PathFinder(registry=registry)
    
    # 获取或创建类型对象
    source_obj = registry.get_type_by_name(source)
    target_obj = registry.get_type_by_name(target)
    
    if source_obj is None:
        console.print(f"{FAIL} 未找到类型: {source}")
        raise typer.Exit(1)
    if target_obj is None:
        console.print(f"{FAIL} 未找到类型: {target}")
        raise typer.Exit(1)
    
    # 检查可达性
    if not finder.can_reach(source_obj, target_obj):
        console.print(f"{FAIL} 无法从 {source} 到达 {target}")
        raise typer.Exit(1)
    
    if all_paths:
        # 显示所有路径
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
        # 显示最短路径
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


def main():
    """CLI 入口点"""
    app()


if __name__ == "__main__":
    main()
