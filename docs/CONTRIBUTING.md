# Contributing to Stock Technical Analysis Platform

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for all contributors.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/yourusername/stock-technical-analysis/issues)
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Error messages or screenshots if applicable

### Suggesting Features

1. Check existing [Issues](https://github.com/yourusername/stock-technical-analysis/issues) and [Discussions](https://github.com/yourusername/stock-technical-analysis/discussions)
2. Open a new issue or discussion with:
   - Clear description of the feature
   - Use case and motivation
   - Potential implementation approach (if you have ideas)

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
   - Follow the coding style (see below)
   - Add tests for new features
   - Update documentation as needed
4. **Commit your changes**
   ```bash
   git commit -m "Add: description of your feature"
   ```
   Use conventional commit messages:
   - `Add:` for new features
   - `Fix:` for bug fixes
   - `Update:` for updates to existing features
   - `Refactor:` for code refactoring
   - `Docs:` for documentation changes
   - `Test:` for test additions/changes
5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```
6. **Open a Pull Request**
   - Provide a clear description
   - Reference related issues
   - Ensure all tests pass
   - Request review from maintainers

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- Virtual environment tool (venv, virtualenv, or conda)

### Setup Steps

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/yourusername/stock-technical-analysis.git
   cd stock-technical-analysis
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For development
   ```

4. **Install pre-commit hooks**
   ```bash
   pre-commit install
   ```

5. **Run tests to verify setup**
   ```bash
   pytest
   ```

## Coding Standards

### Python Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use [Black](https://black.readthedocs.io/) for code formatting
- Maximum line length: 100 characters
- Use type hints where appropriate

### Code Formatting

```bash
# Format code with Black
black .

# Check with flake8
flake8 .

# Type checking with mypy
mypy .
```

### Documentation

- Add docstrings to all functions and classes
- Use Google-style docstrings:
  ```python
  def function_name(param1: str, param2: int) -> bool:
      """Brief description.
      
      Longer description if needed.
      
      Args:
          param1: Description of param1
          param2: Description of param2
      
      Returns:
          Description of return value
      
      Raises:
          ValueError: When something goes wrong
      """
  ```

### Testing

- Write tests for all new features
- Aim for >80% code coverage
- Use descriptive test names:
  ```python
  def test_rsi_strategy_calculates_correct_returns():
      """Test that RSI strategy calculates returns correctly."""
  ```

### Git Workflow

1. Keep your fork up to date:
   ```bash
   git remote add upstream https://github.com/original-owner/stock-technical-analysis.git
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

2. Create feature branches from `main`
3. Keep commits focused and atomic
4. Write clear commit messages

## Project Structure

- `main.py`: Main analyzer class
- `simple_web_app.py`: Flask web application
- `*_strategy.py`: Individual strategy implementations
- `utils/`: Utility modules (cache, config, risk metrics, etc.)
- `tests/`: Test files
- `docs/`: Documentation

## Adding New Strategies

1. Create a new file: `your_strategy.py`
2. Inherit from a base strategy class (if available) or follow existing pattern
3. Implement required methods:
   - `fetch_data()`
   - `run_backtest()`
   - `calculate_metrics()`
4. Add tests in `tests/test_your_strategy.py`
5. Update documentation
6. Add to main analyzer in `main.py`

## Testing Guidelines

- Run tests before submitting PR:
  ```bash
  pytest
  pytest --cov=. --cov-report=html
  ```
- Fix any failing tests
- Add tests for bug fixes
- Ensure new code has test coverage

## Documentation

- Update README.md for user-facing changes
- Add docstrings for new functions/classes
- Update API documentation if needed
- Add examples for new features

## Review Process

1. All PRs require at least one review
2. Address review comments promptly
3. Maintainers will merge after approval
4. Be patient and respectful during reviews

## Questions?

- Open a [Discussion](https://github.com/yourusername/stock-technical-analysis/discussions)
- Check existing [Issues](https://github.com/yourusername/stock-technical-analysis/issues)
- Contact maintainers

Thank you for contributing! 🎉
