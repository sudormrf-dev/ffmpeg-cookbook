# Contributing to FFmpeg Cookbook

Thank you for your interest in contributing to the FFmpeg Cookbook. This guide will help you get started.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a feature branch: `git checkout -b feature/my-recipe`
4. Install development dependencies: `pip install -e ".[dev]"`

## Adding a New Recipe

Recipes live in the `recipes/` directory, organized by chapter:

- `01_basics/` - Fundamental FFmpeg operations
- `02_gpu_acceleration/` - NVIDIA NVENC and CUDA workflows
- `03_audio/` - Audio processing and manipulation
- `04_filters/` - Filter graphs and video effects
- `05_advanced/` - Batch processing, streaming, and advanced topics

Each recipe should include:

- A clear title and description of what it solves
- Prerequisites (codecs, hardware, etc.)
- Step-by-step commands with explanations
- At least 3 practical examples
- Common pitfalls or troubleshooting tips

## Code Contributions

For Python scripts in `scripts/`:

- Follow PEP 8 style (enforced by ruff), **line length: 120 characters** (configured in `pyproject.toml`)
- Add type hints to all function signatures
- Write docstrings for all public functions
- Add corresponding tests in `tests/`
- Ensure all tests pass: `pytest tests/ -v`

## Quality Checks

Before submitting a pull request, run:

```bash
ruff check scripts/ tests/
mypy scripts/ --ignore-missing-imports
pytest tests/ -v
```

## Pull Request Process

1. Ensure your branch is up to date with `main`
2. Run all quality checks listed above
3. Write a clear PR description explaining your changes
4. Link any related issues

## Code of Conduct

Be respectful and constructive. We welcome contributors of all experience levels.
