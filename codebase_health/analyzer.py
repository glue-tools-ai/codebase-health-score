"""
Repository analyzer - main health scoring engine.

This module implements the core analysis logic that combines metrics
from various sources to produce a comprehensive repository health score.
"""

import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime

from codebase_health import metrics


@dataclass
class DimensionScore:
    """Score for a single health dimension."""

    name: str
    score: int
    max_score: int
    percentage: float
    findings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class HealthReport:
    """Complete health analysis report."""

    repo_path: str
    overall_score: int
    overall_percentage: float
    analyzed_at: str
    dimension_scores: Dict[str, DimensionScore] = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'repo_path': self.repo_path,
            'overall_score': self.overall_score,
            'overall_percentage': self.overall_percentage,
            'analyzed_at': self.analyzed_at,
            'dimension_scores': {
                name: score.to_dict() for name, score in self.dimension_scores.items()
            },
        }


class RepositoryAnalyzer:
    """Analyzes a Git repository and produces a health score."""

    MAX_COMPLEXITY_SCORE = 25
    MAX_DOCUMENTATION_SCORE = 20
    MAX_TESTING_SCORE = 20
    MAX_DEPENDENCY_SCORE = 15
    MAX_GIT_SCORE = 20

    MAX_TOTAL_SCORE = (
        MAX_COMPLEXITY_SCORE +
        MAX_DOCUMENTATION_SCORE +
        MAX_TESTING_SCORE +
        MAX_DEPENDENCY_SCORE +
        MAX_GIT_SCORE
    )

    def __init__(self, repo_path: str):
        """
        Initialize the analyzer.

        Args:
            repo_path: Path to the Git repository to analyze
        """
        self.repo_path = os.path.abspath(repo_path)

    def analyze(self) -> HealthReport:
        """
        Perform complete repository health analysis.

        Returns:
            HealthReport with all dimension scores and recommendations
        """
        dimension_scores = {}

        # Analyze each dimension
        dimension_scores['Code Complexity'] = self._analyze_complexity()
        dimension_scores['Documentation'] = self._analyze_documentation()
        dimension_scores['Test Coverage'] = self._analyze_testing()
        dimension_scores['Dependency Health'] = self._analyze_dependencies()
        dimension_scores['Git & Collaboration'] = self._analyze_git()

        # Calculate overall score
        total_score = sum(d.score for d in dimension_scores.values())
        overall_percentage = (total_score / self.MAX_TOTAL_SCORE) * 100

        return HealthReport(
            repo_path=self.repo_path,
            overall_score=total_score,
            overall_percentage=overall_percentage,
            analyzed_at=datetime.now().isoformat(),
            dimension_scores=dimension_scores,
        )

    def _analyze_complexity(self) -> DimensionScore:
        """Analyze code complexity dimension."""
        findings = []
        recommendations = []

        # Get file metrics
        avg_size, max_size, file_count = metrics.calculate_avg_file_size(self.repo_path)
        extensions = metrics.count_files_by_extension(self.repo_path)

        score = 0
        total_points = self.MAX_COMPLEXITY_SCORE

        # Average file size scoring (0-10 points)
        if avg_size == 0:
            complexity_file_score = 0
            findings.append("No source files detected")
        elif avg_size < 150:
            complexity_file_score = 10
            findings.append(f"Good file sizes: average {avg_size:.0f} lines")
        elif avg_size < 250:
            complexity_file_score = 8
            findings.append(f"Reasonable file sizes: average {avg_size:.0f} lines")
        elif avg_size < 400:
            complexity_file_score = 5
            findings.append(f"Large files: average {avg_size:.0f} lines (consider breaking down)")
            recommendations.append("Consider refactoring large files (avg > 250 lines)")
        else:
            complexity_file_score = 2
            findings.append(f"Very large files: average {avg_size:.0f} lines")
            recommendations.append("Refactor: files are too large for maintainability")

        score += complexity_file_score

        # Max file size scoring (0-8 points)
        if max_size == 0:
            max_file_score = 0
        elif max_size < 300:
            max_file_score = 8
        elif max_size < 500:
            max_file_score = 6
            findings.append(f"Largest file is {max_size} lines")
        elif max_size < 1000:
            max_file_score = 3
            findings.append(f"Largest file is {max_size} lines (too large)")
            recommendations.append("Break down the largest file (> 500 lines)")
        else:
            max_file_score = 1
            findings.append(f"Largest file is {max_size} lines (extremely large)")

        score += max_file_score

        # File count and organization (0-7 points)
        if file_count == 0:
            org_score = 0
            findings.append("No source files found")
        elif file_count < 20:
            org_score = 5
            findings.append(f"Small project: {file_count} source files")
        elif file_count < 100:
            org_score = 7
            findings.append(f"Well-organized project: {file_count} source files")
        elif file_count < 300:
            org_score = 6
            findings.append(f"Large project: {file_count} source files")
        else:
            org_score = 5
            findings.append(f"Complex project: {file_count} source files")
            recommendations.append("Consider modularizing into packages")

        score += org_score

        # Get most common file types
        if extensions:
            top_extensions = sorted(extensions.items(), key=lambda x: x[1], reverse=True)[:3]
            ext_summary = ", ".join([f"{count} {ext}" for ext, count in top_extensions])
            findings.append(f"Primary file types: {ext_summary}")

        return DimensionScore(
            name='Code Complexity',
            score=score,
            max_score=total_points,
            percentage=(score / total_points * 100) if total_points > 0 else 0,
            findings=findings,
            recommendations=recommendations,
        )

    def _analyze_documentation(self) -> DimensionScore:
        """Analyze documentation dimension."""
        findings = []
        recommendations = []
        score = 0
        total_points = self.MAX_DOCUMENTATION_SCORE

        docs = metrics.check_documentation(self.repo_path)

        # README (0-6 points)
        if docs['has_readme']:
            score += 6
            findings.append("README.md present")
        else:
            recommendations.append("Create a README.md describing the project")

        # Contributing guide (0-5 points)
        if docs['has_contributing']:
            score += 5
            findings.append("CONTRIBUTING.md present")
        else:
            recommendations.append("Create CONTRIBUTING.md with contribution guidelines")

        # License (0-3 points)
        if docs['has_license']:
            score += 3
            findings.append("LICENSE file present")
        else:
            recommendations.append("Add a LICENSE file (MIT recommended)")

        # Changelog (0-2 points)
        if docs['has_changelog']:
            score += 2
            findings.append("CHANGELOG/HISTORY file present")

        # Code comments and docstrings (0-4 points)
        comment_score = 0
        if docs['comment_ratio'] > 0.1:
            comment_score = 4
            findings.append(f"Good comment coverage: {docs['comment_ratio']:.1%}")
        elif docs['comment_ratio'] > 0.05:
            comment_score = 2
            findings.append(f"Moderate comment coverage: {docs['comment_ratio']:.1%}")
            recommendations.append("Increase code comments and docstrings")
        else:
            recommendations.append("Add docstrings and comments to explain code logic")

        score += comment_score

        # Docstrings (0-4 points) - only if Python files
        if docs['docstring_count'] > 0:
            score += min(4, docs['docstring_count'] // 5)
            findings.append(f"Docstrings found: {docs['docstring_count']}")
        else:
            recommendations.append("Add docstrings to functions and classes")

        # Docs directory (bonus, doesn't exceed total)
        if docs['has_docs_dir']:
            findings.append("Documentation directory present")

        return DimensionScore(
            name='Documentation',
            score=min(score, total_points),
            max_score=total_points,
            percentage=(min(score, total_points) / total_points * 100),
            findings=findings,
            recommendations=recommendations,
        )

    def _analyze_testing(self) -> DimensionScore:
        """Analyze test coverage dimension."""
        findings = []
        recommendations = []
        score = 0
        total_points = self.MAX_TESTING_SCORE

        test_count, test_dirs = metrics.find_test_files(self.repo_path)

        # Test directory presence (0-6 points)
        if test_dirs:
            score += 6
            findings.append(f"Test directory found: {len(test_dirs)} test location(s)")
        else:
            recommendations.append("Create a tests/ or test/ directory for test files")

        # Test file count (0-8 points)
        avg_size, max_size, src_file_count = metrics.calculate_avg_file_size(self.repo_path)

        if test_count > 0:
            if src_file_count > 0:
                test_ratio = test_count / src_file_count
            else:
                test_ratio = 0

            if test_ratio > 0.5:
                score += 8
                findings.append(f"Excellent test coverage: {test_count} test files ({test_ratio:.0%} of src)")
            elif test_ratio > 0.25:
                score += 6
                findings.append(f"Good test coverage: {test_count} test files ({test_ratio:.0%} of src)")
            elif test_ratio > 0.1:
                score += 4
                findings.append(f"Basic test coverage: {test_count} test files ({test_ratio:.0%} of src)")
                recommendations.append("Increase test coverage with more test files")
            else:
                score += 2
                findings.append(f"Minimal test coverage: {test_count} test files")
                recommendations.append("Add more test cases to improve coverage")
        else:
            recommendations.append("Add test files to the tests/ directory")

        # CI/CD configuration (0-6 points)
        ci_config = metrics.check_ci_cd(self.repo_path)

        if ci_config['has_any_ci']:
            score += 6
            ci_types = []
            if ci_config['has_github_workflows']:
                ci_types.append("GitHub Actions")
            if ci_config['has_gitlab_ci']:
                ci_types.append("GitLab CI")
            if ci_config['has_travis']:
                ci_types.append("Travis CI")
            if ci_config['has_circleci']:
                ci_types.append("CircleCI")
            if ci_config['has_jenkins']:
                ci_types.append("Jenkins")
            if ci_config['has_azure_pipelines']:
                ci_types.append("Azure Pipelines")

            findings.append(f"CI/CD configured: {', '.join(ci_types)}")
        else:
            recommendations.append("Set up CI/CD pipeline (GitHub Actions recommended)")

        return DimensionScore(
            name='Test Coverage',
            score=min(score, total_points),
            max_score=total_points,
            percentage=(min(score, total_points) / total_points * 100),
            findings=findings,
            recommendations=recommendations,
        )

    def _analyze_dependencies(self) -> DimensionScore:
        """Analyze dependency management dimension."""
        findings = []
        recommendations = []
        score = 0
        total_points = self.MAX_DEPENDENCY_SCORE

        deps = metrics.analyze_dependencies(self.repo_path)

        # Lock file presence (0-6 points)
        if deps['has_lock_file']:
            score += 6
            lock_types = []
            if deps['has_requirements']:
                lock_types.append("requirements.txt")
            if deps['has_poetry_lock']:
                lock_types.append("poetry.lock")
            if deps['has_package_lock']:
                lock_types.append("package-lock.json")

            findings.append(f"Dependency lock file present: {', '.join(lock_types)}")
        else:
            recommendations.append("Create a lock file (requirements.txt, poetry.lock, or package-lock.json)")

        # Dependency count (0-6 points)
        if deps['dependency_count'] == 0:
            score += 0
            findings.append("No explicit dependencies declared")
        elif deps['dependency_count'] < 20:
            score += 6
            findings.append(f"Minimal dependencies: {deps['dependency_count']} direct deps")
        elif deps['dependency_count'] < 50:
            score += 5
            findings.append(f"Moderate dependencies: {deps['dependency_count']} direct deps")
        elif deps['dependency_count'] < 100:
            score += 3
            findings.append(f"Many dependencies: {deps['dependency_count']} direct deps (consider reducing)")
            recommendations.append("Review and reduce direct dependencies if possible")
        else:
            score += 1
            findings.append(f"Excessive dependencies: {deps['dependency_count']} direct deps")
            recommendations.append("High dependency count increases maintenance burden and security risk")

        # Freshness is implicit in other checks - we assume active maintenance if
        # other metrics show recent activity

        return DimensionScore(
            name='Dependency Health',
            score=min(score, total_points),
            max_score=total_points,
            percentage=(min(score, total_points) / total_points * 100),
            findings=findings,
            recommendations=recommendations,
        )

    def _analyze_git(self) -> DimensionScore:
        """Analyze Git and collaboration metrics."""
        findings = []
        recommendations = []
        score = 0
        total_points = self.MAX_GIT_SCORE

        git_history = metrics.analyze_git_history(self.repo_path)
        bus_factor, top_contrib, total_commits = metrics.calculate_bus_factor(self.repo_path)

        # Commit count and frequency (0-7 points)
        if git_history['commit_count'] == 0:
            score += 0
            findings.append("No commits found")
        else:
            commits_total = git_history['commit_count']
            commits_30 = git_history['commits_last_30_days']
            commits_90 = git_history['commits_last_90_days']

            findings.append(f"Total commits: {commits_total}")

            if commits_30 > 10:
                score += 7
                findings.append(f"Frequent updates: {commits_30} commits in last 30 days")
            elif commits_30 > 5:
                score += 5
                findings.append(f"Regular updates: {commits_30} commits in last 30 days")
            elif commits_30 > 0:
                score += 3
                findings.append(f"Occasional updates: {commits_30} commits in last 30 days")
                recommendations.append("Increase commit frequency or document maintenance status")
            elif commits_90 > 0:
                score += 1
                findings.append(f"Last activity: {commits_90} commits in last 90 days (inactive recently)")
                recommendations.append("Resume active maintenance or archive the repository")
            else:
                score += 0
                findings.append("No recent commits")
                recommendations.append("Repository appears abandoned")

        # Days since last commit (0-3 points)
        if git_history['days_since_last_commit'] is not None:
            days = git_history['days_since_last_commit']
            if days <= 7:
                score += 3
                findings.append(f"Last commit: {days} days ago (very recent)")
            elif days <= 30:
                score += 2
                findings.append(f"Last commit: {days} days ago (recent)")
            elif days <= 90:
                score += 1
                findings.append(f"Last commit: {days} days ago (somewhat stale)")
            else:
                score += 0
                findings.append(f"Last commit: {days} days ago (stale)")

        # Contributor count (0-5 points)
        contrib_count = git_history['contributor_count']

        if contrib_count == 0:
            contributor_score = 0
            findings.append("No contributors found")
        elif contrib_count == 1:
            contributor_score = 2
            findings.append(f"Solo project: {contrib_count} contributor")
            recommendations.append("Welcome more contributors to distribute maintenance load")
        elif contrib_count < 3:
            contributor_score = 3
            findings.append(f"Small team: {contrib_count} contributors")
        elif contrib_count < 10:
            contributor_score = 4
            findings.append(f"Active team: {contrib_count} contributors")
        else:
            contributor_score = 5
            findings.append(f"Large community: {contrib_count} contributors")

        score += contributor_score

        # Bus factor (0-5 points)
        if bus_factor == 0:
            bus_score = 0
        elif bus_factor < 30:
            bus_score = 5
            findings.append(f"Good bus factor: top contributor has {bus_factor:.0f}% of commits")
        elif bus_factor < 50:
            bus_score = 3
            findings.append(f"Moderate bus factor: top contributor has {bus_factor:.0f}% of commits")
            recommendations.append("Increase team diversity to reduce dependency on single contributor")
        else:
            bus_score = 1
            findings.append(f"High bus factor: top contributor has {bus_factor:.0f}% of commits")
            recommendations.append("Critical: Distribute knowledge and contributions more evenly")

        score += bus_score

        return DimensionScore(
            name='Git & Collaboration',
            score=min(score, total_points),
            max_score=total_points,
            percentage=(min(score, total_points) / total_points * 100),
            findings=findings,
            recommendations=recommendations,
        )

    @staticmethod
    def get_score_grade(percentage: float) -> str:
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
