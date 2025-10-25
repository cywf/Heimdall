# Contributing to Heimdall

Thank you for your interest in contributing to Heimdall! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive criticism
- Respect differing viewpoints and experiences

## How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- A clear and descriptive title
- Steps to reproduce the issue
- Expected behavior
- Actual behavior
- Your environment (OS, Python version, etc.)
- Screenshots if applicable
- Relevant log output

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- A clear and descriptive title
- Detailed description of the proposed functionality
- Why this enhancement would be useful
- Possible implementation approach (optional)

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes** following the code style guidelines
3. **Add tests** if applicable
4. **Update documentation** as needed
5. **Ensure tests pass** and code is linted
6. **Commit your changes** with clear commit messages
7. **Push to your fork** and submit a pull request

#### Pull Request Guidelines

- Keep changes focused - one feature/fix per PR
- Update the README.md if needed
- Add tests for new functionality
- Follow the existing code style
- Write clear commit messages
- Reference related issues

## Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/cywf/Heimdall.git
cd Heimdall
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install runtime dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black flake8 pylint mypy
```

### 4. Install Pre-commit Hooks (Optional)

```bash
pip install pre-commit
pre-commit install
```

## Code Style

### Python Style Guide

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints where appropriate
- Write docstrings for classes and functions
- Keep functions focused and small
- Use meaningful variable names

### Formatting

We use `black` for code formatting:

```bash
black rtsp_ip/
```

### Linting

Run linters before submitting:

```bash
# Flake8
flake8 rtsp_ip/

# Pylint
pylint rtsp_ip/

# Type checking
mypy rtsp_ip/
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=rtsp_ip --cov-report=html

# Run specific test
pytest tests/test_specific.py
```

### Writing Tests

- Place tests in the `tests/` directory
- Name test files as `test_*.py`
- Name test functions as `test_*`
- Use descriptive test names
- Test edge cases and error conditions
- Mock external dependencies

Example:

```python
def test_rtsp_config_loads_from_env():
    """Test that RTSPStreamConfig loads from environment variables."""
    # Arrange
    os.environ['RTSP_IP_ADDRESS'] = '192.168.1.100'
    
    # Act
    config = RTSPStreamConfig(use_env=True)
    
    # Assert
    assert config.get('rtsp', 'ip_address') == '192.168.1.100'
```

## Documentation

### Code Documentation

- Add docstrings to all public classes and functions
- Use Google-style docstrings
- Include parameter types and return types
- Provide usage examples where helpful

Example:

```python
def connect(self, rtsp_url: str, timeout: int = 30) -> bool:
    """
    Connect to RTSP stream.
    
    Args:
        rtsp_url: RTSP stream URL
        timeout: Connection timeout in seconds
        
    Returns:
        True if connection successful, False otherwise
        
    Example:
        >>> viewer = RTSPStreamViewer(config)
        >>> success = viewer.connect("rtsp://192.168.1.100:554/stream")
    """
```

### README Updates

Update README.md when adding:
- New features
- New configuration options
- New dependencies
- Breaking changes

## Git Commit Messages

Write clear, concise commit messages:

- Use present tense ("Add feature" not "Added feature")
- Use imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit first line to 72 characters
- Reference issues and PRs when applicable

Good commit messages:
```
Add reconnection logic to RTSP viewer

- Implement automatic reconnection on connection failure
- Add configurable retry attempts and delay
- Update documentation with new config options

Fixes #123
```

## Project Structure

```
Heimdall/
├── rtsp_ip/              # RTSP streaming module
│   ├── __init__.py       # Module initialization
│   ├── rtsp_stream.py    # Main RTSP viewer
│   └── README.md         # Module documentation
├── tests/                # Test files
│   ├── __init__.py
│   └── test_rtsp_stream.py
├── docs/                 # Additional documentation
├── .env.example          # Example environment config
├── config.yaml.example   # Example YAML config
├── requirements.txt      # Runtime dependencies
├── setup.py              # Package setup
├── pyproject.toml        # Modern Python packaging
├── .gitignore           # Git ignore rules
├── LICENSE              # MIT License
├── README.md            # Main documentation
└── CONTRIBUTING.md      # This file
```

## Release Process

1. Update version in `setup.py` and `pyproject.toml`
2. Update CHANGELOG.md
3. Create a release branch
4. Test thoroughly
5. Create a GitHub release with tag
6. Build and publish to PyPI (maintainers only)

## Questions?

If you have questions, feel free to:
- Open an issue for discussion
- Check existing issues and documentation
- Contact the maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing to Heimdall! 🎉
