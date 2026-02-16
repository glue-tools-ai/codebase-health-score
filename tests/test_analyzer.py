"""
Tests for the analyzer module.

Tests the main RepositoryAnalyzer to ensure it correctly combines
metrics and produces valid health scores.
"""

import unittest
import tempfile
import os
from pathlib import Path
import subprocess

from codebase_health.analyzer import RepositoryAnalyzer, HealthReport


class TestRepositoryAnalyzer(unittest.TestCase):
    """Tests for RepositoryAnalyzer."""

    def setUp(self):
        """Create a temporary git repository for testing."""
        self.test_dir = tempfile.mkdtemp()
        self._init_git_repo()

    def tearDown(self):
        """Clean up temporary directory."""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def _init_git_repo(self):
        """Initialize a git repository."""
        try:
            subprocess.run(
                ["git", "init"],
                cwd=self.test_dir,
                capture_output=True,
                check=True
            )
            subprocess.run(
                ["git", "config", "user.email", "test@example.com"],
                cwd=self.test_dir,
                capture_output=True,
                check=True
            )
            subprocess.run(
                ["git", "config", "user.name", "Test User"],
                cwd=self.test_dir,
                capture_output=True,
                check=True
            )
        except Exception:
            pass  # Git might not be available in test environment

    def test_analyzer_initialization(self):
        """Test analyzer can be initialized."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        self.assertEqual(analyzer.repo_path, self.test_dir)

    def test_analyze_empty_repo(self):
        """Test analyzing an empty repository."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        self.assertIsInstance(report, HealthReport)
        self.assertEqual(report.repo_path, self.test_dir)
        self.assertGreaterEqual(report.overall_score, 0)
        self.assertLessEqual(report.overall_score, 100)

    def test_analyze_with_files(self):
        """Test analyzing a repository with files."""
        # Create some test files
        Path(self.test_dir, "main.py").write_text("print('hello')\n" * 50)
        Path(self.test_dir, "README.md").write_text("# Test Project\n")

        # Try to commit
        try:
            subprocess.run(
                ["git", "add", "."],
                cwd=self.test_dir,
                capture_output=True,
                timeout=5
            )
            subprocess.run(
                ["git", "commit", "-m", "Initial commit"],
                cwd=self.test_dir,
                capture_output=True,
                timeout=5
            )
        except Exception:
            pass  # Git operations might fail in test environment

        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        # Verify report structure
        self.assertIsInstance(report, HealthReport)
        self.assertIn('Code Complexity', report.dimension_scores)
        self.assertIn('Documentation', report.dimension_scores)
        self.assertIn('Test Coverage', report.dimension_scores)
        self.assertIn('Dependency Health', report.dimension_scores)
        self.assertIn('Git & Collaboration', report.dimension_scores)

    def test_dimension_scores_valid(self):
        """Test that dimension scores are within valid ranges."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        for name, dimension in report.dimension_scores.items():
            self.assertGreaterEqual(dimension.score, 0, f"{name} score too low")
            self.assertLessEqual(dimension.score, dimension.max_score,
                               f"{name} score exceeds max")
            self.assertGreaterEqual(dimension.percentage, 0,
                                  f"{name} percentage too low")
            self.assertLessEqual(dimension.percentage, 100,
                               f"{name} percentage too high")

    def test_overall_score_calculation(self):
        """Test overall score is calculated correctly."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        # Overall score should be sum of dimension scores
        expected_score = sum(d.score for d in report.dimension_scores.values())
        self.assertEqual(report.overall_score, expected_score)

    def test_get_score_grade(self):
        """Test score grade assignment."""
        self.assertEqual(RepositoryAnalyzer.get_score_grade(90), "Excellent")
        self.assertEqual(RepositoryAnalyzer.get_score_grade(75), "Good")
        self.assertEqual(RepositoryAnalyzer.get_score_grade(60), "Fair")
        self.assertEqual(RepositoryAnalyzer.get_score_grade(45), "Poor")
        self.assertEqual(RepositoryAnalyzer.get_score_grade(20), "Critical")

    def test_recommendations_present(self):
        """Test that recommendations are generated for weak areas."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        # At least some dimensions should have recommendations for an empty repo
        has_recommendations = any(
            d.recommendations for d in report.dimension_scores.values()
        )
        self.assertTrue(has_recommendations)

    def test_findings_present(self):
        """Test that findings are generated."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        # At least some dimensions should have findings
        has_findings = any(
            d.findings for d in report.dimension_scores.values()
        )
        self.assertTrue(has_findings)

    def test_health_report_to_dict(self):
        """Test converting health report to dictionary."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        data = report.to_dict()

        self.assertIn('repo_path', data)
        self.assertIn('overall_score', data)
        self.assertIn('overall_percentage', data)
        self.assertIn('analyzed_at', data)
        self.assertIn('dimension_scores', data)

    def test_dimension_score_to_dict(self):
        """Test converting dimension score to dictionary."""
        analyzer = RepositoryAnalyzer(self.test_dir)
        report = analyzer.analyze()

        for dimension in report.dimension_scores.values():
            data = dimension.to_dict()

            self.assertIn('name', data)
            self.assertIn('score', data)
            self.assertIn('max_score', data)
            self.assertIn('percentage', data)
            self.assertIn('findings', data)
            self.assertIn('recommendations', data)


if __name__ == "__main__":
    unittest.main()
