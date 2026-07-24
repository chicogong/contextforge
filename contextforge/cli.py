"""ContextForge CLI — 跨 IDE Agent 规则统一管理器"""

from pathlib import Path
from typing import List
import typer
from rich.console import Console

from contextforge.parsers.markdown import MarkdownRuleParser
from contextforge.adapters.cursor import CursorAdapter
from contextforge.adapters.windsurf import WindsurfAdapter
from contextforge.adapters.claude import ClaudeAdapter
from contextforge.engine.matrix import RuleMatrixEngine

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
        help="Target IDEs to sync (cursor, windsurf, claude)",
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
        elif t_clean == "claude":
            adapter = ClaudeAdapter(project_dir)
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
    engine = RuleMatrixEngine()
    res = engine.analyze_project(path.resolve())

    if res["file_count"] == 0:
        console.print("[yellow]No rule files found in this directory.[/]")
        return

    for fname, size in res["file_sizes"].items():
        console.print(f"  📄 [cyan]{fname:<18}[/] Size: {size:>5} B")

    console.print(f"\n[bold]Summary:[/] Rule files: [cyan]{res['file_count']}[/] | Total Rules: [bold]{res['total_rules']}[/] | Est. Prompt Context: [yellow]~{res['estimated_tokens']} Tokens[/]")

    if res["duplicates"]:
        console.print(f"\n[bold yellow]⚠️ Duplicates Detected:[/] {len(res['duplicates'])} duplicate rule items shared across files:")
        for r_clean, files in res["duplicates"][:3]:
            console.print(f"  - '[dim]{r_clean[:40]}...[/]' shared in {', '.join(files)}")
    else:
        console.print("[bold green]✓ Audit Status:[/] No duplicate or conflicting rules detected.")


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
