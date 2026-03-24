# Contributing to GitHub PR Review Cycles

Thank you for considering contributing to this project! This document provides guidelines for contributing.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment.

## How to Contribute

### Reporting Bugs

1. **Check existing issues** - Search [existing issues](https://github.com/EdDev/github-pr-review-cycles/issues) first
2. **Create a new issue** - If the bug hasn't been reported, create a new issue with:
   - Clear, descriptive title
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (Python version, OS, `gh` version)
   - Example PR URL (if applicable)

### Suggesting Enhancements

1. **Check existing issues** - See if the enhancement has been suggested
2. **Create a feature request** - Include:
   - Clear description of the enhancement
   - Use cases and benefits
   - Possible implementation approach

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Make your changes**
4. **Test your changes**
5. **Commit with clear messages** (see commit guidelines below)
6. **Push to your fork** (`git push origin feature/amazing-feature`)
7. **Open a Pull Request**

## Development Setup

### Prerequisites

- Python 3.7+
- GitHub CLI (`gh`) installed and authenticated

### Local Setup

```bash
# Clone your fork
git clone https://github.com/EdDev/github-pr-review-cycles.git
cd github-pr-review-cycles

# Make the script executable
chmod +x pr_review_cycles.py

# Run tests (if you add any)
python3 pr_review_cycles.py --help
```

### Testing Your Changes

```bash
# Test with a real PR
python3 pr_review_cycles.py \
  --pr https://github.com/owner/repo/pull/123 \
  --reviewer username

# Test JSON output
python3 pr_review_cycles.py \
  --pr https://github.com/owner/repo/pull/123 \
  --reviewer username \
  --output json

# Test error handling
python3 pr_review_cycles.py --pr invalid-url --reviewer test
```

## Code Style

This project follows Python best practices:

- **PEP 8** style guide
- **Type hints** where appropriate (Python 3.7+ compatible)
- **Docstrings** for all functions and classes (Google style)
- **Line length**: 120 characters max
- **Descriptive variable names**

### Code Formatting

The project uses standard Python conventions:

```python
# Good
def count_review_cycles(events: list[TimelineEvent], reviewer: str) -> list[ReviewCycle]:
    """
    Count review cycles based on timeline events.

    Args:
        events: List of timeline events
        reviewer: Username of reviewer

    Returns:
        List of review cycles
    """
    pass

# Avoid
def crc(e, r):
    pass
```

## Commit Message Guidelines

### Format

```
type: brief description (50 chars or less)

More detailed explanation if needed (wrap at 72 characters).
Explain what and why, not how.

Fixes #issue_number
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic changes)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```bash
feat: add support for GitHub Enterprise URLs

Added support for custom GitHub Enterprise domains in
addition to github.com. Users can now analyze PRs from
their organization's GitHub Enterprise instances.

Fixes #42
```

```bash
fix: handle missing author in commit events

Some commit events don't have author information. Added
null checks to prevent crashes.

Fixes #15
```

## Pull Request Process

1. **Update documentation** - If you add features, update README.md
2. **Add examples** - For new features, add usage examples
3. **Test thoroughly** - Ensure your changes work with various PRs
4. **Keep PRs focused** - One feature/fix per PR
5. **Respond to feedback** - Address review comments promptly

### PR Checklist

Before submitting a PR:

- [ ] Code follows the project's style guidelines
- [ ] Documentation is updated (if applicable)
- [ ] Self-review completed
- [ ] Works with Python 3.7+
- [ ] Tested with real GitHub PRs
- [ ] Commit messages follow guidelines

## Questions?

Feel free to:
- Open an issue for questions
- Start a discussion in the Discussions tab (if enabled)

## License

By contributing, you agree that your contributions will be licensed under the Apache License 2.0.

---

**Thank you for contributing! 🎉**
