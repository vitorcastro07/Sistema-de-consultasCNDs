import sqlite3
from contextlib import closing

import pytest

from main import main


def test_reinicio_preserva_historico(tmp_path):
    main(tmp_path)
    main(tmp_path)
    with closing(sqlite3.connect(tmp_path / "database/cnd_automator.db")) as db:
        assert db.execute("SELECT evento FROM execucoes").fetchall() == [
            ("inicializacao",), ("inicializacao",)
        ]
    assert (tmp_path / "logs/cnd.log").read_text(encoding="utf-8").count("INFO") == 2


def test_config_local(tmp_path):
    (tmp_path / ".env").write_text("DATABASE_PATH=teste/base.db")
    main(tmp_path)
    assert (tmp_path / "teste/base.db").is_file()


def test_erro_registrado_sem_segredo(tmp_path):
    (tmp_path / ".env").write_text("DATABASE_PATH=\nCHAVE=segredo_teste")
    with pytest.raises(ValueError, match="DATABASE_PATH"):
        main(tmp_path)
    log = (tmp_path / "logs/cnd.log").read_text(encoding="utf-8")
    assert "ERROR" in log and "segredo_teste" not in log
