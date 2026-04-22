"""Smoke tests — verificam que o scaffold está correto antes do código real."""

from pathlib import Path


def test_project_structure() -> None:
    """Garante que a estrutura canônica existe."""
    root = Path(__file__).parent.parent
    required = [
        "README.md",
        "CLAUDE.md",
        ".gitignore",
        "docs/PRD.md" if (root / "docs" / "PRD.md").exists() else "docs/CONTEXT.md",
        "docs/SDD.md" if (root / "docs" / "SDD.md").exists() else "docs/TOOLS.md",
        "docs/DEPLOYMENT.md",
        "docs/TROUBLESHOOTING.md",
        "docs/DECISIONS.md",
        "hermes/config.toml.example",
        "hermes/system_prompt.md",
        "mcp_imagens/pyproject.toml",
        "mcp_postagem/pyproject.toml",
        "mcp_jobs/pyproject.toml",
        "scripts/init_db.sql",
        "scripts/setup_vps.sh",
        "scripts/backup_db.sh",
    ]
    missing = [p for p in required if not (root / p).exists()]
    assert not missing, f"Arquivos obrigatórios ausentes: {missing}"


def test_init_sql_is_valid() -> None:
    """Verifica que o schema SQL é válido."""
    import sqlite3
    import tempfile

    schema = (Path(__file__).parent.parent / "scripts" / "init_db.sql").read_text()
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        path = f.name

    try:
        conn = sqlite3.connect(path)
        conn.executescript(schema)
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        conn.close()
        assert {"jobs", "images", "publications"}.issubset(tables)
    finally:
        Path(path).unlink(missing_ok=True)
