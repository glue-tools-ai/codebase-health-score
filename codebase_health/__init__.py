"""
codebase-health-score: Analyze the health of any Git repository.

A tool that calculates a comprehensive health score (0-100) for Git repositories
by analyzing code complexity, documentation coverage, dependency freshness,
test presence, and contributor bus factor.
"""

__version__ = "1.0.0"
__author__ = "Glue"
__author_email__ = "hello@getglueapp.com"
__license__ = "MIT"

from codebase_health.analyzer import RepositoryAnalyzer
from codebase_health.formatters import (
    RichTableFormatter,
    JSONFormatter,
    MarkdownFormatter,
)

__all__ = [
    "RepositoryAnalyzer",
    "RichTableFormatter",
    "JSONFormatter",
    "MarkdownFormatter",
]
