"""
Output formatters for health reports.

This module provides multiple output formatters (table, JSON, Markdown)
for displaying repository health analysis results.
"""

import json
from typing import Optional
from rich.table import Table
from rich.console import Console
from rich.text import Text

from codebase_health.analyzer import HealthReport, DimensionScore


class BaseFormatter:
    """Base class for output formatters."""

    def format(self, report: HealthReport) -> str:
        """
        Format a health report for output.

        Args:
            report: The health report to format

        Returns:
            Formatted report as string
        """
        raise NotImplementedError


class RichTableFormatter(BaseFormatter):
    """Format reports as colored terminal tables using Rich."""

    def format(self, report: HealthReport) -> str:
        """
        Format report as a Rich table for terminal output.

        Args:
            report: The health report to format

        Returns:
            Formatted report string (rendered by Rich console)
        """
        console = Console()

        # Overall score section
        grade = self._get_grade(report.overall_percentage)
        grade_color = self._get_grade_color(grade)

        title_text = f"Repository Health Analysis: {report.repo_path}\n"
        console.print(title_text, style="bold blue")

        overall_text = f"Overall Score: {report.overall_score}/100 ({grade_color}{grade}{''}/)"
        console.print(overall_text)
        console.print()

        # Dimension scores table
        table = Table(title="Dimension Scores", show_header=True, header_style="bold magenta")
        table.add_column("Dimension", style="cyan")
        table.add_column("Score", justify="right", style="green")
        table.add_column("Status", justify="center")

        for name, dimension in report.dimension_scores.items():
            percentage = dimension.percentage
            status = self._get_grade(percentage)
            status_color = self._get_grade_color(status)
            status_text = f"[{status_color}]{status}[/{status_color}]"

            table.add_row(
                name,
                f"{dimension.score}/{dimension.max_score}",
                status_text,
            )

        # Render table to string
        console_str = Console(record=True)
        console_str.print(table)
        table_str = console_str.export_text()

        console.print(table)
        console.print()

        # Findings and recommendations by dimension
        console.print("[bold yellow]Key Findings by Dimension:[/bold yellow]")
        console.print()

        for name, dimension in report.dimension_scores.items():
            console.print(f"[bold cyan]{name}[/bold cyan]")
            for finding in dimension.findings:
                console.print(f"  • {finding}")

            if dimension.recommendations:
                console.print(f"  [yellow]Recommendations:[/yellow]")
                for rec in dimension.recommendations:
                    console.print(f"    → {rec}")

            console.print()

        # Summary with interpretation
        console.print("[bold]Score Interpretation:[/bold]")
        if report.overall_percentage >= 85:
            console.print(
                "[green]Excellent[/green] - Your repository demonstrates best practices across all dimensions. "
                "Continue maintaining high standards."
            )
        elif report.overall_percentage >= 70:
            console.print(
                "[green]Good[/green] - Your repository is well-maintained. "
                "Address the recommendations in weaker areas to improve further."
            )
        elif report.overall_percentage >= 55:
            console.print(
                "[yellow]Fair[/yellow] - Your repository has room for improvement. "
                "Focus on documentation, testing, and contributor diversity."
            )
        elif report.overall_percentage >= 40:
            console.print(
                "[red]Poor[/red] - Your repository needs significant improvements in several areas. "
                "Start with documentation and testing infrastructure."
            )
        else:
            console.print(
                "[bold red]Critical[/bold red] - Your repository requires urgent attention. "
                "Prioritize adding documentation, tests, and establishing maintenance practices."
            )

        console.print()
        console.print(f"[dim]Analysis completed: {report.analyzed_at}[/dim]")

        return console_str.export_text()

    @staticmethod
    def _get_grade(percentage: float) -> str:
        """Get letter grade for score percentage."""
        if percentage >= 85:
            return "Excellent"
        elif percentage >= 70:
            return "Good"
        elif percentage >= 55:
            return "Fair"
        elif percentage >= 40:
            return "Poor"
        else:
            return "Critical"

    @staticmethod
    def _get_grade_color(grade: str) -> str:
        """Get color code for grade."""
        colors = {
            "Excellent": "green",
            "Good": "green",
            "Fair": "yellow",
            "Poor": "red",
            "Critical": "bold red",
        }
        return colors.get(grade, "white")


class JSONFormatter(BaseFormatter):
    """Format reports as JSON."""

    def format(self, report: HealthReport) -> str:
        """
        Format report as JSON.

        Args:
            report: The health report to format

        Returns:
            JSON formatted report string
        """
        data = report.to_dict()

        # Add grade for easier interpretation
        data['overall_grade'] = self._get_grade(report.overall_percentage)

        return json.dumps(data, indent=2)

    @staticmethod
    def _get_grade(percentage: float) -> str:
        """Get letter grade for score percentage."""
        if percentage >= 85:
            return "Excellent"
        elif percentage >= 70:
            return "Good"
        elif percentage >= 55:
            return "Fair"
        elif percentage >= 40:
            return "Poor"
        else:
            return "Critical"


class MarkdownFormatter(BaseFormatter):
    """Format reports as Markdown."""

    def format(self, report: HealthReport) -> str:
        """
        Format report as Markdown.

        Args:
            report: The health report to format

        Returns:
            Markdown formatted report string
        """
        lines = []

        # Header
        grade = self._get_grade(report.overall_percentage)
        lines.append(f"# Repository Health Report\n")
        lines.append(f"**Repository**: {report.repo_path}\n")
        lines.append(f"**Analysis Date**: {report.analyzed_at}\n")
        lines.append(f"## Overall Score: {report.overall_score}/100 ({grade})\n")

        # Score breakdown table
        lines.append("### Score Breakdown\n")
        lines.append("| Dimension | Score | Percentage | Status |")
        lines.append("|-----------|-------|------------|--------|")

        for name, dimension in report.dimension_scores.items():
            percentage = dimension.percentage
            status = self._get_grade(percentage)
            lines.append(
                f"| {name} | {dimension.score}/{dimension.max_score} | "
                f"{percentage:.1f}% | {status} |"
            )

        lines.append("")

        # Findings section
        lines.append("## Key Findings\n")

        for name, dimension in report.dimension_scores.items():
            lines.append(f"### {name}\n")

            if dimension.findings:
                for finding in dimension.findings:
                    lines.append(f"- {finding}")
                lines.append("")

            if dimension.recommendations:
                lines.append("**Recommendations:**\n")
                for rec in dimension.recommendations:
                    lines.append(f"- {rec}")
                lines.append("")

        # Interpretation
        lines.append("## Interpretation\n")

        if report.overall_percentage >= 85:
            interpretation = (
                "**Excellent** - Your repository demonstrates best practices across all dimensions. "
                "Continue maintaining high standards."
            )
        elif report.overall_percentage >= 70:
            interpretation = (
                "**Good** - Your repository is well-maintained. "
                "Address the recommendations in weaker areas to improve further."
            )
        elif report.overall_percentage >= 55:
            interpretation = (
                "**Fair** - Your repository has room for improvement. "
                "Focus on documentation, testing, and contributor diversity."
            )
        elif report.overall_percentage >= 40:
            interpretation = (
                "**Poor** - Your repository needs significant improvements in several areas. "
                "Start with documentation and testing infrastructure."
            )
        else:
            interpretation = (
                "**Critical** - Your repository requires urgent attention. "
                "Prioritize adding documentation, tests, and establishing maintenance practices."
            )

        lines.append(interpretation)
        lines.append("\n")

        return "\n".join(lines)

    @staticmethod
    def _get_grade(percentage: float) -> str:
        """Get letter grade for score percentage."""
        if percentage >= 85:
            return "Excellent"
        elif percentage >= 70:
            return "Good"
        elif percentage >= 55:
            return "Fair"
        elif percentage >= 40:
            return "Poor"
        else:
            return "Critical"


class TableFormatter(BaseFormatter):
    """Format reports as simple ASCII tables."""

    def format(self, report: HealthReport) -> str:
        """
        Format report as ASCII table.

        Args:
            report: The health report to format

        Returns:
            ASCII table formatted report string
        """
        lines = []

        grade = self._get_grade(report.overall_percentage)
        lines.append(f"Repository Health Analysis: {report.repo_path}\n")
        lines.append(f"Overall Score: {report.overall_score}/100 ({grade})\n")

        # Table header
        lines.append("┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━┓")
        lines.append("┃ Dimension            ┃ Score  ┃ Status    ┃")
        lines.append("┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━┩")

        for name, dimension in report.dimension_scores.items():
            percentage = dimension.percentage
            status = self._get_grade(percentage)
            score_str = f"{dimension.score}/{dimension.max_score}"
            lines.append(
                f"│ {name:20} │ {score_str:6} │ {status:9} │"
            )

        lines.append("└──────────────────────┴────────┴───────────┘")
        lines.append("")

        # Findings section
        lines.append("Key Findings:")
        for name, dimension in report.dimension_scores.items():
            for finding in dimension.findings:
                lines.append(f"• {finding}")

        if any(d.recommendations for d in report.dimension_scores.values()):
            lines.append("\nRecommendations:")
            for dimension in report.dimension_scores.values():
                for rec in dimension.recommendations:
                    lines.append(f"→ {rec}")

        return "\n".join(lines)

    @staticmethod
    def _get_grade(percentage: float) -> str:
        """Get letter grade for score percentage."""
        if percentage >= 85:
            return "Excellent"
        elif percentage >= 70:
            return "Good"
        elif percentage >= 55:
            return "Fair"
        elif percentage >= 40:
            return "Poor"
        else:
            return "Critical"
