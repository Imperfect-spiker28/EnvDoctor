"""Command-line interface for EnvDoctor."""

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .checker import generate_example_from_env, run_env_check
from .toolchain import inspect_toolchain


def _print_check_human(report) -> None:
    print(f"EnvDoctor v{__version__} — Environment Check")
    print(f"  .env    : {report.env_path}")
    print(f"  example : {report.example_path}")

    if report.missing_keys:
        print(f"\n[ERROR] Missing keys ({len(report.missing_keys)}): {', '.join(report.missing_keys)}")
    if report.syntax_errors:
        print(f"\n[ERROR] Syntax errors ({len(report.syntax_errors)}):")
        for line_no, raw in report.syntax_errors:
            print(f"  line {line_no}: {raw}")
    if report.gitignore_warnings:
        for msg in report.gitignore_warnings:
            print(f"\n[ERROR] {msg}")
    if report.secret_warnings:
        for msg in report.secret_warnings:
            print(f"\n[ERROR] {msg}")

    if report.extra_keys:
        print(f"\n[WARN] Extra keys not in example ({len(report.extra_keys)}): {', '.join(report.extra_keys)}")
    if report.empty_keys:
        print(f"\n[WARN] Empty values ({len(report.empty_keys)}): {', '.join(report.empty_keys)}")
    if report.placeholder_keys:
        print(f"\n[WARN] Placeholder values ({len(report.placeholder_keys)}): {', '.join(report.placeholder_keys)}")
    if report.duplicate_keys:
        dups = ", ".join(f"{k}@L{ln}" for k, ln in report.duplicate_keys)
        print(f"\n[WARN] Duplicate keys: {dups}")

    if not report.has_errors and not report.has_warnings:
        print("\n[OK] Environment configuration is clean.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envdoctor",
        description="Diagnose .env drift, secret hygiene, and local developer toolchain health.",
    )
    parser.add_argument("--version", action="version", version=f"envdoctor {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    check_cmd = sub.add_parser("check", help="Compare .env against .env.example and check hygiene")
    check_cmd.add_argument("--root", type=Path, default=Path.cwd(), help="Project root directory")
    check_cmd.add_argument("--env-file", default=".env", help="Env file name (default: .env)")
    check_cmd.add_argument("--example-file", default=".env.example", help="Example file name")
    check_cmd.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors")
    check_cmd.add_argument("--json", action="store_true", help="Emit JSON output")

    init_cmd = sub.add_parser("init", help="Generate a redacted .env.example from .env")
    init_cmd.add_argument("--root", type=Path, default=Path.cwd(), help="Project root directory")
    init_cmd.add_argument("--env-file", default=".env", help="Source env file")
    init_cmd.add_argument("--out-file", default=".env.example", help="Target example file")

    doc_cmd = sub.add_parser("doctor", help="Run full .env + local toolchain diagnostic")
    doc_cmd.add_argument("--root", type=Path, default=Path.cwd(), help="Project root directory")
    doc_cmd.add_argument("--json", action="store_true", help="Emit JSON output")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "check":
        report = run_env_check(args.root, args.env_file, args.example_file)
        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        else:
            _print_check_human(report)
        if report.has_errors or (args.strict and report.has_warnings):
            return 1
        return 0

    if args.command == "init":
        src = args.root / args.env_file
        if not src.exists():
            print(f"Error: {src} does not exist.", file=sys.stderr)
            return 1
        out = args.root / args.out_file
        count = generate_example_from_env(src, out)
        print(f"Wrote {count} redacted keys to {out}")
        return 0

    if args.command == "doctor":
        report = run_env_check(args.root)
        tools = inspect_toolchain()
        if args.json:
            payload = {
                "env": report.to_dict(),
                "toolchain": [t.to_dict() for t in tools],
            }
            print(json.dumps(payload, indent=2))
        else:
            _print_check_human(report)
            print("\nToolchain:")
            for t in tools:
                status = t.version if t.installed else "NOT FOUND"
                print(f"  - {t.name:<8} : {status}")
        return 1 if report.has_errors else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
