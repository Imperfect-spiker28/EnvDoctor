# EnvDoctor

Zero-dependency Python CLI to diagnose `.env` configuration drift, secret leaks, `.gitignore` safety, and local developer toolchain health.

## Features
- **Drift Detection (`check`):** Compares `.env` against `.env.example` for missing keys, extra keys, empty values, duplicate definitions, and syntax errors.
- **Secret & Hygiene Guard:** Flags un-ignored `.env` files missing from `.gitignore` and detects high-risk token patterns accidentally committed in `.env.example`.
- **Placeholder Detection:** Warns on unedited template values (`your_api_key`, `changeme`, `TODO`, `<token>`).
- **Template Generator (`init`):** Creates a clean, redacted `.env.example` from an existing `.env`.
- **Toolchain Probe (`doctor`):** Inspects `python`, `git`, `node`, `pnpm`, `docker`, and `gh` availability and versions.
- **CI/CD Ready:** Supports `--strict` exit codes and `--json` machine-readable output.

## Installation

```bash
pip install -e .
```

## Usage

### Check `.env` against `.env.example`
```bash
envdoctor check
envdoctor check --strict --json
```

### Generate redacted `.env.example`
```bash
envdoctor init
```

### Full environment + toolchain diagnostic
```bash
envdoctor doctor
```

### Try with included example fixtures
```bash
envdoctor check --root examples --env-file .env.sample --example-file .env.example
```

## Development & Tests

```bash
pip install -e ".[dev]"
pytest -v
```
