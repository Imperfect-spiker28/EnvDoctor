from envdoctor.parser import parse_env_text


def test_parses_standard_and_quoted_values() -> None:
    text = """
    # Database configuration
    DATABASE_URL="postgres://localhost:5432/app"
    API_KEY='secret-value' # inline comment
    export DEBUG=true
    EMPTY_VAR=
    """
    result = parse_env_text(text)
    assert result.syntax_errors == []
    assert result.duplicates == []
    assert result.entries["DATABASE_URL"].value == "postgres://localhost:5432/app"
    assert result.entries["API_KEY"].value == "secret-value"
    assert result.entries["DEBUG"].value == "true"
    assert result.entries["EMPTY_VAR"].value == ""


def test_preserves_hash_inside_quotes() -> None:
    text = 'COLOR="#E04B2D"\nPASSWORD="abc#123" # trailing comment\n'
    result = parse_env_text(text)
    assert result.entries["COLOR"].value == "#E04B2D"
    assert result.entries["PASSWORD"].value == "abc#123"


def test_detects_duplicates_and_syntax_errors() -> None:
    text = "VALID=1\nINVALID_LINE_NO_EQUALS\nVALID=2\n123-BAD=oops\n"
    result = parse_env_text(text)
    assert result.duplicates == [("VALID", 3)]
    assert len(result.syntax_errors) == 2
    assert result.syntax_errors[0][0] == 2
    assert result.syntax_errors[1][0] == 4
