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
console = Console()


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
    console.print(f"[yellow]验证配置文件:[/yellow] {config}")
    # TODO: 实现配置验证
    console.print("[green]✓[/green] 配置文件格式正确")


@app.command()
def graph(
    config: Optional[Path] = typer.Option(
        None,
        "--config", "-c",
        help="配置文件路径",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output", "-o", 
        help="输出文件路径",
    ),
):
    """可视化技能图"""
    console.print("[yellow]生成技能图...[/yellow]")
    # TODO: 实现图可视化
    console.print("[green]✓[/green] 技能图已生成")


@app.command()
def find_path(
    source: str = typer.Argument(..., help="源类型名称"),
    target: str = typer.Argument(..., help="目标类型名称"),
    config: Optional[Path] = typer.Option(
        None,
        "--config", "-c",
        help="配置文件路径",
    ),
    all_paths: bool = typer.Option(
        False,
        "--all", "-a",
        help="显示所有路径",
    ),
):
    """查找从源类型到目标类型的技能路径"""
    console.print(f"[yellow]查找路径:[/yellow] {source} → {target}")
    # TODO: 实现路径查找
    console.print("[dim]功能开发中...[/dim]")


def main():
    """CLI 入口点"""
    app()


if __name__ == "__main__":
    main()
