"""
Tests for the metrics module.

Tests individual metric calculators to ensure they work correctly
on various repository structures.
"""

import unittest
import tempfile
import os
from pathlib import Path

from codebase_health import metrics


class TestMetricsBasic(unittest.TestCase):
    """Basic tests for metrics module."""

    def setUp(self):
        """Create a temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temporary directory."""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_count_files_by_extension_empty(self):
        """Test file counting on empty directory."""
        result = metrics.count_files_by_extension(self.test_dir)
        self.assertEqual(result, {})

    def test_count_files_by_extension(self):
        """Test file counting with some files."""
        # Create test files
        Path(self.test_dir, "test.py").touch()
        Path(self.test_dir, "test.txt").touch()
        Path(self.test_dir, "readme.md").touch()

        result = metrics.count_files_by_extension(self.test_dir)

        self.assertEqual(result['.py'], 1)
        self.assertEqual(result['.txt'], 1)
        self.assertEqual(result['.md'], 1)

    def test_calculate_avg_file_size_empty(self):
        """Test file size calculation on directory with no source files."""
        avg, max_size, count = metrics.calculate_avg_file_size(self.test_dir)
        self.assertEqual(avg, 0)
        self.assertEqual(max_size, 0)
        self.assertEqual(count, 0)

    def test_find_test_files_no_tests(self):
        """Test finding test files when none exist."""
        # Create some regular files
        Path(self.test_dir, "main.py").touch()

        test_count, test_dirs = metrics.find_test_files(self.test_dir)
        self.assertEqual(test_count, 0)

    def test_find_test_files(self):
        """Test finding test files."""
        # Create test directory and files
        test_dir = os.path.join(self.test_dir, "tests")
        os.makedirs(test_dir)

        Path(test_dir, "test_main.py").touch()
        Path(test_dir, "test_utils.py").touch()

        test_count, test_dirs = metrics.find_test_files(self.test_dir)
        self.assertEqual(test_count, 2)
        self.assertGreater(len(test_dirs), 0)

    def test_check_documentation_no_docs(self):
        """Test documentation checking when no docs exist."""
        docs = metrics.check_documentation(self.test_dir)

        self.assertFalse(docs['has_readme'])
        self.assertFalse(docs['has_contributing'])
        self.assertFalse(docs['has_license'])

    def test_check_documentation_with_readme(self):
        """Test documentation checking with README."""
        Path(self.test_dir, "README.md").touch()

        docs = metrics.check_documentation(self.test_dir)
        self.assertTrue(docs['has_readme'])

    def test_analyze_dependencies_no_deps(self):
        """Test dependency analysis with no dependency files."""
        deps = metrics.analyze_dependencies(self.test_dir)

        self.assertFalse(deps['has_lock_file'])
        self.assertFalse(deps['has_requirements'])

    def test_analyze_dependencies_with_requirements(self):
        """Test dependency analysis with requirements.txt."""
        # Create a requirements.txt file
        req_file = os.path.join(self.test_dir, "requirements.txt")
        with open(req_file, "w") as f:
            f.write("requests==2.28.0\n")
            f.write("click>=8.0\n")

        deps = metrics.analyze_dependencies(self.test_dir)

        self.assertTrue(deps['has_lock_file'])
        self.assertTrue(deps['has_requirements'])
        self.assertEqual(deps['dependency_count'], 2)

    def test_check_ci_cd_no_ci(self):
        """Test CI/CD checking when none exists."""
        ci = metrics.check_ci_cd(self.test_dir)

        self.assertFalse(ci['has_any_ci'])
        self.assertFalse(ci['has_github_workflows'])

    def test_check_ci_cd_with_github_workflows(self):
        """Test CI/CD checking with GitHub Actions."""
        workflows_dir = os.path.join(self.test_dir, ".github", "workflows")
        os.makedirs(workflows_dir)
        Path(workflows_dir, "test.yml").touch()

        ci = metrics.check_ci_cd(self.test_dir)

        self.assertTrue(ci['has_any_ci'])
        self.assertTrue(ci['has_github_workflows'])


if __name__ == "__main__":
    unittest.main()
