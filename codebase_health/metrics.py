"""
Metric calculators for repository analysis.

This module provides individual metric calculators used by the analyzer
to assess various dimensions of repository health.
"""

import os
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import git
import re


def count_files_by_extension(repo_path: str) -> Dict[str, int]:
    """
    Count files by extension in the repository.

    Args:
        repo_path: Path to the repository

    Returns:
        Dictionary mapping file extensions to counts
    """
    extensions = defaultdict(int)

    for root, dirs, files in os.walk(repo_path):
        # Skip hidden directories and common non-essential directories
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                   ['__pycache__', 'node_modules', '.git', 'dist', 'build', 'egg-info']]

        for file in files:
            if file.startswith('.'):
                continue

            _, ext = os.path.splitext(file)
            if ext:
                extensions[ext] += 1
            else:
                extensions['[no extension]'] += 1

    return dict(extensions)


def calculate_avg_file_size(repo_path: str) -> Tuple[float, int, int]:
    """
    Calculate average file size, max file size, and total file count.

    Args:
        repo_path: Path to the repository

    Returns:
        Tuple of (average_size, max_size, total_files)
    """
    sizes = []

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                   ['__pycache__', 'node_modules', '.git', 'dist', 'build', 'egg-info']]

        for file in files:
            if file.startswith('.'):
                continue

            filepath = os.path.join(root, file)
            try:
                size = os.path.getsize(filepath)
                # Count lines for source files (approximate)
                if any(filepath.endswith(ext) for ext in
                       ['.py', '.js', '.ts', '.java', '.go', '.rs', '.rb', '.php']):
                    try:
                        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                            lines = len(f.readlines())
                            sizes.append(lines)
                    except:
                        pass
            except:
                pass

    if not sizes:
        return 0, 0, 0

    avg = sum(sizes) / len(sizes)
    max_size = max(sizes)

    return avg, max_size, len(sizes)


def find_test_files(repo_path: str) -> Tuple[int, List[str]]:
    """
    Find test files in the repository.

    Args:
        repo_path: Path to the repository

    Returns:
        Tuple of (test_file_count, test_directories)
    """
    test_count = 0
    test_dirs = []

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                   ['__pycache__', 'node_modules', '.git']]

        # Check if current directory is a test directory
        if 'test' in root.lower() or 'spec' in root.lower():
            if root not in test_dirs:
                test_dirs.append(root)

        for file in files:
            # Check for test file patterns
            if any(pattern in file.lower() for pattern in ['test_', '_test.', '.test.', '.spec.']):
                test_count += 1

    return test_count, test_dirs


def analyze_git_history(repo_path: str) -> Dict[str, any]:
    """
    Analyze git history for commit frequency and contributor info.

    Args:
        repo_path: Path to the repository

    Returns:
        Dictionary with git metrics
    """
    try:
        repo = git.Repo(repo_path)
    except:
        return {
            'commit_count': 0,
            'contributor_count': 0,
            'days_since_last_commit': None,
            'commits_last_30_days': 0,
            'commits_last_90_days': 0,
        }

    try:
        commits = list(repo.iter_commits())
    except:
        commits = []

    if not commits:
        return {
            'commit_count': 0,
            'contributor_count': 0,
            'days_since_last_commit': None,
            'commits_last_30_days': 0,
            'commits_last_90_days': 0,
        }

    commit_count = len(commits)

    # Count unique contributors
    contributors = set()
    for commit in commits:
        try:
            contributors.add(commit.author.email)
        except:
            pass

    contributor_count = len(contributors)

    # Calculate days since last commit
    try:
        last_commit_date = commits[0].committed_datetime
        now = datetime.now(last_commit_date.tzinfo) if last_commit_date.tzinfo else datetime.now()
        days_since = (now - last_commit_date).days
    except:
        days_since = None

    # Count commits in last 30 and 90 days
    now = datetime.now()
    thirty_days_ago = now - timedelta(days=30)
    ninety_days_ago = now - timedelta(days=90)

    commits_30 = 0
    commits_90 = 0

    for commit in commits:
        try:
            commit_date = commit.committed_datetime
            if commit_date.tzinfo is None:
                commit_date = commit_date.replace(tzinfo=None)
                now_naive = now.replace(tzinfo=None)
            else:
                now_naive = now

            if commit_date >= thirty_days_ago.replace(tzinfo=commit_date.tzinfo if commit_date.tzinfo else None):
                commits_30 += 1
            if commit_date >= ninety_days_ago.replace(tzinfo=commit_date.tzinfo if commit_date.tzinfo else None):
                commits_90 += 1
        except:
            pass

    return {
        'commit_count': commit_count,
        'contributor_count': contributor_count,
        'days_since_last_commit': days_since,
        'commits_last_30_days': commits_30,
        'commits_last_90_days': commits_90,
    }


def check_documentation(repo_path: str) -> Dict[str, any]:
    """
    Check for documentation files and code comments.

    Args:
        repo_path: Path to the repository

    Returns:
        Dictionary with documentation metrics
    """
    has_readme = os.path.exists(os.path.join(repo_path, 'README.md')) or \
                 os.path.exists(os.path.join(repo_path, 'README.rst')) or \
                 os.path.exists(os.path.join(repo_path, 'README.txt'))

    has_contributing = os.path.exists(os.path.join(repo_path, 'CONTRIBUTING.md')) or \
                      os.path.exists(os.path.join(repo_path, 'CONTRIBUTING.rst'))

    has_changelog = os.path.exists(os.path.join(repo_path, 'CHANGELOG.md')) or \
                   os.path.exists(os.path.join(repo_path, 'CHANGELOG.rst')) or \
                   os.path.exists(os.path.join(repo_path, 'HISTORY.md'))

    has_license = os.path.exists(os.path.join(repo_path, 'LICENSE')) or \
                 os.path.exists(os.path.join(repo_path, 'LICENSE.md')) or \
                 os.path.exists(os.path.join(repo_path, 'LICENSE.txt'))

    # Check for docs directory
    has_docs_dir = os.path.isdir(os.path.join(repo_path, 'docs')) or \
                   os.path.isdir(os.path.join(repo_path, 'doc'))

    # Count docstrings and comments in Python files
    docstring_count = 0
    comment_count = 0
    source_lines = 0

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                   ['__pycache__', 'node_modules', '.git']]

        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        # Count triple quotes (docstrings)
                        docstring_count += content.count('"""') // 2 + content.count("'''") // 2
                        # Count lines with comments
                        for line in content.split('\n'):
                            if line.strip().startswith('#'):
                                comment_count += 1
                            if line.strip():
                                source_lines += 1
                except:
                    pass

    # Calculate comment ratio
    comment_ratio = comment_count / source_lines if source_lines > 0 else 0

    return {
        'has_readme': has_readme,
        'has_contributing': has_contributing,
        'has_changelog': has_changelog,
        'has_license': has_license,
        'has_docs_dir': has_docs_dir,
        'docstring_count': docstring_count,
        'comment_ratio': comment_ratio,
    }


def analyze_dependencies(repo_path: str) -> Dict[str, any]:
    """
    Analyze dependency configuration and freshness.

    Args:
        repo_path: Path to the repository

    Returns:
        Dictionary with dependency metrics
    """
    # Check for dependency lock files
    has_requirements = os.path.exists(os.path.join(repo_path, 'requirements.txt')) or \
                      os.path.exists(os.path.join(repo_path, 'requirements-dev.txt'))

    has_poetry_lock = os.path.exists(os.path.join(repo_path, 'poetry.lock'))
    has_pipfile_lock = os.path.exists(os.path.join(repo_path, 'Pipfile.lock'))
    has_package_lock = os.path.exists(os.path.join(repo_path, 'package-lock.json')) or \
                      os.path.exists(os.path.join(repo_path, 'yarn.lock'))
    has_gemfile_lock = os.path.exists(os.path.join(repo_path, 'Gemfile.lock'))

    has_lock_file = any([has_requirements, has_poetry_lock, has_pipfile_lock,
                        has_package_lock, has_gemfile_lock])

    # Count dependencies
    dependency_count = 0

    # Count from requirements.txt
    req_file = os.path.join(repo_path, 'requirements.txt')
    if os.path.exists(req_file):
        try:
            with open(req_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        dependency_count += 1
        except:
            pass

    # Count from package.json
    pkg_file = os.path.join(repo_path, 'package.json')
    if os.path.exists(pkg_file):
        try:
            import json
            with open(pkg_file, 'r') as f:
                data = json.load(f)
                dependency_count += len(data.get('dependencies', {}))
                dependency_count += len(data.get('devDependencies', {}))
        except:
            pass

    return {
        'has_lock_file': has_lock_file,
        'has_requirements': has_requirements,
        'has_poetry_lock': has_poetry_lock,
        'has_package_lock': has_package_lock,
        'dependency_count': dependency_count,
    }


def calculate_bus_factor(repo_path: str) -> Tuple[float, int, int]:
    """
    Calculate bus factor - percentage of code by top contributor.

    Args:
        repo_path: Path to the repository

    Returns:
        Tuple of (bus_factor_percentage, top_contributor_commits, total_commits)
    """
    try:
        repo = git.Repo(repo_path)
        commits = list(repo.iter_commits())
    except:
        return 0, 0, 0

    if not commits:
        return 0, 0, 0

    # Count commits by author
    author_commits = defaultdict(int)
    for commit in commits:
        try:
            author = commit.author.email
            author_commits[author] += 1
        except:
            pass

    if not author_commits:
        return 0, 0, 0

    total_commits = len(commits)
    top_contributor_commits = max(author_commits.values())
    bus_factor = (top_contributor_commits / total_commits * 100) if total_commits > 0 else 0

    return bus_factor, top_contributor_commits, total_commits


def check_ci_cd(repo_path: str) -> Dict[str, bool]:
    """
    Check for CI/CD configuration files.

    Args:
        repo_path: Path to the repository

    Returns:
        Dictionary indicating presence of CI/CD configs
    """
    has_github_workflows = os.path.isdir(os.path.join(repo_path, '.github', 'workflows'))
    has_gitlab_ci = os.path.exists(os.path.join(repo_path, '.gitlab-ci.yml'))
    has_travis = os.path.exists(os.path.join(repo_path, '.travis.yml'))
    has_circleci = os.path.isdir(os.path.join(repo_path, '.circleci'))
    has_jenkins = os.path.exists(os.path.join(repo_path, 'Jenkinsfile'))
    has_azure_pipelines = os.path.exists(os.path.join(repo_path, 'azure-pipelines.yml'))

    has_any_ci = any([has_github_workflows, has_gitlab_ci, has_travis,
                     has_circleci, has_jenkins, has_azure_pipelines])

    return {
        'has_any_ci': has_any_ci,
        'has_github_workflows': has_github_workflows,
        'has_gitlab_ci': has_gitlab_ci,
        'has_travis': has_travis,
        'has_circleci': has_circleci,
        'has_jenkins': has_jenkins,
        'has_azure_pipelines': has_azure_pipelines,
    }
