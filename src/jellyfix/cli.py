"""jellyfix CLI - Rename media files for Jellyfin compatibility."""

import os
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from jellyfix.config import _CONFIG_FILE, get_api_key, set_api_key
from jellyfix.movies import parse_movie_filename
from jellyfix.patterns import apply_renames, collect_renames
from jellyfix.tmdb import get_episode, search_movie, search_tv
from jellyfix.tv import parse_tv_filename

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
    """Rename TV episode files to match Jellyfin naming conventions."""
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


@app.command()
def movies(
    directory: DirectoryArg,
    dry_run: DryRunOpt = False,
    recursive: RecursiveOpt = False,
    language: Annotated[
        str,
        typer.Option("--language", "-l", help="TMDb language code (e.g. it-IT, en-US)"),
    ] = "it-IT",
    auto: Annotated[
        bool,
        typer.Option("--auto", help="Auto-select first TMDb result, skip prompts"),
    ] = False,
) -> None:
    """Rename movie files using TMDb metadata."""
    if not directory.exists():
        err_console.print(f"[red]Error:[/red] Directory not found: {directory}")
        raise typer.Exit(code=1)

    if not directory.is_dir():
        err_console.print(f"[red]Error:[/red] Not a directory: {directory}")
        raise typer.Exit(code=1)

    api_key = os.environ.get("TMDB_API_KEY") or get_api_key()
    offline = not api_key
    if offline:
        console.print(
            "[yellow]No API key — running in offline mode (filename-only).[/yellow]"
        )

    glob_pattern = "**/*" if recursive else "*"
    files = [
        f
        for f in sorted(directory.glob(glob_pattern))
        if f.is_file() and not f.name.startswith(".")
    ]

    renames: list[tuple[Path, Path]] = []

    for file_path in files:
        title, year = parse_movie_filename(file_path.name)
        if not title:
            continue

        if offline:
            new_name = (
                f"{title} ({year}){file_path.suffix}"
                if year
                else f"{title}{file_path.suffix}"
            )
            new_path = file_path.parent / new_name
            if new_path != file_path:
                renames.append((file_path, new_path))
            continue

        try:
            results = search_movie(title, api_key or "", year=year, language=language)
        except Exception as e:
            err_console.print(
                f"[yellow]Warning:[/yellow] TMDb error for {file_path.name}: {e}"
            )
            continue

        if not results:
            err_console.print(f"[yellow]No results:[/yellow] {file_path.name}")
            continue

        if len(results) == 1 or auto:
            chosen = results[0]
        else:
            console.print(f"\n[bold]{file_path.name}[/bold]")
            for i, r in enumerate(results[:5], 1):
                console.print(f"  {i}. {r['title']} ({r['year']})")
            raw = typer.prompt("Choose (1-5, 0 to skip)", default="1")
            idx = int(raw)
            if idx == 0:
                continue
            chosen = results[idx - 1]

        new_name = f"{chosen['title']} ({chosen['year']}){file_path.suffix}"
        new_path = file_path.parent / new_name

        if new_path != file_path:
            renames.append((file_path, new_path))

    if not renames:
        console.print("[green]Nothing to rename.[/green]")
        return

    table = Table(title="Movies to rename")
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


@app.command()
def tv(
    directory: DirectoryArg,
    dry_run: DryRunOpt = False,
    recursive: RecursiveOpt = False,
    language: Annotated[
        str,
        typer.Option("--language", "-l", help="TMDb language code (e.g. it-IT, en-US)"),
    ] = "it-IT",
    auto: Annotated[
        bool,
        typer.Option("--auto", help="Auto-select first TMDb result, skip prompts"),
    ] = False,
    show: Annotated[
        str | None,
        typer.Option("--show", help="Override show name used for TMDb search"),
    ] = None,
) -> None:
    """Rename TV episode files adding TMDb episode titles."""
    if not directory.exists():
        err_console.print(f"[red]Error:[/red] Directory not found: {directory}")
        raise typer.Exit(code=1)

    if not directory.is_dir():
        err_console.print(f"[red]Error:[/red] Not a directory: {directory}")
        raise typer.Exit(code=1)

    api_key = os.environ.get("TMDB_API_KEY") or get_api_key()
    if not api_key:
        console.print(
            "[yellow]No API key — running in offline mode (pattern-only).[/yellow]"
        )
        renames = collect_renames(directory, recursive=recursive)
        if not renames:
            console.print("[green]Nothing to rename.[/green]")
            return
        table = Table(title="Files to rename")
        table.add_column("Original", style="yellow")
        table.add_column("New name", style="green")
        for src, dst in renames:
            table.add_row(src.name, dst.name)
        console.print(table)
        if dry_run:
            console.print(
                f"\n[dim]Dry run: {len(renames)} file(s) would be renamed.[/dim]"
            )
            return
        apply_renames(renames)
        console.print(f"\n[green]✓ Renamed {len(renames)} file(s).[/green]")
        return

    glob_pattern = "**/*" if recursive else "*"
    files = [
        f
        for f in sorted(directory.glob(glob_pattern))
        if f.is_file() and not f.name.startswith(".")
    ]

    renames: list[tuple[Path, Path]] = []
    # Cache show selection: show_name -> show_id (or None if skipped)
    show_cache: dict[str, int | None] = {}

    for file_path in files:
        parsed = parse_tv_filename(file_path.name)
        if not parsed:
            continue
        show_name, season, episode = parsed
        search_name = show or show_name

        if search_name not in show_cache:
            try:
                results = search_tv(search_name, api_key, language=language)
            except Exception as e:
                err_console.print(
                    f"[yellow]Warning:[/yellow] TMDb error for {file_path.name}: {e}"
                )
                show_cache[search_name] = None
                continue

            if not results:
                err_console.print(f"[yellow]No results:[/yellow] {search_name}")
                show_cache[search_name] = None
                continue

            if len(results) == 1 or auto:
                show_cache[search_name] = results[0]["id"]
            else:
                console.print(f"\n[bold]Show: {search_name}[/bold]")
                for i, r in enumerate(results[:5], 1):
                    console.print(f"  {i}. {r['name']}")
                raw = typer.prompt("Choose (1-5, 0 to skip)", default="1")
                idx = int(raw)
                if idx == 0:
                    show_cache[search_name] = None
                    continue
                show_cache[search_name] = results[idx - 1]["id"]

        show_id = show_cache[search_name]
        if show_id is None:
            continue

        try:
            episode_title = get_episode(show_id, season, episode, api_key, language)
        except Exception as e:
            err_console.print(
                f"[yellow]Warning:[/yellow] TMDb error for {file_path.name}: {e}"
            )
            continue

        if not episode_title:
            err_console.print(f"[yellow]Episode not found:[/yellow] {file_path.name}")
            continue

        new_name = (
            f"{show_name} S{season:02d}E{episode:02d}"
            f" - {episode_title}{file_path.suffix}"
        )
        new_path = file_path.parent / new_name
        if new_path != file_path:
            renames.append((file_path, new_path))

    if not renames:
        console.print("[green]Nothing to rename.[/green]")
        return

    table = Table(title="Episodes to rename")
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


@app.command("set-key")
def set_key(
    api_key: Annotated[str, typer.Argument(help="TMDb API key to store.")],
) -> None:
    """Save TMDb API key to ~/.config/jellyfix/config."""
    set_api_key(api_key)
    console.print(f"[green]✓ API key saved to {_CONFIG_FILE}[/green]")
