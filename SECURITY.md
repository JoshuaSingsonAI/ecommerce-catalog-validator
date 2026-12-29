# Security Policy

## Supported Versions

Security fixes are applied to the default `main` branch.

## Reporting a Vulnerability

If you discover a security vulnerability in `ecommerce-catalog-validator` (such as CSV formula injection risks, unsafe URL validation, or input handling flaws), please report it privately via **GitHub Private Vulnerability Reporting** (under the **Security** tab -> **Report a vulnerability**) rather than opening a public issue.

Please include a clear description of the issue, steps to reproduce, and potential impact so it can be reproduced and addressed promptly.

## Security & Data Handling Practices

- **No Sensitive Vendor Data:** Never commit production vendor feeds, customer PII, proprietary pricing sheets, or internal asset URLs. Use synthetic fixtures (like `raw_vendor_catalog.csv`) for examples and tests.
- **Credentials & Local Paths:** Never commit `.env` files, API keys, tokens, or local machine file paths.
- **Untrusted CSV Input:** When opening exported CSV reports (`clean_catalog_export.csv`, `validation_error_report.csv`) in spreadsheet tools, be mindful of spreadsheet formula prefixes (`=`, `+`, `-`, `@`) in untrusted vendor feeds.
- **URL Validation:** Keep image URL checks restricted to explicit `http://` and `https://` schemes.
