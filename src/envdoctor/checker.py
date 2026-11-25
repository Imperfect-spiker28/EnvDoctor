"""Environment configuration checker: drift, placeholders, and gitignore safety."""

from dataclasses import dataclass, field
from pathlib import Path
import re

from .parser import ParseResult, parse_env_file

PLACEHOLDER_PATTERNS = (
    re.compile(r"^your[_-].*", re.IGNORECASE),
    re.compile(r"^replace[_-]?me.*", re.IGNORECASE),
    re.compile(r"^changeme.*", re.IGNORECASE),
    re.compile(r"^todo.*", re.IGNORECASE),
    re.compile(r"^<.*>$"),
    re.compile(r"^xxx+$", re.IGNORECASE),
)

HIGH_RISK_SECRET_PATTERNS = (
    re.compile(r"sk_live_[0-9a-zA-Z]{16,}"),
    re.compile(r"ghp_[0-9a-zA-Z]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{30,}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


@dataclass
class CheckReport:
    """Aggregated findings comparing .env against .env.example and repo hygiene."""

    env_path: str
    example_path: str
    missing_keys: list[str] = field(default_factory=list)
    extra_keys: list[str] = field(default_factory=list)
    empty_keys: list[str] = field(default_factory=list)
    placeholder_keys: list[str] = field(default_factory=list)
    duplicate_keys: list[tuple[str, int]] = field(default_factory=list)
    syntax_errors: list[tuple[int, str]] = field(default_factory=list)
    gitignore_warnings: list[str] = field(default_factory=list)
    secret_warnings: list[str] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return bool(
            self.missing_keys
            or self.syntax_errors
            or self.gitignore_warnings
            or self.secret_warnings
        )

    @property
    def has_warnings(self) -> bool:
        return bool(self.extra_keys or self.empty_keys or self.placeholder_keys or self.duplicate_keys)

    def to_dict(self) -> dict:
        return {
            "env_path": self.env_path,
            "example_path": self.example_path,
            "missing_keys": self.missing_keys,
            "extra_keys": self.extra_keys,
            "empty_keys": self.empty_keys,
            "placeholder_keys": self.placeholder_keys,
            "duplicate_keys": [{"key": k, "line": ln} for k, ln in self.duplicate_keys],
            "syntax_errors": [{"line": ln, "raw": raw} for ln, raw in self.syntax_errors],
            "gitignore_warnings": self.gitignore_warnings,
            "secret_warnings": self.secret_warnings,
            "ok": not self.has_errors,
        }


def is_placeholder(value: str) -> bool:
    """Return True when a value looks like an unedited template placeholder."""
    stripped = value.strip()
    if not stripped:
        return False
    return any(pat.match(stripped) for pat in PLACEHOLDER_PATTERNS)


def check_gitignore_protects_env(root: Path, env_filename: str = ".env") -> list[str]:
    """Warn if a real env file exists in root without a matching .gitignore rule."""
    if env_filename.endswith((".example", ".sample", ".template")):
        return []
    env_file = root / env_filename
    if not env_file.exists():
        return []

    gitignore = root / ".gitignore"
    if not gitignore.exists():
        return [f"{env_filename} exists but no .gitignore file was found in {root}"]

    lines = [
        ln.strip()
        for ln in gitignore.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    protected = any(
        pattern in (env_filename, f"/{env_filename}", ".env*", "*.env")
        for pattern in lines
    )
    if not protected:
        return [f"{env_filename} is not listed in .gitignore; risk of committing secrets"]
    return []


def check_example_secrets(example_result: ParseResult) -> list[str]:
    """Flag if .env.example itself appears to contain real credentials."""
    warnings: list[str] = []
    for key, entry in example_result.entries.items():
        for pat in HIGH_RISK_SECRET_PATTERNS:
            if pat.search(entry.value):
                warnings.append(
                    f"Potential real secret committed in example file at key '{key}' (line {entry.line_number})"
                )
                break
    return warnings


def run_env_check(root: Path, env_name: str = ".env", example_name: str = ".env.example") -> CheckReport:
    """Compare .env and .env.example inside root and return a CheckReport."""
    env_path = root / env_name
    example_path = root / example_name
    report = CheckReport(env_path=str(env_path), example_path=str(example_path))

    env_result = parse_env_file(env_path) if env_path.exists() else ParseResult()
    example_result = parse_env_file(example_path) if example_path.exists() else ParseResult()

    report.duplicate_keys.extend(env_result.duplicates)
    report.syntax_errors.extend(env_result.syntax_errors)

    if example_path.exists():
        report.secret_warnings.extend(check_example_secrets(example_result))
        for key in example_result.entries:
            if key not in env_result.entries:
                report.missing_keys.append(key)

        for key in env_result.entries:
            if key not in example_result.entries:
                report.extra_keys.append(key)

    for key, entry in env_result.entries.items():
        if entry.value == "":
            report.empty_keys.append(key)
        elif is_placeholder(entry.value):
            report.placeholder_keys.append(key)

    report.gitignore_warnings.extend(check_gitignore_protects_env(root, env_name))
    return report


def generate_example_from_env(env_path: Path, out_path: Path) -> int:
    """Create a redacted .env.example from an existing .env file. Returns key count."""
    parsed = parse_env_file(env_path)
    lines = ["# Generated by envdoctor init — fill in your local values"]
    for key in parsed.entries:
        lines.append(f"{key}=")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(parsed.entries)
