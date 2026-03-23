# Contributing

Thank you for your interest in contributing to the Quantum-Accelerated API!

## Getting Started

1. **Fork and clone:**

   ```bash
   git clone https://github.com/your-username/Quantum-Accelerated-API.git
   cd 'Quantum-Accelerated API for Battery & Catalyst Discovery'
   ```

2. **Set up local environment:**

   ```bash
   bash scripts/setup.sh
   ```

   Or manually:

   ```bash
   /usr/bin/python -m venv .venv
   source .venv/bin/activate
   /usr/bin/python -m pip install -r requirements.txt
   ```

3. **Install pre-commit hooks:**

   ```bash
   pip install pre-commit
   pre-commit install
   ```

   This ensures code quality checks run automatically before each commit.

## Development Workflow

1. **Create a feature branch:**

   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes.**

3. **Run tests locally:**

   ```bash
   make test
   # or
   /usr/bin/python -m pytest -q
   ```

4. **For container changes, test against live service:**

   ```bash
   docker compose up --build -d
   make test-container-smoke
   docker compose down -v
   ```

5. **Commit with clear messages:**

   ```bash
   git commit -m "Add feature: description of change"
   ```

   Pre-commit hooks will run automatically. Fix any formatting issues if needed.

6. **Push your branch:**

   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a Pull Request** with a clear description of your changes.

## Code Style

- **Python**: Formatted with Black, linted with Ruff
- **Type hints**: Encouraged for new functions
- **Docstrings**: Use NumPy/Google style for classes and public functions
- **Tests**: All new features should include unit or integration tests

Example:

```python
def predict_material_property(
    smiles: str,
    target_property: str,
) -> float:
    """Predict a material property from SMILES representation.

    Args:
        smiles: SMILES string representing a molecule.
        target_property: One of: bandgap, catalytic_activity, etc.

    Returns:
        float: Predicted property value.

    Raises:
        ValueError: If SMILES is invalid.
    """
    ...
```

## Testing

All pull requests must pass:

1. **Unit tests:**

   ```bash
   /usr/bin/python -m pytest -q tests/test_api.py
   ```

2. **Container smoke tests:**

   ```bash
   docker compose up --build -d
   /usr/bin/python -m pytest -q -m container_smoke
   docker compose down -v
   ```

3. **Full validation:**

   ```bash
   make validate
   ```

## Issue Tracker

- **Bugs**: Report with reproduction steps and environment info.
- **Features**: Describe use case and expected behavior.
- **Questions**: Check existing issues first; open a discussion if needed.

## Documentation

If your changes affect:

- **API behavior**: Update `API.md`
- **Architecture**: Update `ARCHITECTURE.md`
- **Deployment**: Update `DEPLOYMENT.md`
- **Setup**: Update `README.md`

## Review Process

- Maintainers will review your PR within 1–2 weeks.
- Address feedback and push updates to the same branch.
- Squash commits before merging if requested.

## License

By contributing, you agree that your contributions are licensed under the same license as the project.

## Questions?

Open an issue or discussion on GitHub. We're here to help!
