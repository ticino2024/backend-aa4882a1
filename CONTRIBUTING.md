# Contributing to Task Management API

Thank you for considering contributing to this project! This document provides guidelines and instructions for contributing.

## Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/yourusername/task-management-api.git
   cd task-management-api
   ```
3. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Your Changes

Follow the coding standards and best practices outlined below.

### 3. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py
```

### 4. Format Code

```bash
# Format with black
black app tests

# Sort imports
isort app tests
```

### 5. Lint Code

```bash
# Run flake8
flake8 app tests

# Run mypy
mypy app
```

### 6. Commit Changes

Follow conventional commit format:

```bash
git commit -m "feat: add new feature"
git commit -m "fix: resolve bug in authentication"
git commit -m "docs: update API documentation"
git commit -m "test: add tests for task endpoints"
```

**Commit Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### 7. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Coding Standards

### Python Style

- Follow PEP 8 style guide
- Use Black for code formatting
- Use type hints for function parameters and returns
- Write docstrings for all public functions and classes

### Example:

```python
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

async def get_user_by_email(
    db: AsyncSession,
    email: str
) -> Optional[User]:
    """
    Get user by email address.
    
    Args:
        db: Database session
        email: User email address
        
    Returns:
        User object if found, None otherwise
    """
    result = await db.execute(
        select(User).where(User.email == email)
    )
    return result.scalar_one_or_none()
```

### API Design

- Follow RESTful conventions
- Use appropriate HTTP methods (GET, POST, PUT, DELETE)
- Return appropriate status codes
- Include comprehensive documentation in endpoint docstrings
- Use Pydantic models for request/response validation

### Database

- Use Alembic migrations for schema changes
- Never commit direct database changes
- Use meaningful migration messages
- Test migrations both upgrade and downgrade

### Testing

- Write tests for all new features
- Maintain test coverage above 70%
- Use descriptive test names
- Test both success and failure cases
- Use fixtures for test data

### Documentation

- Update API documentation for new endpoints
- Add docstrings to new functions and classes
- Update README if adding new features
- Include examples in documentation

## Pull Request Guidelines

### Before Submitting

- [ ] All tests pass
- [ ] Code is formatted with Black
- [ ] No linting errors
- [ ] Documentation is updated
- [ ] Commit messages follow conventions

### PR Description

Include in your PR description:

1. **Description**: What changes are included
2. **Motivation**: Why these changes are needed
3. **Testing**: How the changes were tested
4. **Screenshots**: If UI-related (N/A for this project)

### Example PR Template

```markdown
## Description
Add endpoint for bulk task updates

## Motivation
Users requested ability to update multiple tasks at once for efficiency

## Changes
- Added POST /api/v1/tasks/bulk-update endpoint
- Created BulkTaskUpdate schema
- Added tests for bulk update functionality
- Updated API documentation

## Testing
- Unit tests added and passing
- Tested with 100 tasks successfully
- Verified error handling for invalid data

## Checklist
- [x] Tests pass
- [x] Code formatted
- [x] Documentation updated
- [x] No linting errors
```

## Issue Guidelines

### Reporting Bugs

Include:
- Description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details (OS, Python version, etc.)
- Error messages or logs

### Feature Requests

Include:
- Clear description of the feature
- Use case / motivation
- Proposed implementation (if any)
- Alternatives considered

## Code Review Process

1. Maintainer reviews PR
2. Feedback provided if changes needed
3. Once approved, PR is merged
4. Branch is deleted after merge

## Questions?

If you have questions, feel free to:
- Open an issue
- Ask in pull request comments
- Contact maintainers

Thank you for contributing! 🎉
