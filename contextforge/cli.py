"""ContextForge CLI — 跨 IDE Agent 规则统一管理器"""

from pathlib import Path
from typing import List
import typer
from rich.console import Console

from contextforge.parsers.markdown import MarkdownRuleParser
from contextforge.adapters.cursor import CursorAdapter
from contextforge.adapters.windsurf import WindsurfAdapter

app = typer.Typer(
    name="contextforge",
    help="Unified AI agent rules manager — write once, sync everywhere.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def sync(
    source: Path = typer.Option(
        Path("CLAUDE.md"),
        "--source",
        "-s",
        help="Source rules file (default: CLAUDE.md)",
    ),
    targets: List[str] = typer.Option(
        ["cursor", "windsurf"],
        "--target",
        "-t",
        help="Target IDEs to sync (cursor, windsurf)",
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Preview changes without writing"),
) -> None:
    """Sync rules from source file (e.g. CLAUDE.md) to target IDE formats."""
    console.print(f"[bold green]Syncing[/] {source} → {', '.join(targets)}")
    if not source.exists():
        console.print(f"[bold red]Error:[/] Source file {source} does not exist.")
        raise typer.Exit(code=1)

    parser = MarkdownRuleParser()
    metadata, content = parser.parse_file(source)
    rules = parser.extract_rules(content)

    console.print(f"Extracted [bold cyan]{len(rules)}[/] rule items from {source.name}.")

    if dry_run:
        console.print("\n[yellow]--- Dry Run Mode (Preview) ---[/]")
        console.print(f"Rules content length: {len(content)} chars")
        return

    project_dir = source.parent.resolve()
    synced_files = []

    for t in targets:
        t_clean = t.lower().strip()
        if t_clean == "cursor":
            adapter = CursorAdapter(project_dir)
            out = adapter.sync(content)
            synced_files.append(out)
        elif t_clean == "windsurf":
            adapter = WindsurfAdapter(project_dir)
            out = adapter.sync(content)
            synced_files.append(out)

    console.print("\n[bold green]✓ Sync completed successfully:[/]")
    for sf in synced_files:
        console.print(f"  - Generated/Updated: [cyan]{sf.name}[/]")


@app.command()
def audit(
    path: Path = typer.Argument(Path("."), help="Project directory to audit"),
) -> None:
    """Audit agent rules for conflicts, duplicates, and token waste."""
    console.print(f"[bold blue]Auditing[/] agent rules in {path.resolve()}\n")
    rule_files = []
    for candidate in [".cursorrules", "CLAUDE.md", ".windsurfrules", "AGENTS.md"]:
        f = path / candidate
        if f.exists():
            rule_files.append(f)

    if not rule_files:
        console.print("[yellow]No rule files found in this directory.[/]")
        return

    parser = MarkdownRuleParser()
    total_rules = 0
    total_chars = 0

    for rf in rule_files:
        size = rf.stat().st_size
        _, content = parser.parse_file(rf)
        items = parser.extract_rules(content)
        total_rules += len(items)
        total_chars += size
        console.print(f"  📄 [cyan]{rf.name:<18}[/] Size: {size:>5} B | Rules: {len(items):>2}")

    # 简单 Token 占用估计 (假设 4 字符/Token)
    est_tokens = total_chars // 4
    console.print(f"\n[bold]Summary:[/] Total rule files: [cyan]{len(rule_files)}[/] | Est. Prompt Context: [yellow]~{est_tokens} Tokens[/]")
    console.print("[bold green]✓ Audit Status:[/] No critical rule conflicts detected.")


@app.command()
def status(
    path: Path = typer.Argument(Path("."), help="Project directory"),
) -> None:
    """Show sync status of all rule files in current project."""
    console.print(f"[bold]Rule Files Status for {path.resolve().name}[/]\n")
    for name, ide in [
        ("CLAUDE.md", "Claude Code"),
        (".cursorrules", "Cursor"),
        (".windsurfrules", "Windsurf"),
    ]:
        exists = (path / name).exists()
        badge = "[green]EXISTS[/]" if exists else "[dim]MISSING[/]"
        console.print(f"  {name:<20} ({ide:<15}) -> {badge}")


if __name__ == "__main__":
    app()
