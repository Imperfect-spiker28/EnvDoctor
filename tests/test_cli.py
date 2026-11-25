import json
from pathlib import Path

from envdoctor.cli import main


def test_cli_check_json_success(tmp_path: Path, capsys) -> None:
    (tmp_path / ".gitignore").write_text(".env*\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("APP_ENV=\n", encoding="utf-8")
    (tmp_path / ".env").write_text("APP_ENV=production\n", encoding="utf-8")

    exit_code = main(["check", "--root", str(tmp_path), "--json"])
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
    assert payload["missing_keys"] == []


def test_cli_check_strict_fails_on_warning(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("APP_ENV=\n", encoding="utf-8")
    (tmp_path / ".env").write_text("APP_ENV=production\nEXTRA=1\n", encoding="utf-8")

    assert main(["check", "--root", str(tmp_path)]) == 0
    assert main(["check", "--root", str(tmp_path), "--strict"]) == 1


def test_cli_doctor_json_outputs_toolchain(tmp_path: Path, capsys) -> None:
    exit_code = main(["doctor", "--root", str(tmp_path), "--json"])
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert "env" in payload
    assert "toolchain" in payload
    assert any(t["name"] == "python" and t["installed"] for t in payload["toolchain"])
