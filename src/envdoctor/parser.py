"""Parser for .env and .env.example files."""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class EnvEntry:
    """Represents a single parsed key-value line from an env file."""

    key: str
    value: str
    line_number: int


@dataclass
class ParseResult:
    """Structured parse output including duplicate and syntax warnings."""

    entries: dict[str, EnvEntry] = field(default_factory=dict)
    duplicates: list[tuple[str, int]] = field(default_factory=list)
    syntax_errors: list[tuple[int, str]] = field(default_factory=list)


def _strip_inline_comment(raw: str) -> str:
    """Strip unquoted inline `# comment` from a value string."""
    in_single = False
    in_double = False
    for idx, ch in enumerate(raw):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or raw[idx - 1].isspace():
                return raw[:idx].rstrip()
    return raw.rstrip()


def _unquote(val: str) -> str:
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        inner = val[1:-1]
        if val[0] == '"':
            inner = (
                inner.replace(r"\n", "\n")
                .replace(r"\r", "\r")
                .replace(r"\t", "\t")
                .replace(r"\"", '"')
            )
        return inner
    return val


def parse_env_text(content: str) -> ParseResult:
    """Parse raw dotenv text into entries, duplicate warnings, and syntax errors."""
    result = ParseResult()
    for line_no, raw_line in enumerate(content.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("export "):
            stripped = stripped[len("export ") :].lstrip()

        if "=" not in stripped:
            result.syntax_errors.append((line_no, raw_line))
            continue

        key_part, val_part = stripped.split("=", 1)
        key = key_part.strip()
        if not key or not all(c.isalnum() or c == "_" for c in key):
            result.syntax_errors.append((line_no, raw_line))
            continue

        cleaned_val = _unquote(_strip_inline_comment(val_part.strip()))
        if key in result.entries:
            result.duplicates.append((key, line_no))
        result.entries[key] = EnvEntry(key=key, value=cleaned_val, line_number=line_no)

    return result


def parse_env_file(path: Path) -> ParseResult:
    """Read and parse a dotenv file from disk."""
    content = path.read_text(encoding="utf-8")
    return parse_env_text(content)
