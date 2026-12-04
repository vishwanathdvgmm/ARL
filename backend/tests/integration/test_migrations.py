"""Integration tests for Alembic configuration and upgrade/downgrade behavior."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text

from arl.infrastructure.db import create_db_engine

BACKEND_DIR = Path(__file__).resolve().parents[2]
ALEMBIC_INI = BACKEND_DIR / "alembic.ini"


def test_alembic_configuration_has_no_hardcoded_credentials() -> None:
    cfg = Config(str(ALEMBIC_INI))
    assert cfg.get_main_option("sqlalchemy.url") in (None, "")

    script = ScriptDirectory.from_config(cfg)
    revisions = list(script.walk_revisions())
    assert len(revisions) >= 1
    assert revisions[-1].revision == "0001_initial_baseline"


def test_alembic_upgrade_and_downgrade_baseline(tmp_path: Path) -> None:
    db_path = tmp_path / "alembic_test.db"
    db_url = f"sqlite:///{db_path}"

    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(cfg, "head")

    engine = create_db_engine(db_url)
    try:
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
        assert version == "0001_initial_baseline"
    finally:
        engine.dispose()

    command.downgrade(cfg, "base")

    engine = create_db_engine(db_url)
    try:
        with engine.connect() as conn:
            rows = conn.execute(text("SELECT version_num FROM alembic_version")).fetchall()
        assert rows == []
    finally:
        engine.dispose()
