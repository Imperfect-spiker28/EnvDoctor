from pathlib import Path

from envdoctor.checker import generate_example_from_env, run_env_check


def test_detects_missing_extra_placeholder_and_gitignore(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("PORT=3000\nAPI_KEY=your_api_key_here\n", encoding="utf-8")
    (tmp_path / ".env").write_text("API_KEY=your_api_key\nEXTRA_FLAG=1\n", encoding="utf-8")

    report = run_env_check(tmp_path)
    assert report.missing_keys == ["PORT"]
    assert report.extra_keys == ["EXTRA_FLAG"]
    assert report.placeholder_keys == ["API_KEY"]
    assert len(report.gitignore_warnings) == 1
    assert report.has_errors is True


def test_clean_repo_passes_without_errors(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(".env\nnode_modules/\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("PORT=\nDATABASE_URL=\n", encoding="utf-8")
    (tmp_path / ".env").write_text("PORT=8080\nDATABASE_URL=postgres://localhost/db\n", encoding="utf-8")

    report = run_env_check(tmp_path)
    assert not report.has_errors
    assert not report.has_warnings


def test_flags_real_secret_pattern_in_example_file(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("GITHUB_TOKEN=ghp_1234567890abcdefghij123456\n", encoding="utf-8")
    (tmp_path / ".env").write_text("GITHUB_TOKEN=real_local_token\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")

    report = run_env_check(tmp_path)
    assert len(report.secret_warnings) == 1
    assert report.has_errors is True


def test_generate_example_from_env(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    example_file = tmp_path / ".env.example"
    env_file.write_text("SECRET=super-secret\nPORT=5000\n", encoding="utf-8")

    count = generate_example_from_env(env_file, example_file)
    assert count == 2
    content = example_file.read_text(encoding="utf-8")
    assert "SECRET=\n" in content
    assert "PORT=\n" in content
    assert "super-secret" not in content
