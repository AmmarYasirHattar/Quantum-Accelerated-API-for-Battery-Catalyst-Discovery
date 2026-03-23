# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial FastAPI backend for material property inference
- Hybrid quantum-classical mock ML pipeline (Torch + PennyLane)
- API key authentication via `X-API-Key` header
- Pydantic request/response validation
- Unit tests and container smoke tests with pytest
- Docker and Docker Compose support
- GitHub Actions CI/CD workflow
- Comprehensive documentation (API, Architecture, Deployment, Contributing)
- Developer tooling (Makefile, setup script, pre-commit hooks)

### Changed
- N/A (initial release)

### Deprecated
- N/A

### Removed
- N/A

### Fixed
- N/A

### Security
- API keys hardcoded for MVP (replace with secrets manager in production)

## [0.1.0] - 2026-03-23

### Added
- Initial project scaffolding and structure
