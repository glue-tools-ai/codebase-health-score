"""
Command-line interface for codebase health analysis.

Provides the main entry point and subcommands for analyzing repositories
and generating health reports in various formats.
"""

import os
import sys
import click
from typing import Optional

from codebase_health.analyzer import RepositoryAnalyzer
from codebase_health.formatters import (
    RichTableFormatter,
    JSONFormatter,
    MarkdownFormatter,
    TableFormatter,
)


@click.group()
@click.version_option(version="1.0.0")
def main():
    """
    Codebase Health Score - Analyze the health of any Git repository.

    Calculate a comprehensive health score (0-100) that assesses code complexity,
    documentation coverage, dependency freshness, test presence, and contributor
    bus factor.
    """
    pass


@main.command()
@click.argument("path", default=".", type=click.Path(exists=True))
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Show detailed findings and recommendations",
)
def analyze(path: str, verbose: bool):
    """
    Analyze a repository and display its health score.

    PATH is the path to the Git repository (default: current directory)
    """
    try:
        # Normalize path
        repo_path = os.path.abspath(path)

        if not os.path.isdir(repo_path):
            click.echo(f"Error: {path} is not a valid directory", err=True)
            sys.exit(1)

        # Check if it's a git repository
        if not os.path.isdir(os.path.join(repo_path, ".git")):
            click.echo(f"Warning: {path} does not appear to be a Git repository", err=True)

        click.echo(f"Analyzing repository: {repo_path}")
        click.echo()

        # Perform analysis
        analyzer = RepositoryAnalyzer(repo_path)
        report = analyzer.analyze()

        # Format and display using rich table formatter
        formatter = TableFormatter()
        output = formatter.format(report)
        click.echo(output)

        if verbose:
            click.echo()
            click.echo("=" * 80)
            click.echo("DETAILED ANALYSIS")
            click.echo("=" * 80)
            click.echo()

            for name, dimension in report.dimension_scores.items():
                click.echo(f"[{dimension.percentage:.1f}%] {name}")
                click.echo(f"Score: {dimension.score}/{dimension.max_score}")
                click.echo()

                if dimension.findings:
                    click.echo("Findings:")
                    for finding in dimension.findings:
                        click.echo(f"  • {finding}")
                    click.echo()

                if dimension.recommendations:
                    click.echo("Recommendations:")
                    for rec in dimension.recommendations:
                        click.echo(f"  → {rec}")
                    click.echo()

    except Exception as e:
        click.echo(f"Error during analysis: {str(e)}", err=True)
        if "--debug" in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@main.command()
@click.argument("path", default=".", type=click.Path(exists=True))
@click.option(
    "--format",
    "-f",
    type=click.Choice(["table", "json", "markdown"], case_sensitive=False),
    default="table",
    help="Output format (default: table)",
)
@click.option(
    "--output-file",
    "-o",
    type=click.Path(),
    help="Save report to file (default: stdout)",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Include verbose details",
)
def report(path: str, format: str, output_file: Optional[str], verbose: bool):
    """
    Generate a detailed health report for a repository.

    PATH is the path to the Git repository (default: current directory)

    Supports multiple output formats: table, json, markdown
    """
    try:
        # Normalize path
        repo_path = os.path.abspath(path)

        if not os.path.isdir(repo_path):
            click.echo(f"Error: {path} is not a valid directory", err=True)
            sys.exit(1)

        # Check if it's a git repository
        if not os.path.isdir(os.path.join(repo_path, ".git")):
            click.echo(
                f"Warning: {path} does not appear to be a Git repository",
                err=True
            )

        click.echo(f"Generating {format} report for: {repo_path}")

        # Perform analysis
        analyzer = RepositoryAnalyzer(repo_path)
        health_report = analyzer.analyze()

        # Select formatter
        format_lower = format.lower()
        if format_lower == "json":
            formatter = JSONFormatter()
        elif format_lower == "markdown":
            formatter = MarkdownFormatter()
        else:  # table is default
            formatter = RichTableFormatter()

        # Generate output
        output = formatter.format(health_report)

        # Handle output
        if output_file:
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(output)
                click.echo(f"Report saved to: {output_file}")
            except IOError as e:
                click.echo(f"Error writing to {output_file}: {str(e)}", err=True)
                sys.exit(1)
        else:
            click.echo(output)

    except Exception as e:
        click.echo(f"Error generating report: {str(e)}", err=True)
        if "--debug" in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
