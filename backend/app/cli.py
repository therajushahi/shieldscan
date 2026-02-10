"""ShieldScan CLI — Run security scans from the terminal.

Usage:
    python -m app.cli scan https://example.com
    python -m app.cli scan https://example.com --json
    python -m app.cli scan https://example.com --severity HIGH
    python -m app.cli scan https://example.com -o report.json
"""

import asyncio
import json
import sys
import time
from collections import Counter

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich.text import Text

from app.scanner.base import CheckResult
from app.scanner.runner import run_scan

VERSION = "0.1.0"

SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]

SEVERITY_COLORS = {
    "CRITICAL": "bold red",
    "HIGH": "red",
    "MEDIUM": "yellow",
    "LOW": "cyan",
    "INFO": "green",
}


def _severity_badge(severity: str) -> Text:
    color = SEVERITY_COLORS.get(severity, "white")
    return Text(severity, style=color)


def _score_bar(score: float) -> str:
    filled = int(score / 5)
    empty = 20 - filled
    if score >= 70:
        color = "green"
    elif score >= 40:
        color = "yellow"
    else:
        color = "red"
    return f"[{color}]{'█' * filled}{'░' * empty}[/{color}]"


def _build_report(
    target: str,
    score: float,
    duration: float,
    findings: list[CheckResult],
) -> dict:
    failed = [f for f in findings if not f.passed]
    summary = Counter(f.severity for f in failed)
    return {
        "target": target,
        "score": score,
        "scan_duration": round(duration, 2),
        "findings_count": len(failed),
        "summary": {s: summary.get(s, 0) for s in SEVERITY_ORDER},
        "findings": [
            {
                "severity": f.severity,
                "title": f.title,
                "category": f.category,
                "description": f.description,
                "location": f.location,
                "cwe": f.cwe,
                "owasp": f.owasp,
                "fix": f.fix,
            }
            for f in failed
        ],
    }


def _render_results(
    console: Console,
    target: str,
    score: float,
    duration: float,
    findings: list[CheckResult],
    min_severity: str | None,
) -> None:
    failed = [f for f in findings if not f.passed]

    # Filter by minimum severity
    if min_severity:
        cutoff = SEVERITY_ORDER.index(min_severity)
        failed = [f for f in failed if SEVERITY_ORDER.index(f.severity) <= cutoff]

    # Sort by severity
    failed.sort(key=lambda f: SEVERITY_ORDER.index(f.severity))

    console.print()
    console.print(f"[bold]ShieldScan v{VERSION}[/bold] — Security Scanner")
    console.print()
    console.print(f"  Target:  [bold]{target}[/bold]")
    console.print(f"  Score:   [bold]{score:.0f}/100[/bold]  {_score_bar(score)}")
    console.print(f"  Time:    {duration:.1f}s")
    console.print()

    if not failed:
        console.print("  [green]No issues found![/green]")
        console.print()
        return

    # Summary counts
    summary = Counter(f.severity for f in failed)
    parts = []
    for sev in SEVERITY_ORDER:
        count = summary.get(sev, 0)
        if count > 0:
            color = SEVERITY_COLORS[sev]
            parts.append(f"[{color}]{count} {sev}[/{color}]")
    console.print("  " + " · ".join(parts))
    console.print()

    # Findings table
    table = Table(show_header=True, header_style="bold", expand=True, pad_edge=False)
    table.add_column("Severity", width=10, no_wrap=True)
    table.add_column("Title", ratio=3)
    table.add_column("Category", ratio=1)

    for f in failed:
        table.add_row(
            _severity_badge(f.severity),
            f.title,
            f.category,
        )

    console.print(table)
    console.print()

    # Detailed findings
    console.print("[bold]Details:[/bold]")
    console.print()
    for f in failed:
        badge = _severity_badge(f.severity)
        console.print(f"  ", badge, f" {f.title}")
        console.print(f"    Category: {f.category}")
        meta = []
        if f.cwe:
            meta.append(f.cwe)
        if f.owasp:
            meta.append(f.owasp)
        if meta:
            console.print(f"    {' | '.join(meta)}")
        if f.fix:
            console.print(f"    [dim]Fix: {f.fix}[/dim]")
        console.print()


@click.group()
@click.version_option(VERSION, prog_name="shieldscan")
def cli():
    """ShieldScan — Passive web security scanner."""


@cli.command()
@click.argument("url")
@click.option("--json", "-j", "output_json", is_flag=True, help="Output JSON instead of formatted table.")
@click.option("--severity", "-s", type=click.Choice(SEVERITY_ORDER, case_sensitive=False), help="Minimum severity to show.")
@click.option("--output", "-o", "output_file", type=click.Path(), help="Write JSON report to file.")
@click.option("--timeout", "-t", default=10, show_default=True, help="Per-check timeout in seconds.")
@click.option("--no-color", is_flag=True, help="Disable colored output.")
def scan(url: str, output_json: bool, severity: str | None, output_file: str | None, timeout: int, no_color: bool):
    """Scan a target URL for security vulnerabilities."""
    # When outputting JSON, suppress all Rich output to keep stdout clean
    quiet = output_json
    console = Console(force_terminal=not no_color, no_color=no_color, stderr=True)

    # Validate URL has scheme
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[bold]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
        transient=True,
        disable=quiet,
    )

    task_id = None

    async def on_progress(check_name: str, completed: int, total: int):
        if task_id is not None:
            progress.update(task_id, completed=completed, description=f"Running {check_name}...")

    async def do_scan():
        nonlocal task_id
        with progress:
            task_id = progress.add_task("Starting scan...", total=12)
            start = time.monotonic()
            score, findings = await run_scan(
                target_url=url,
                check_timeout=timeout,
                on_progress=on_progress,
            )
            duration = time.monotonic() - start
        return score, findings, duration

    try:
        score, findings, duration = asyncio.run(do_scan())
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(2)
    except Exception as e:
        console.print(f"[red]Scan failed:[/red] {e}")
        sys.exit(2)

    # Build report dict
    report = _build_report(url, score, duration, findings)

    # Write to file if requested
    if output_file:
        with open(output_file, "w") as f:
            json.dump(report, f, indent=2)
        console.print(f"[dim]Report saved to {output_file}[/dim]")

    # Output
    if output_json:
        click.echo(json.dumps(report, indent=2))
    else:
        out = Console(force_terminal=not no_color, no_color=no_color)
        _render_results(out, url, score, duration, findings, severity)

    # Exit code for CI: 0 if score >= 70, 1 otherwise
    sys.exit(0 if score >= 70 else 1)


def main():
    cli()


if __name__ == "__main__":
    main()
