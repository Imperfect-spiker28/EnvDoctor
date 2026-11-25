"""Local developer toolchain diagnostics."""

from dataclasses import dataclass
import shutil
import subprocess
import sys


@dataclass
class ToolStatus:
    name: str
    installed: bool
    version: str | None = None
    path: str | None = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "installed": self.installed,
            "version": self.version,
            "path": self.path,
        }


DEFAULT_TOOLS = (
    ("python", [sys.executable, "--version"]),
    ("git", ["git", "--version"]),
    ("node", ["node", "--version"]),
    ("pnpm", ["pnpm", "--version"]),
    ("docker", ["docker", "--version"]),
    ("gh", ["gh", "--version"]),
)


def probe_tool(name: str, version_cmd: list[str]) -> ToolStatus:
    """Check whether a CLI tool is available on PATH and read its version."""
    exe = version_cmd[0]
    resolved = exe if exe == sys.executable else shutil.which(exe)
    if not resolved:
        return ToolStatus(name=name, installed=False)

    try:
        cmd = [resolved, *version_cmd[1:]]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3,
        )
        raw = (proc.stdout or proc.stderr or "").strip().splitlines()
        version = raw[0] if raw else "unknown"
        return ToolStatus(name=name, installed=True, version=version, path=resolved)
    except (OSError, subprocess.TimeoutExpired):
        return ToolStatus(name=name, installed=True, version="unknown", path=resolved)


def inspect_toolchain() -> list[ToolStatus]:
    """Probe standard developer tools and return their statuses."""
    return [probe_tool(name, cmd) for name, cmd in DEFAULT_TOOLS]
