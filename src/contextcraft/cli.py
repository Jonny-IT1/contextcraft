import os
import sys
import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .core.scanner import CodebaseScanner
from .core.tokenizer import Tokenizer
from .core.formatter import PromptFormatter
from .api import _filter_git_diff_files
from .ui.server import app, set_root_dir

console = Console()


@click.group()
@click.version_option(package_name="contextcraft")
def main():
    """ContextCraft — Next-Gen AI Codebase Context Packer & Visual Token Budgeter."""
    pass


@main.command()
@click.argument("path", default=".", type=click.Path(exists=True))
@click.option("-o", "--output", type=click.Path(), help="Output file path to save packed prompt.")
@click.option("-f", "--format", "output_format", type=click.Choice(["markdown", "xml", "json"], case_sensitive=False), default="markdown", help="Output format.")
@click.option("-s", "--signatures-only", is_flag=True, help="Extract AST signatures only (omit function/class bodies).")
@click.option("-m", "--max-tokens", type=int, help="Maximum token limit budget.")
@click.option("-c", "--copy", is_flag=True, help="Copy output directly to clipboard.")
@click.option("-g", "--git-diff", is_flag=True, help="Pack only modified or untracked git files.")
@click.option("--tree/--no-tree", default=True, help="Include ASCII directory tree in prompt.")
def pack(path: str, output: str, output_format: str, signatures_only: bool, max_tokens: int, copy: bool, git_diff: bool, tree: bool):
    """Packs codebase into a single AI-ready context prompt."""
    target_path = Path(path).resolve()
    console.print(f"[bold indigo]ContextCraft[/bold indigo] scanning [cyan]{target_path}[/cyan]...")

    scanner = CodebaseScanner(str(target_path))
    files = scanner.scan()

    if git_diff:
        files = _filter_git_diff_files(str(target_path), files)
        console.print(f"[yellow]Git-Diff Mode enabled:[/yellow] Found {len(files)} changed file(s).")

    if not files:
        console.print("[yellow]Warning:[/yellow] No valid text/code files found to pack.")
        return

    tokenizer = Tokenizer()
    formatter = PromptFormatter(str(target_path), tokenizer=tokenizer)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True
    ) as progress:
        progress.add_task(description="Formatting and counting tokens...", total=None)
        result = formatter.format_prompt(
            files=files,
            output_format=output_format,
            signatures_only=signatures_only,
            include_tree=tree,
            max_tokens=max_tokens
        )

    prompt = result["prompt"]
    total_tokens = result["total_tokens"]
    file_count = result["file_count"]

    if copy:
        try:
            import pyperclip
            pyperclip.copy(prompt)
            console.print("[bold green]✓ Copied packed prompt to clipboard![/bold green]")
        except Exception:
            console.print("[yellow]Clipboard copy failed (install 'pyperclip' or run in GUI environment).[/yellow]")

    if output:
        out_path = Path(output)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(prompt)
        console.print(f"[bold green]✓ Wrote packed prompt to [cyan]{out_path}[/cyan][/bold green]")
    elif not copy:
        click.echo(prompt)

    console.print(Panel(
        f"[green]Packed {file_count} files[/green] | Estimated Tokens: [bold cyan]{total_tokens:,}[/bold cyan] | Format: [bold]{output_format.upper()}[/bold]",
        title="[bold indigo]ContextCraft Summary[/bold indigo]",
        expand=False
    ))


@main.command()
@click.argument("path", default=".", type=click.Path(exists=True))
@click.option("-p", "--port", default=8000, help="Port to run local web server.")
@click.option("--host", default="127.0.0.1", help="Host IP to bind local web server.")
def ui(path: str, port: int, host: str):
    """Launches local interactive Web UI Dashboard."""
    import uvicorn
    target_path = Path(path).resolve()
    set_root_dir(str(target_path))

    url = f"http://{host}:{port}"
    console.print(f"[bold indigo]ContextCraft Studio[/bold indigo] starting at [underline cyan]{url}[/underline cyan]")
    console.print(f"Scanning target directory: [cyan]{target_path}[/cyan]")
    console.print("Press [bold red]Ctrl+C[/bold red] to stop server.")

    uvicorn.run(app, host=host, port=port, log_level="info")


@main.command()
@click.argument("path", default=".", type=click.Path(exists=True))
def stats(path: str):
    """Displays a token breakdown summary table of the codebase."""
    target_path = Path(path).resolve()
    scanner = CodebaseScanner(str(target_path))
    files = scanner.scan()
    tokenizer = Tokenizer()

    table = Table(title=f"ContextCraft Token Stats — {target_path.name}")
    table.add_column("File Path", style="cyan")
    table.add_column("Size", justify="right", style="green")
    table.add_column("Est. Tokens", justify="right", style="bold yellow")
    table.add_column("Type", style="magenta")

    total_size = 0
    total_tokens = 0

    for f in files:
        tokens = tokenizer.estimate_tokens_from_bytes(f.size)
        total_size += f.size
        total_tokens += tokens
        size_str = f"{f.size / 1024:.1f} KB" if f.size > 1024 else f"{f.size} B"
        table.add_row(
            f.rel_path,
            size_str,
            f"{tokens:,}",
            "Binary" if f.is_binary else f.extension or "Text"
        )

    console.print(table)
    console.print(f"\n[bold]Total Files:[/bold] {len(files)} | [bold]Total Size:[/bold] {total_size / 1024:.1f} KB | [bold]Total Est. Tokens:[/bold] {total_tokens:,}")


if __name__ == "__main__":
    main()
