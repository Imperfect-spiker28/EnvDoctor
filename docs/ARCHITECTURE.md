# EnvDoctor Architecture

## Source Modules

- `src/envdoctor/__init__.py`
- `src/envdoctor/checker.py`
- `src/envdoctor/cli.py`
- `src/envdoctor/parser.py`
- `src/envdoctor/toolchain.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
