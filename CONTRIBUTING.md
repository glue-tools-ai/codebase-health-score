# Contributing to codebase-health-score

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/codebase-health-score.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
5. Install in development mode: `pip install -e .`
6. Install test dependencies: `pip install pytest`

## Development Workflow

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Write or update tests for your changes
4. Run tests: `python -m unittest discover -s tests`
5. Commit your changes: `git commit -m "Description of your changes"`
6. Push to your fork: `git push origin feature/your-feature-name`
7. Open a Pull Request

## Code Style

- Follow PEP 8 guidelines
- Use descriptive variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and modular

## Testing

- Write tests for all new features
- Ensure all tests pass before submitting a PR
- Aim for good test coverage of new code

## Types of Contributions

### Bug Reports

Submit bug reports via GitHub Issues with:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Your environment (Python version, OS, etc.)

### Feature Requests

Suggest features via GitHub Issues with:
- Clear description of the feature
- Motivation and use case
- Possible implementation approach

### Code Improvements

- Refactoring
- Performance improvements
- Better error handling
- Additional metrics or analysis dimensions

## Pull Request Process

1. Update documentation if needed
2. Add tests for new functionality
3. Ensure all tests pass
4. Update CHANGELOG if applicable
5. Keep PRs focused on a single feature or fix
6. Write clear commit messages

## Questions?

Feel free to open an issue or discussion for questions about the codebase.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
