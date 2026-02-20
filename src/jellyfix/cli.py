"""jellyfix CLI - Rename media files for Jellyfin compatibility."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from jellyfix.patterns import apply_renames, collect_renames

app = typer.Typer(
    name="jellyfix",
    help="Rename and reorganize media files for Jellyfin compatibility.",
    no_args_is_help=True,
)
console = Console()
err_console = Console(stderr=True)

DirectoryArg = Annotated[
    Path,
    typer.Argument(help="Directory containing media files to rename."),
]
DryRunOpt = Annotated[
    bool,
    typer.Option("--dry-run", "-n", help="Show changes without applying them."),
]
RecursiveOpt = Annotated[
    bool,
    typer.Option("--recursive", "-r", help="Recurse into subdirectories."),
]


@app.command()
def rename(
    directory: DirectoryArg,
    dry_run: DryRunOpt = False,
    recursive: RecursiveOpt = False,
) -> None:
    """Rename media files to match Jellyfin naming conventions."""
    if not directory.exists():
        err_console.print(f"[red]Error:[/red] Directory not found: {directory}")
        raise typer.Exit(code=1)

    if not directory.is_dir():
        err_console.print(f"[red]Error:[/red] Not a directory: {directory}")
        raise typer.Exit(code=1)

    renames = collect_renames(directory, recursive=recursive)

    if not renames:
        console.print("[green]Nothing to rename.[/green]")
        return

    table = Table(title="Files to rename")
    table.add_column("Original", style="yellow")
    table.add_column("New name", style="green")

    for src, dst in renames:
        table.add_row(
            src.name.encode("utf-8", errors="replace").decode("utf-8"),
            dst.name.encode("utf-8", errors="replace").decode("utf-8"),
        )

    console.print(table)

    if dry_run:
        console.print(f"\n[dim]Dry run: {len(renames)} file(s) would be renamed.[/dim]")
        return

    apply_renames(renames)
    console.print(f"\n[green]✓ Renamed {len(renames)} file(s).[/green]")
