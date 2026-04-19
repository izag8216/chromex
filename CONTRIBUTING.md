# Contributing to chromex

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/izag8216/chromex.git
cd chromex

python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

## Code Style

- Follow PEP 8
- Use type annotations on all function signatures
- Run `ruff check src/ tests/` before submitting

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Add tests for your changes
4. Ensure all tests pass (`pytest`)
5. Ensure lint passes (`ruff check src/ tests/`)
6. Commit with descriptive messages
7. Open a Pull Request

## Reporting Issues

- Use GitHub Issues
- Include Python version, OS, and steps to reproduce
- Attach sample images if relevant
