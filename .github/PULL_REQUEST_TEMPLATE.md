## Description

Please include a summary of the changes and which issue(s) this closes.

Fixes #(issue number)

## Type of Change

- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to change)
- [ ] Documentation update

## Testing

- [ ] Unit tests pass: `make test`
- [ ] Container smoke tests pass: `docker compose up --build -d && make test-container-smoke`
- [ ] Code is formatted: `black api/ services/ tests/`
- [ ] Linting passes: `ruff check api/ services/ tests/`

## Checklist

- [ ] My code follows the project style guidelines
- [ ] I have updated relevant documentation (README.md, API.md, etc.)
- [ ] I have added tests for new functionality
- [ ] All tests pass locally
- [ ] I have not introduced new warnings or errors
