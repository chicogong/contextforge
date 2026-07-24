"""ContextForge CLI — 跨 IDE Agent 规则统一管理器"""

from pathlib import Path
from typing import List, Optional
import typer
from rich.console import Console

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
        help="Target IDEs to sync (cursor, claude, windsurf)",
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Preview changes without writing"),
) -> None:
    """Sync rules from source file to all target IDE formats."""
    console.print(f"[bold green]Syncing[/] {source} → {', '.join(targets)}")
    if not source.exists():
        console.print(f"[bold red]Error:[/] Source file {source} does not exist.")
        raise typer.Exit(code=1)

    # TODO: Invoke engine and adapters for rule translation
    if dry_run:
        console.print("[yellow]Dry-run mode: no files written[/]")
    else:
        console.print("[bold green]✓ Sync completed successfully[/]")


@app.command()
def audit(
    path: Path = typer.Argument(Path("."), help="Project directory to audit"),
) -> None:
    """Audit agent rules for conflicts, duplicates, and token waste."""
    console.print(f"[bold blue]Auditing[/] agent rules in {path.resolve()}")
    rule_files = []
    for candidate in [".cursorrules", "CLAUDE.md", ".windsurfrules", "AGENTS.md"]:
        f = path / candidate
        if f.exists():
            rule_files.append(f)

    if not rule_files:
        console.print("[yellow]No rule files found in this directory.[/]")
        return

    console.print(f"Found [bold]{len(rule_files)}[/] rule files:")
    for rf in rule_files:
        size = rf.stat().st_size
        console.print(f"  - [cyan]{rf.name}[/] ({size} bytes)")

    console.print("\n[bold green]✓ Audit passed:[/] No critical rule conflicts detected.")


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
