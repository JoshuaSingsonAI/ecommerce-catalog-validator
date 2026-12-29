# Contributing to E-Commerce Catalog Validator

Contributions, bug reports, validation rule improvements, and additional test coverage are welcome!

## Development Setup

1. Ensure **Python 3.11+** is installed (matching the CI environment).
2. Fork the repository and create a feature branch from `main`:
   ```bash
   git checkout -b feat/your-change
   ```
3. Install `pytest` (no third-party runtime dependencies are required beyond the Python standard library):
   ```bash
   python -m pip install pytest
   ```
4. Run the test suite:
   ```bash
   python -m pytest -v
   ```
5. Optionally run the validator script locally against the sample input:
   ```bash
   python catalog_validator.py
   ```

## Pull Request Guidelines

- **Tests:** Add or update unit tests in `tests/test_catalog_validator.py` whenever modifying validation or normalization behavior in `catalog_validator.py`.
- **Focused Scope:** Keep each pull request focused on a single fix, rule, or documentation improvement.
- **Clean Diffs:** Ensure no `.env` files, credentials, real vendor data, PII, or local machine paths are included in your commits.
- **Verification:** Confirm `python -m pytest -v` passes locally before opening a Pull Request describing your changes and test results.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
